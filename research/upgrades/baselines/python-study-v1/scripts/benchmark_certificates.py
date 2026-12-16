"""Paired boundary certificates vs immutable B2, all five wall budgets/two seeds."""
import sys,time,json,subprocess,argparse,os
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sa_sparrow.validator import validate
from sa_sparrow.model import Instance
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--wait-suite',action='store_true');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if a.wait_suite:
        while not Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks/suite-complete.json').exists():time.sleep(2)
    rows=[]
    for budget in [5,15,30,60,120]:
        for case in ['exact-border','circle-border','exact-clearance','circle-fabric-line']:
            inp=ROOT/'research/upgrades/stress'/f'{case}.json';inst=Instance.parse(json.loads(inp.read_text()))
            for seed in [42,123]:
                for method in ['B2','C0']:
                    output=out/f'{case}_{method}_{budget}_{seed}.json';start=time.perf_counter();peak=0;forced=False
                    if method=='B2':cmd=[sys.executable,str(ROOT/'dam_solver.py'),str(inp),str(output),'--variant','B2','--time-limit',str(budget),'--seed',str(seed),'--affinity','0']
                    else:cmd=[sys.executable,'-m','sa_sparrow.certificate_cli',str(inp),str(output),'--time-limit',str(budget),'--seed',str(seed),'--affinity','0']
                    with (out/f'{output.stem}.stdout.log').open('w',encoding='utf8') as log,(out/f'{output.stem}.stderr.log').open('w',encoding='utf8') as err:
                        process=subprocess.Popen(cmd,cwd=ROOT,stdout=log,stderr=err,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','RAYON_NUM_THREADS':'1','PYTHONUTF8':'1','DAM_ORIGIN':str(start)});owner=psutil.Process(process.pid);seen={}
                        while process.poll() is None:
                            try:
                                family=[owner,*owner.children(recursive=True)];peak=max(peak,sum(x.memory_info().rss for x in family));seen.update({x.pid:x.create_time() for x in family})
                            except psutil.NoSuchProcess:pass
                            if time.perf_counter()-start>=budget-.5:forced=True;break
                            time.sleep(.025)
                        for pid,created in reversed(list(seen.items())):
                            try:
                                x=psutil.Process(pid)
                                if x.create_time()==created:x.kill()
                            except psutil.NoSuchProcess:pass
                        process.wait(timeout=.2)
                    if not output.exists():output.write_text('{"placements":[]}',encoding='utf8')
                    metrics=validate(inst,json.loads(output.read_text(encoding='utf8')))
                    row={**metrics,'method':method,'case':case,'seed':seed,'budget':budget,'runtime':time.perf_counter()-start,'peak_memory_bytes':peak,'forced':forced,'returncode':process.returncode}
                    row['deadline_compliant']=row['runtime']<=budget;rows.append(row)
                    (out/'rows.json').write_text(json.dumps(rows,indent=2),encoding='utf8');print(case,method,budget,seed,row['complete_sets'],round(row['runtime'],3),flush=True)
    (out/'complete.json').write_text(json.dumps({'runs':len(rows),'all_valid':all(x['valid'] for x in rows),'all_within_deadline':all(x['deadline_compliant'] for x in rows)},indent=2))
if __name__=='__main__':main()
