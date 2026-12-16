"""Isolated experimental runner. A single atomic archive joins coordinates and metrics."""
import sys,time
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
STARTED=time.perf_counter()
import json,queue,threading,subprocess,tempfile,hashlib,os
from pathlib import Path
from .model import Instance
from .validator import validate
from .runner import json_fixed,atomic_json

ROOT=Path(__file__).resolve().parents[1]
VARIANTS={'D0':'','E1':'motif','E2':'cache','E3':'qmc','E4':'region',
          'E5':'motif,demand','E6':'motif,decompose','E7':'boundary',
          'E8-trial':'motif,qmc,region,demand,decompose,boundary,select'}

def main():
    input_path,archive_path,variant=sys.argv[1:4];seed=int(sys.argv[4]);deadline=float(sys.argv[5]);origin=float(sys.argv[6]);budget=float(sys.argv[7])
    instance=Instance.parse(json.loads(Path(input_path).read_text(encoding='utf-8-sig')))
    candidate_validator=lambda solution:validate(instance,solution)
    if variant in ('E2','E8-trial','B2-cache'):
        from .prepared_validator import PreparedValidator
        candidate_validator=PreparedValidator(instance).validate
    best={'placements':[]};metrics=validate(instance,best);serialized=json_fixed(best)
    first=None;best_at=0.;validation_seconds=0.;rejected=0;telemetry={};events=[];error=None
    reserve=min(8.,max(1.5,budget*.10));engine_deadline=deadline-reserve
    generation=0
    def emit(e):
        e={**e,'wall_elapsed':time.perf_counter()-origin};print(json.dumps(e,ensure_ascii=False),flush=True)
        events.append({k:v for k,v in e.items() if k!='solution'})
    def archive():
        nonlocal generation
        generation+=1
        # Immutable generations outside OneDrive: a killed write cannot corrupt
        # the previous complete solution/metrics pair. No overwrite race.
        folder=Path(archive_path);folder.mkdir(parents=True,exist_ok=True)
        atomic_json(folder/f'{generation:08d}.json',dict(solution_text=serialized,sha256=hashlib.sha256(serialized.encode()).hexdigest(),
            metrics={**metrics,'first_feasible_seconds':first,'best_solution_seconds':best_at,
                'validation_seconds':validation_seconds,'candidate_rejections':rejected,'variant':variant,'seed':seed,
                'official_checker':False,'engine_error':error},telemetry=telemetry,events=events[-200:]))
        for old in folder.glob('*.json'):
            if int(old.stem)<generation-1:
                try:old.unlink()
                except OSError:pass
    archive()
    engine=ROOT/'target'/'release'/'dam-sparrow.exe'
    if variant=='B1':cmd=[str(ROOT/'target/release/sparrow-iu-baseline.exe'),input_path]
    elif variant in ('B2','B2-cache'):cmd=[str(ROOT/'research/upgrades/baselines/B2/target/release/sa-sparrow.exe'),input_path]
    elif variant=='B3':cmd=[sys.executable,'-m','sa_sparrow.packingsolver_adapter',input_path]
    else:
        if variant not in VARIANTS:raise ValueError('Unknown experimental variant '+variant)
        cmd=[str(engine),input_path]
    cmd.extend([str(max(.01,engine_deadline-time.perf_counter())),str(seed)])
    if variant in ('B2','B2-cache'):cmd.append('M4')
    elif variant not in ('B1','B3'):cmd.extend([VARIANTS[variant],'--ack'])
    q=queue.Queue()
    with tempfile.TemporaryFile() as err:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stdin=subprocess.PIPE,stderr=err,text=True,encoding='utf8',bufsize=1)
        def reader():
            try:
                for line in p.stdout:
                    try:q.put(json.loads(line))
                    except (ValueError,TypeError):pass
            finally:q.put(None)
        t=threading.Thread(target=reader,daemon=True);t.start()
        try:
            while time.perf_counter()<engine_deadline:
                try:e=q.get(timeout=min(.05,max(.001,engine_deadline-time.perf_counter())))
                except queue.Empty:continue
                if e is None:break
                if e.get('type')=='candidate':
                    stream_ended=False
                    if not e.get('requires_ack'):
                        # Preserve the legacy asynchronous adapter's coalescing;
                        # otherwise candidate validation backlog penalizes B2.
                        while True:
                            try:new=q.get_nowait()
                            except queue.Empty:break
                            if new is None:stream_ended=True;break
                            if new.get('type')=='candidate':
                                if len(new['solution']['placements'])>=len(e['solution']['placements']):e=new
                            elif new.get('type')=='telemetry':telemetry=new
                            else:emit(new)
                    accepted=False;vstart=time.perf_counter()
                    try:
                        text=json_fixed(e['solution']);candidate=json.loads(text);result=candidate_validator(candidate)
                        accepted=result['valid']
                        if accepted and result['complete_sets']>=metrics['complete_sets']:
                            improved=result['complete_sets']>metrics['complete_sets']
                            if improved:
                                best,metrics,serialized=candidate,result,text;best_at=time.perf_counter()-origin
                                if first is None and metrics['complete_sets']>0:first=best_at
                            # An equal-set layout may warm-start native compression,
                            # but the published best archive is monotone in set count.
                            if improved:archive();emit(dict(type='best',metrics=metrics))
                        elif not accepted:rejected+=1;emit(dict(type='rejected',errors=result['errors'][:3]))
                    except Exception as exc:rejected+=1;emit(dict(type='rejected',error=str(exc)))
                    validation_seconds+=time.perf_counter()-vstart
                    if e.get('requires_ack'):
                        try:p.stdin.write(json.dumps({'accepted':accepted})+'\n');p.stdin.flush()
                        except (OSError,BrokenPipeError):break
                    if stream_ended:break
                elif e.get('type')=='telemetry':telemetry=e
                else:emit(e)
        finally:
            from .processes import kill_tree
            kill_tree(p)
            p.wait(timeout=2);p.stdout.close();p.stdin.close();t.join(timeout=.2)
        err.seek(0);diagnostic=err.read().decode('utf8',errors='replace')[-4000:]
        if p.returncode and time.perf_counter()<engine_deadline-.05:error=diagnostic or f'Exit {p.returncode}'
    # Independent validation is repeated on the exact archived/exported decimal JSON.
    final=validate(instance,json.loads(serialized))
    if not final['valid']:
        serialized=json_fixed({'placements':[]});metrics=validate(instance,json.loads(serialized));error='Final validation failed; empty fallback'
    else:metrics=final
    archive();emit(dict(type='done',metrics=metrics,telemetry=telemetry))

if __name__=='__main__':main()
