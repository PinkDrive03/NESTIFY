"""Repeat primary variants with externally anchored startup-inclusive clocks.

The earlier development matrix remains diagnostic data, not silently relabeled.
"""
import sys,time,subprocess,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks')
while not (OUT/'io-study-complete.json').exists():time.sleep(2)
methods=['B1','B2','B3','D0','E1','E2','E3','E4','E5','E6','E7','E8-trial','B2-cache']
r=subprocess.run([sys.executable,'scripts/benchmark_upgrades.py','--out',str(OUT/'strict-primary-v1'),'--methods',*methods,'--budgets','5','15','30','60','120','--seeds','42','123','--count','1','--workers','4'],cwd=ROOT)
if r.returncode:raise SystemExit(r.returncode)
(OUT/'strict-primary-complete.json').write_text(json.dumps({'complete':True,'external_clock_origin':True},indent=2))
