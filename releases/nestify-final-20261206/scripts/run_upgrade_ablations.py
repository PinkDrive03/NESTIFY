"""Predeclared leave-one-out flags; wait for other trials to release P cores."""
import json,sys,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks')
while not (OUT/'certificates-v1/complete.json').exists():time.sleep(2)
methods=['A-full','A-no-motif','A-no-qmc','A-no-region','A-no-demand','A-no-decompose','A-no-boundary','A-no-cache','A-no-select']
result=subprocess.run([sys.executable,'scripts/benchmark_upgrades.py','--out',str(OUT/'ablations-v1'),'--solver','ablation_solver.py','--methods',*methods,'--budgets','15','30','--seeds','42','123','--count','2','--workers','4'],cwd=ROOT)
if result.returncode:raise SystemExit(result.returncode)
(OUT/'ablations-complete.json').write_text(json.dumps({'complete':True,'predeclared_flags':methods,'held_out_tuning':False},indent=2))
