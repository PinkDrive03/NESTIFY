"""Sequential, real measurements only. Default corpus is development, never held-out."""
from pathlib import Path
import argparse,json,sys,time,platform,subprocess,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sa_sparrow.runner import ROOT,run,atomic_json
from sa_sparrow.supervisor import supervised_run

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--count',type=int,default=3);p.add_argument('--time-limit',type=float,default=10)
    p.add_argument('--seeds',default='42');p.add_argument('--methods',default='M0,M1,M2,M3,M4,no-set,no-repair,no-adaptive')
    p.add_argument('--split',choices=['development','validation','held_out'],default='development')
    p.add_argument('--allow-held-out',action='store_true');p.add_argument('--output',default='research/benchmarks/smoke')
    a=p.parse_args()
    if a.split=='held_out' and not a.allow_held_out:p.error('Explicit --allow-held-out required for final frozen evaluation')
    splits=json.loads((ROOT/'research/splits.json').read_text());ids=splits[a.split][:a.count]
    out=ROOT/a.output;out.mkdir(parents=True,exist_ok=True)
    metadata=dict(date='2026-12-06',platform=platform.platform(),processor=platform.processor(),python=sys.version,
                  cpu_count=__import__('os').cpu_count(),split=a.split,files=ids,time_limit=a.time_limit,
                  methods=a.methods,seeds=a.seeds,checker='internal-shapely-f64',official_checker=False,
                  comparison_eligible=True,source_revision=subprocess.run(['git','rev-parse','--verify','HEAD'],capture_output=True,text=True).stdout.strip() or 'uncommitted-prototype',
                  source_hashes={str(p.relative_to(ROOT)):__import__('hashlib').sha256(p.read_bytes()).hexdigest()
                                 for p in [ROOT/'src/main.rs',ROOT/'sa_sparrow/runner.py',ROOT/'sa_sparrow/validator.py',ROOT/'sa_sparrow/packingsolver_adapter.py',ROOT/'sa_sparrow/supervisor.py',ROOT/'sa_sparrow/worker.py',ROOT/'patches/sparrow-deadline.patch']},
                  engine_binary_sha256=__import__('hashlib').sha256((ROOT/'target/release'/('sa-sparrow.exe' if __import__('os').name=='nt' else 'sa-sparrow')).read_bytes()).hexdigest())
    atomic_json(out/'environment.json',metadata)
    rows=[]
    for name in ids:
        for seed in map(int,a.seeds.split(',')):
            for method in a.methods.split(','):
                started=time.perf_counter()
                try:
                    sol,metrics,events=supervised_run(ROOT/'vendor/ITHackathon/train'/name,a.time_limit,seed,method)
                    status='engine-error' if metrics['engine_error'] else 'measured'
                    row=dict(dataset=name,split=a.split,status=status,**{k:v for k,v in metrics.items() if k!='errors'})
                    atomic_json(out/f'{Path(name).stem}-{method}-{seed}.json',dict(solution=sol,metrics=metrics,events=events))
                except Exception as e:
                    row=dict(dataset=name,split=a.split,method=method,seed=seed,status='unavailable',error=str(e),runtime=time.perf_counter()-started,time_limit=a.time_limit)
                rows.append(row)
                keys=sorted(set().union(*(r.keys() for r in rows)))
                with (out/'results.csv').open('w',encoding='utf8',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
                print(json.dumps(row,ensure_ascii=True),flush=True)
    atomic_json(out/'results.json',rows)

if __name__=='__main__':main()
