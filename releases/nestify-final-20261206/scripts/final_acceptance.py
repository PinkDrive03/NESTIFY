"""One fixed preflight / acceptance. Never tunes or rewrites solver source."""
from pathlib import Path
import os,sys,time,json,hashlib,subprocess,concurrent.futures,datetime
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sa_sparrow.validator import validate
import psutil
PLAN=json.loads((ROOT/'release-evidence/plan.json').read_text());SOURCE=Path(PLAN['source_root'])

def trial(input_path,method,budget,affinity,out):
    output=out/f'{input_path.stem}-{method}.json'
    if output.exists():raise RuntimeError('Refusing to overwrite completed trial')
    launch="import psutil,sys,runpy;psutil.Process().cpu_affinity([int(sys.argv[1])]);sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')"
    cmd=[sys.executable,'-c',launch,str(affinity),str(ROOT/'solver.py'),str(input_path),str(output),'--time-limit',str(budget),'--seed',str(PLAN['seed'])]
    env={**os.environ,'NESTIFY_ENGINE':method,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','RAYON_NUM_THREADS':'1','PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'}
    start=time.perf_counter();env['SA_SPARROW_ORIGIN']=str(start)
    process=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8');forced=False
    try:stdout,stderr=process.communicate(timeout=max(.1,budget-.15))
    except subprocess.TimeoutExpired:
        forced=True
        try:
            for child in reversed(psutil.Process(process.pid).children(recursive=True)):
                try:child.kill()
                except psutil.NoSuchProcess:pass
            process.kill()
        except psutil.NoSuchProcess:pass
        stdout,stderr=process.communicate()
    wall=time.perf_counter()-start
    output.with_suffix('.stderr.txt').write_text(stderr,encoding='utf8')
    try:
        solution=json.loads(output.read_text());verdict=validate(json.loads(input_path.read_text(encoding='utf-8-sig')),solution)
    except Exception as exc:verdict={'valid':False,'complete_sets':0,'errors':[str(exc)]}
    report=Path(str(output)+'.report.json');raw=json.loads(report.read_text()) if report.exists() else {}
    row={'dataset':input_path.name,'engine':method,'seed':PLAN['seed'],'budget':budget,'affinity':affinity,'wall':wall,'deadline_compliant':wall<=budget,'forced':forced,'exit':process.returncode,'validation':verdict,'metrics':raw.get('metrics',{}),'input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest() if output.exists() else None}
    output.with_suffix('.audit.json').write_text(json.dumps(row,indent=2));return row

def main():
    phase=sys.argv[1];out=ROOT/'release-evidence'/phase;out.mkdir(exist_ok=False)
    if phase=='preflight':items=[(SOURCE/x['input'],x['budget']) for x in PLAN['preflight']]
    else:
        paths=['src/main.rs','sa_sparrow/runner.py','sa_sparrow/production.py','sa_sparrow/supervisor.py','solver.py','target/release/da-sa-sparrow.exe','engines/frozen-b2.exe','release-evidence/plan.json']
        lock={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate_frozen_before_held_out':True,'files':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}}
        (ROOT/'release-evidence/candidate-lock.json').write_text(json.dumps(lock,indent=2))
        items=[(SOURCE/'vendor/ITHackathon/train'/n,PLAN['budget']) for n in PLAN['known_inputs']+PLAN['held_out']]
    def pair(task):
        index,(inp,budget)=task;affinity=PLAN['affinities'][index%len(PLAN['affinities'])];order=['B2','FINAL'] if index%2==0 else ['FINAL','B2'];rows=[trial(inp,m,budget,affinity,out) for m in order];print(json.dumps({'pair':index+1,'dataset':inp.name,'sets':{r['engine']:r['validation']['complete_sets'] for r in rows},'valid':all(r['validation']['valid'] for r in rows),'on_time':all(r['deadline_compliant'] for r in rows)}),flush=True);return rows
    # One worker queue per physical P core; pairs cannot collide on an affinity.
    def slot(s):
        result=[]
        for task in enumerate(items):
            if task[0]%len(PLAN['affinities'])==s:result.extend(pair(task))
        return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(PLAN['affinities'])) as pool:rows=sum(list(pool.map(slot,range(len(PLAN['affinities'])))),[])
    (out/'results.json').write_text(json.dumps(rows,indent=2));print('COMPLETE',phase,len(rows),flush=True)
if __name__=='__main__':main()
