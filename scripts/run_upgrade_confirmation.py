"""Predeclared follow-up suite. Wait for development, then use the same four cores.

No tuning from held-out outcomes. Research parameters/binaries remain frozen.
"""
import subprocess,sys,time,json
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks')
def run(args):
    print('START',args,flush=True)
    r=subprocess.run([sys.executable,*map(str,args)],cwd=ROOT)
    if r.returncode:raise RuntimeError(f'Suite step failed: {r.returncode}')
def main():
    while not (OUT/'development-v3/results.csv').exists():time.sleep(2)
    common=['--budgets','5','15','30','60','120','--seeds','42','123','--workers','4']
    if not (OUT/'original-strip/results.json').exists():run(['scripts/benchmark_original_strip.py','--out',OUT/'original-strip','--cases','fu','albano','gardeyn4_c'])
    if not (OUT/'validation-v1/results.csv').exists():run(['scripts/benchmark_upgrades.py','--out',OUT/'validation-v1','--split','validation','--count','2','--methods','B2','D0','E8-trial','B2-cache',*common])
    stress=sorted((ROOT/'research/upgrades/stress').glob('*.json'));stress=[p for p in stress if p.name!='generation.json']
    if not (OUT/'stress-v1/results.csv').exists():run(['scripts/benchmark_upgrades.py','--out',OUT/'stress-v1','--methods','B2','D0','E7','E8-trial','--budgets','5','15','--seeds','42','123','--workers','4','--inputs',*stress])
    # Confirmation only: these outcomes never alter flags/parameters.
    if not (OUT/'held-out-v1/results.csv').exists():run(['scripts/benchmark_upgrades.py','--out',OUT/'held-out-v1','--split','held_out','--count','2','--methods','B2','E8-trial',*common])
    (OUT/'suite-complete.json').write_text(json.dumps({'complete':True,'held_out_tuning':False,'parameters_changed_after_registration':False},indent=2))
    print('CONFIRMATION SUITE DONE',flush=True)
if __name__=='__main__':main()
