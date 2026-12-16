"""Wall-clock watchdog used by web jobs and comparative benchmarks."""
from pathlib import Path
import json,os,queue,subprocess,sys,tempfile,threading,time
from .runner import ROOT,atomic_json
from .model import Instance
from .validator import validate

def kill_tree(process):
    if process.poll() is not None:return
    if os.name=='nt':
        import psutil
        try:
            for child in reversed(psutil.Process(process.pid).children(recursive=True)):
                try:child.kill()
                except psutil.NoSuchProcess:pass
        except psutil.NoSuchProcess:pass
        try:process.kill()
        except ProcessLookupError:pass
    else:
        import signal
        try:os.killpg(process.pid,signal.SIGKILL)
        except ProcessLookupError:pass

def supervised_run(input_path,time_limit=120.,seed=42,method='M4',callback=None,stop=None,checkpoint=None):
    start=time.perf_counter()
    if not .2<=time_limit<=120:raise ValueError('Time limit must be 0.2–120 seconds')
    instance=Instance.parse(json.loads(Path(input_path).read_text(encoding='utf-8-sig')))
    solution={'placements':[]};metrics=validate(instance,solution);history=[]
    reserve=min(.8,time_limit*.08)
    deadline=start+time_limit-reserve
    with tempfile.TemporaryDirectory(prefix='sa-sparrow-') as temp, tempfile.TemporaryFile(mode='w+b') as err:
        cache=Path(checkpoint) if checkpoint else Path(temp)/'solution.json'
        atomic_json(cache,solution,True)
        cmd=[sys.executable,'-m','sa_sparrow.worker',str(Path(input_path).resolve()),str(max(.01,deadline-time.perf_counter())),str(seed),method,str(cache)]
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf8',bufsize=1,start_new_session=(os.name!='nt'))
        q=queue.Queue()
        def read():
            try:
                for line in p.stdout:
                    try:q.put(json.loads(line))
                    except json.JSONDecodeError:pass
            finally:q.put(None)
        thread=threading.Thread(target=read,daemon=True);thread.start();finished=False
        try:
            while time.perf_counter()<deadline and not (stop and stop.is_set()):
                try:e=q.get(timeout=min(.1,max(.001,deadline-time.perf_counter())))
                except queue.Empty:continue
                if e is None:finished=True;break
                if e.get('type')=='done':
                    solution=e['solution'];metrics=e['metrics'];continue
                if e.get('type')=='best':solution=e['solution'];metrics=e['metrics']
                e['wall_elapsed']=time.perf_counter()-start
                history.append({k:v for k,v in e.items() if k!='solution'})
                if callback:callback(e)
        finally:
            kill_tree(p);p.wait(timeout=2);p.stdout.close();thread.join(timeout=.2)
        # Atomic checkpoint is authoritative if a worker was stopped between events.
        solution=json.loads(cache.read_text(encoding='utf8'))
        report=Path(str(cache)+'.report.json')
        if report.exists():metrics=json.loads(report.read_text(encoding='utf8'))['metrics']
        err.seek(0);error=err.read().decode('utf8',errors='replace')[-4000:]
        engine_error=metrics.get('engine_error')
        if finished and p.returncode and error:engine_error=error
    elapsed=time.perf_counter()-start
    n=len({p['set_id'] for p in solution['placements']})
    if n!=metrics['complete_sets']:metrics.pop('checked_pairs',None)
    metrics.update(valid=True,errors=[],complete_sets=n,waste_area=instance.raw['L']*instance.raw['W']-n*instance.area_set,
                   utilization=n*instance.area_set/(instance.raw['L']*instance.raw['W']),
                   optimality_gap=(instance.upper_bound-n)/instance.upper_bound if instance.upper_bound else 0)
    metrics={**metrics,'runtime':elapsed,'method':method,'seed':seed,'time_limit':time_limit,
             'stopped':bool(stop and stop.is_set()),'deadline_reached':not finished,
             'engine_error':engine_error,'official_checker':False,'supervised':True}
    event=dict(type='done',phase='complete',solution=solution,metrics=metrics,wall_elapsed=elapsed)
    history.append({k:v for k,v in event.items() if k!='solution'})
    if callback:callback(event)
    return solution,metrics,history
