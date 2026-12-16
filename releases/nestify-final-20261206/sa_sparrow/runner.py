from __future__ import annotations
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
from .model import Instance
from .validator import validate

ROOT = Path(__file__).resolve().parents[1]
METHODS = {'M0':'Bounding Box Packing', 'M1':'Bottom-Left Fill', 'M2':'Original Sparrow adapter',
           'M3':'PackingSolver', 'M4':'SA-Sparrow', 'no-set':'SA without set-aware',
           'no-repair':'SA without repair', 'no-adaptive':'SA without adaptive time'}

def json_fixed(value):
    """Finite JSON, with at least 9 decimals for every floating point coordinate."""
    if isinstance(value, float):
        if not __import__('math').isfinite(value): raise ValueError('Nonfinite JSON')
        return format(value, '.12f')
    if isinstance(value, dict):
        return '{'+','.join(json.dumps(k)+':'+json_fixed(v) for k,v in value.items())+'}'
    if isinstance(value, (list, tuple)): return '['+','.join(map(json_fixed,value))+']'
    return json.dumps(value, ensure_ascii=False, allow_nan=False)

def atomic_json(path, obj, fixed=False):
    from .persistence import atomic_text
    atomic_text(path,json_fixed(obj) if fixed else json.dumps(obj,ensure_ascii=False,allow_nan=False))

def run(input_path, time_limit=120., seed=42, method='M4', callback=None, stop=None, checkpoint=None):
    start=time.perf_counter()
    if method not in METHODS: raise ValueError('Unknown method')
    if not 0.2 <= time_limit <= 120: raise ValueError('Time limit must be between 0.2 and 120 seconds')
    instance=Instance.parse(json.loads(Path(input_path).read_text(encoding='utf-8-sig')))
    best={'placements':[]};metrics=validate(instance,best)
    reserve=min(3.,max(.3,time_limit*.025))
    deadline=start+time_limit-reserve
    events=[];validation_seconds=0.;engine_error=None;timed_out=False
    def event(e):
        e={**e,'wall_elapsed':time.perf_counter()-start}
        events.append({k:v for k,v in e.items() if k!='solution'})
        if callback: callback(e)
    if checkpoint:
        atomic_json(checkpoint,best,True)
        atomic_json(str(checkpoint)+'.report.json',dict(metrics=metrics,events=[]))
    event(dict(type='progress',phase='initialization',summary=instance.summary()))
    engine=ROOT/'target'/'release'/('sa-sparrow.exe' if os.name=='nt' else 'sa-sparrow')
    selected='legacy'
    if method=='M4':
        config=json.loads((ROOT/'release.json').read_text(encoding='utf8'))
        selected=os.environ.get('NESTIFY_ENGINE',config['default_engine'])
        if selected not in ('B2','FINAL'):raise ValueError('Unknown production engine')
        engine=ROOT/('engines/frozen-b2'+('.exe' if os.name=='nt' else '')) if selected=='B2' else ROOT/'target/release'/('da-sa-sparrow'+('.exe' if os.name=='nt' else ''))
    if method=='M3':
        cmd=[sys.executable,'-m','sa_sparrow.packingsolver_adapter',str(Path(input_path).resolve()),str(max(.01,deadline-time.perf_counter())),str(seed)]
    else:
        if not engine.exists(): raise RuntimeError('Rust engine missing. Run cargo build --release before solving offline.')
        cmd=[str(engine),str(Path(input_path).resolve()),str(max(.01,deadline-time.perf_counter())),str(seed),method]
    q=queue.Queue()
    # File-backed stderr avoids deadlocks from a full stderr pipe.
    import tempfile
    with tempfile.TemporaryFile(mode='w+b') as err:
        process=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf8',bufsize=1)
        def reader():
            try:
                for line in process.stdout:
                    try:q.put(json.loads(line))
                    except json.JSONDecodeError:pass
            finally:q.put(None)
        thread=threading.Thread(target=reader,daemon=True);thread.start()
        stream_ended=False
        try:
            while time.perf_counter()<deadline and not (stop and stop.is_set()):
                try:e=q.get(timeout=min(.1,max(.001,deadline-time.perf_counter())))
                except queue.Empty:continue
                if e is None:break
                if e.get('type')=='candidate':
                    # Geometry validation is costlier than Rust construction. Coalesce
                    # already-buffered improving candidates rather than validate an
                    # obsolete chain of smaller layouts and consume the whole budget.
                    while True:
                        try:new=q.get_nowait()
                        except queue.Empty:break
                        if new is None:stream_ended=True;break
                        if new.get('type')=='candidate':
                            if len(new['solution']['placements'])>=len(e['solution']['placements']):e=new
                        else:event(new)
                    if len(e['solution'].get('placements',[]))<=metrics['complete_sets']*sum(p['quantity'] for p in instance.raw['pieces']):
                        if stream_ended:break
                        continue
                    vstart=time.perf_counter()
                    # Validate the actual serialized coordinates that will be exported.
                    candidate=json.loads(json_fixed(e['solution']))
                    result=validate(instance,candidate)
                    validation_seconds+=time.perf_counter()-vstart
                    if result['valid'] and result['complete_sets']>metrics['complete_sets']:
                        best,metrics=candidate,result
                        if checkpoint:
                            atomic_json(checkpoint,best,True)
                            atomic_json(str(checkpoint)+'.report.json',dict(metrics={**metrics,'runtime':time.perf_counter()-start},events=events[-30:]))
                        event(dict(type='best',phase='validation',solution=best,metrics=metrics))
                    elif not result['valid']:
                        event(dict(type='rejected',phase='validation',errors=result['errors'][:5]))
                else:event(e)
                if stream_ended:break
            timed_out=time.perf_counter()>=deadline
        finally:
            from .processes import kill_tree
            kill_tree(process)
            process.wait(timeout=3)
            process.stdout.close();thread.join(timeout=.2)
        err.seek(0);error=err.read().decode('utf8',errors='replace')[-4000:]
        if process.returncode not in (0,None) and not timed_out and not (stop and stop.is_set()):
            engine_error=error or f'Engine exited {process.returncode}'
    elapsed=time.perf_counter()-start
    metrics={**metrics,'runtime':elapsed,'validation_seconds':validation_seconds,'method':method,'seed':seed,
             'time_limit':time_limit,'stopped':bool(stop and stop.is_set()),'deadline_reached':timed_out,
             'engine_error':engine_error,'official_checker':False,'production_engine':selected}
    event(dict(type='done',phase='complete',metrics=metrics,solution=best))
    return best,metrics,events
