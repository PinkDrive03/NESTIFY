"""Summarize the single acceptance, preserving all regressions and fixed policy."""
from pathlib import Path
import json,hashlib,statistics,datetime
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'release-evidence/acceptance/results.json').read_text());plan=json.loads((ROOT/'release-evidence/plan.json').read_text());lock=json.loads((ROOT/'release-evidence/candidate-lock.json').read_text())
assert all(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h for n,h in lock['files'].items())
assert len(rows)==24
index={(r['dataset'],r['engine']):r for r in rows};pairs=[]
for name in plan['known_inputs']+plan['held_out']:
 a,b=index[(name,'FINAL')],index[(name,'B2')]
 pairs.append({'dataset':name,'held_out':name in plan['held_out'],'delta_sets':a['validation']['complete_sets']-b['validation']['complete_sets'],'B2':b['validation']['complete_sets'],'FINAL':a['validation']['complete_sets']})
summary={}
for method in ['B2','FINAL']:
 r=[x for x in rows if x['engine']==method]
 summary[method]={'runs':len(r),'complete_sets':sum(x['validation']['complete_sets'] for x in r),'utilization':statistics.mean(x['validation'].get('utilization',0) for x in r),'waste_m2':sum(x['validation'].get('waste_area',0) for x in r)/1e6,'mean_wall':statistics.mean(x['wall'] for x in r),'max_wall':max(x['wall'] for x in r),'valid':sum(x['validation']['valid'] for x in r),'on_time':sum(x['deadline_compliant'] for x in r),'errors':sum(x['exit']!=0 or bool(x['metrics'].get('engine_error')) or x['forced'] for x in r)}
a,b=summary['FINAL'],summary['B2']
conditions={'all_outputs_valid':all(x['validation']['valid'] for x in rows),'all_commands_within_120':all(x['deadline_compliant'] for x in rows),'no_worker_errors':not a['errors'] and not b['errors'],'strictly_more_total_sets':a['complete_sets']>b['complete_sets'],'aggregate_utilization_improved':a['utilization']>b['utilization'],'aggregate_waste_reduced':a['waste_m2']<b['waste_m2'],'no_dataset_set_regression':all(p['delta_sets']>=0 for p in pairs)}
passed=all(conditions.values());gate={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':passed,'conditions':conditions,'summary':summary,'pairs':pairs,'wins':sum(p['delta_sets']>0 for p in pairs),'ties':sum(p['delta_sets']==0 for p in pairs),'losses':sum(p['delta_sets']<0 for p in pairs),'worst_case':min(p['delta_sets'] for p in pairs),'default':'FINAL' if passed else 'B2','held_out_tuning':False,'official_submission_checker':False}
(ROOT/'release-evidence/gate.json').write_text(json.dumps(gate,indent=2))
config=json.loads((ROOT/'release.json').read_text());config.update(default_engine=gate['default'],gate_status='passed' if passed else 'failed-retain-B2');(ROOT/'release.json').write_text(json.dumps(config,indent=2))
lines=['# Final release acceptance','','24 actual CLI runs; twelve official inputs, common seed42 and120s budget. Same CPU affinity within each pair. Candidate locked before held-out. No tuning after these results.','','| Engine | Sets total | Utilization aggregate | Waste total m² | Mean wall s | Max wall s | Valid | On time | Errors |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for method,m in summary.items():lines.append(f"| {method} | {m['complete_sets']} | {m['utilization']*100:.4f}% | {m['waste_m2']:.6f} | {m['mean_wall']:.3f} | {m['max_wall']:.3f} | {m['valid']}/12 | {m['on_time']}/12 | {m['errors']} |")
lines+=['',f"Wins/ties/losses: {gate['wins']}/{gate['ties']}/{gate['losses']}; worst delta {gate['worst_case']}. Gate passed: {passed}. Production default: {gate['default']}.",'','| Dataset | Held-out | B2 | Candidate | Delta |','|---|---|---:|---:|---:|']
for p in pairs:lines.append(f"| {p['dataset']} | {p['held_out']} | {p['B2']} | {p['FINAL']} | {p['delta_sets']:+d} |")
lines+=['','E4/E7/C0 and all motif/QMC/select portfolios remain off. The candidate is retained for reproducibility even if rejected. Mean utilization is total occupied area / total sheet area because all twelve sheets have the same9m² area. A total-set improvement does not excuse any per-dataset regression. Runtime is measured before process launch through process exit, including internal validation and JSON export; post-hoc verification is separate. No official submission checker was available.']
(ROOT/'release-evidence/SUMMARY.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(gate))
