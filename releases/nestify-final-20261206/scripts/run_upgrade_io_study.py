"""Predeclared IO/snapshot study; selection locks before held-out evaluation."""
import sys,time,subprocess,json,statistics,datetime
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks')
while not (OUT/'ablations-complete.json').exists():time.sleep(2)
def run(split,count,methods,folder,extra=None):
    cmd=[sys.executable,'scripts/benchmark_upgrades.py','--out',str(OUT/folder),'--solver','ablation_solver.py','--split',split,'--count',str(count),'--methods',*methods,'--budgets','5','15','30','60','120','--seeds','42','123','--workers','4']
    if extra:cmd=cmd[:cmd.index('--budgets')]+extra
    print('START IO STUDY',folder,flush=True);r=subprocess.run(cmd,cwd=ROOT)
    if r.returncode:raise SystemExit(r.returncode)
def load(folder):
    result={}
    for path in (OUT/folder).glob('*.json.report.json'):
        m=json.loads(path.read_text(encoding='utf8'))['metrics'];suffix=f"_{m['variant']}_{int(m['time_limit'])}_{m['seed']}.json.report.json"
        case=path.name.removesuffix(suffix);result[(m['variant'],case,m['time_limit'],m['seed'])]=m
    return result
run('development',2,['B2','D0','IO0','IO1'],'io-development-v1')
run('validation',1,['B2','IO0','IO1'],'io-validation-v1')
stress=[p for p in sorted((ROOT/'research/upgrades/stress').glob('*.json')) if p.name!='generation.json']
run('development',2,['B2','IO0','IO1'],'io-stress-v1',['--budgets','5','15','--seeds','42','123','--workers','4','--inputs',*map(str,stress)])
criteria={}
for method in ['IO0','IO1']:
    stages={};ok=True;total=0
    for stage in ['development','validation','stress']:
        data=load('io-'+stage+'-v1');deltas=[];reliable=True
        for (name,case,budget,seed),m in data.items():
            if name!=method:continue
            b=data[('B2',case,budget,seed)]
            reliable &= bool(m['valid'] and m['deadline_compliant'] and not m.get('engine_error'))
            n=m['complete_sets'] if m['valid'] and m['deadline_compliant'] else 0
            baseline=b['complete_sets'] if b['valid'] and b['deadline_compliant'] else 0
            deltas.append(n-baseline)
        reliable &= len(deltas)=={'development':20,'validation':10,'stress':len(stress)*4}[stage]
        mean=statistics.mean(deltas) if deltas else 0;worst=min(deltas) if deltas else -999
        stages[stage]=dict(pairs=len(deltas),mean_set_delta=mean,worst_set_delta=worst,reliable=reliable)
        ok &= reliable and worst>=-1 and (mean>0 if stage!='stress' else mean>=0)
        total+=sum(deltas)
    criteria[method]=dict(eligible=bool(ok),total_set_delta=total,stages=stages)
eligible=[m for m in criteria if criteria[m]['eligible']]
selected=max(eligible,key=lambda m:(criteria[m]['total_set_delta'],m=='IO0')) if eligible else None
selection=dict(selected=selected,criteria=criteria,locked_before_held_out=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),held_out_used=False,tie_policy='IO0 is simpler if total quality ties')
path=OUT/'io-selection-before-held-out.json'
if path.exists():raise RuntimeError('Selection already locked; do not overwrite after held-out exposure')
path.write_text(json.dumps(selection,indent=2));print('LOCKED IO SELECTION',selected,flush=True)
# Both predeclared variants are reported for transparency. Only the previously
# selected candidate can be accepted; a failed held-out confirmation falls back
# to B2, never to the other variant selected using these held-out outcomes.
run('held_out',1,['B2','IO0','IO1'],'io-held_out-v1')
(OUT/'io-study-complete.json').write_text(json.dumps({'complete':True,'native_core_parameters_changed':False,'held_out_tuning':False,'selection_file':str(path)},indent=2))
