"""Experimental certificate worker. Exit 2 means native search is still required."""
import sys,time
START=time.perf_counter()
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
import argparse,json,os
START=float(os.environ.get('DAM_ORIGIN',START))
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--time-limit',type=float,default=120);p.add_argument('--seed',type=int,default=42);p.add_argument('--affinity',type=int)
    a=p.parse_args()
    if not .5<=a.time_limit<=120:p.error('time-limit must be in [0.5,120]')
    if a.affinity is not None:
        import psutil
        psutil.Process().cpu_affinity([a.affinity])
    from .model import Instance
    from .certificates import certify
    from .runner import atomic_json
    inst=Instance.parse(json.loads(Path(a.input).read_text(encoding='utf-8-sig')))
    result=certify(inst)
    if result is None:print(json.dumps({'certificate_available':False}));return 2
    solution,metrics,proof=result
    atomic_json(a.output,solution,True)
    found=time.perf_counter()-START
    metrics={**metrics,'runtime':found,'first_feasible_seconds':found if metrics['complete_sets'] else None,'best_solution_seconds':found if metrics['complete_sets'] else 0.,'certificate':proof,'seed':a.seed,'time_limit':a.time_limit,'official_checker':False}
    atomic_json(str(a.output)+'.report.json',dict(metrics=metrics))
    print(json.dumps(metrics));return 0 if time.perf_counter()-START<=a.time_limit else 1
if __name__=='__main__':raise SystemExit(main())
