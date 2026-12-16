"""Generate tables and paired comparisons from measured artifacts only."""
from __future__ import annotations
import argparse,json,math,sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
CONTROLS={'B1':'B2','B3':'B2','D0':'B2','E1':'D0','E2':'D0','E3':'D0','E4':'D0','E5':'E1','E6':'E1','E7':'D0','E8-trial':'B2','B2-cache':'B2'}
def table(frame,columns):
    if frame.empty:return 'No measured rows.\n'
    lines=['| '+' | '.join(columns)+' |','|'+'|'.join(['---']*len(columns))+'|']
    for _,row in frame.iterrows():
        def fmt(x):
            if pd.isna(x):return 'unavailable'
            if isinstance(x,(int,)):return str(x)
            if isinstance(x,(float,)):return f'{x:.4f}'
            return str(x)
        lines.append('| '+' | '.join(fmt(row[c]) for c in columns)+' |')
    return '\n'.join(lines)+'\n'

def report(folder):
    records=[]
    from sa_sparrow.model import Instance
    summaries={}
    manifest_path=folder/'manifest.json'
    if manifest_path.exists():
        for name in json.loads(manifest_path.read_text(encoding='utf8')).get('inputs',{}):
            path=ROOT/name
            if path.exists():summaries[path.name]=Instance.parse(json.loads(path.read_text(encoding='utf-8-sig')))
    for path in sorted(folder.glob('*.json.report.json')):
        raw=json.loads(path.read_text(encoding='utf8'));m=raw['metrics'];name=path.name.split('_');dataset='_'.join(name[:2])+'.json'
        row={**{k:v for k,v in m.items() if not isinstance(v,(dict,list))},'dataset':dataset,'method':m['variant'],'budget':m['time_limit']}
        tel=raw.get('telemetry',{});row['sample_evaluations_per_second']=tel.get('sample_evaluations_per_second');row['telemetry_partial']=tel.get('partial',False)
        records.append(row)
    if not records:return None
    df=pd.DataFrame(records)
    # Filenames of synthetic inputs do not follow official set_NNNNNN naming.
    for index,path in enumerate(sorted(folder.glob('*.json.report.json'))):
        m=records[index];suffix=f"_{m['method']}_{int(m['budget'])}_{m['seed']}.json.report.json";df.loc[index,'dataset']=path.name.removesuffix(suffix)+'.json'
    for key in ['utilization','waste_area','optimality_gap','first_feasible_seconds','best_solution_seconds','validation_seconds','sample_evaluations_per_second']:
        if key not in df:df[key]=float('nan')
    for index,row in df.iterrows():
        inst=summaries.get(row.dataset)
        if inst is None:continue
        n=row.complete_sets;area=inst.raw['L']*inst.raw['W']
        for key,value in {'utilization':n*inst.area_set/area,'waste_area':area-n*inst.area_set,'optimality_gap':(inst.upper_bound-n)/inst.upper_bound if inst.upper_bound else 0}.items():
            if pd.isna(df.loc[index,key]):df.loc[index,key]=value
    df['failed_worker']=df.get('engine_error',pd.Series(index=df.index,dtype=object)).notna()
    df['over_budget']=~df['deadline_compliant'].fillna(False).astype(bool)
    df['valid']=df['valid'].fillna(False).astype(bool)
    df['positive_feasible']=df['valid']&(df['complete_sets']>0)
    df['effective_sets']=df['complete_sets'].where(df['valid']&~df['over_budget'],0)
    df['peak_mib']=df['peak_memory_bytes']/1024**2
    groups=df.groupby(['method','budget'],sort=True)
    summary=groups.agg(runs=('complete_sets','size'),mean_sets=('complete_sets','mean'),mean_effective_sets=('effective_sets','mean'),validity_rate=('valid','mean'),positive_feasible_rate=('positive_feasible','mean'),over_budget=('over_budget','sum'),worker_errors=('failed_worker','sum'),mean_runtime=('runtime','mean'),mean_waste=('waste_area','mean'),mean_utilization=('utilization','mean'),mean_gap=('optimality_gap','mean'),mean_peak_mib=('peak_mib','mean'),mean_first_feasible=('first_feasible_seconds','mean'),mean_time_to_best=('best_solution_seconds','mean'),mean_sample_evals_per_second=('sample_evaluations_per_second','mean')).reset_index()
    keys=['dataset','budget','seed'];pairs=[]
    comparisons=list(CONTROLS.items())+[(x,'A-full') for x in df.method.unique() if x.startswith('A-no-')]+[('IO0','B2'),('IO0','D0'),('IO1','IO0'),('IO1','B2')]
    for method,control in comparisons:
        a=df[df.method==method];b=df[df.method==control]
        if a.empty or b.empty:continue
        paired=a.merge(b,on=keys,suffixes=('_enhanced','_control'),validate='one_to_one');paired['delta']=paired['effective_sets_enhanced']-paired['effective_sets_control'];paired['waste_saved']=paired['waste_area_control']-paired['waste_area_enhanced'];paired['runtime_delta']=paired['runtime_enhanced']-paired['runtime_control']
        for budget,g in paired.groupby('budget'):
            pairs.append(dict(method=method,control=control,budget=budget,pairs=len(g),wins=int((g.delta>0).sum()),ties=int((g.delta==0).sum()),losses=int((g.delta<0).sum()),mean_set_delta=g.delta.mean(),worst_set_delta=g.delta.min(),best_set_delta=g.delta.max(),mean_waste_saved=g.waste_saved.mean(),mean_runtime_delta=g.runtime_delta.mean()))
    pair_df=pd.DataFrame(pairs)
    # Variance is computed within dataset/budget across seeds, not across inputs.
    variance=df.groupby(['method','dataset','budget']).agg(seed_count=('seed','nunique'),set_variance=('effective_sets',lambda x:x.var(ddof=1)),runtime_variance=('runtime',lambda x:x.var(ddof=1))).reset_index()
    df.to_csv(folder/'measured.csv',index=False);summary.to_csv(folder/'summary.csv',index=False);pair_df.to_csv(folder/'paired.csv',index=False);variance.to_csv(folder/'seed-variance.csv',index=False)
    text='# Measured benchmark report\n\n'+f'{len(df)} runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.\n\n'
    text+=table(summary,['method','budget','runs','mean_sets','mean_effective_sets','validity_rate','positive_feasible_rate','over_budget','worker_errors','mean_runtime'])+'\n'
    text+='## Paired comparisons\n\nE5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.\n\n'
    text+=table(pair_df,['method','control','budget','pairs','wins','ties','losses','mean_set_delta','worst_set_delta','mean_waste_saved'])+'\n'
    text+='## Limits\n\nFinite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.\n'
    (folder/'REPORT.md').write_text(text,encoding='utf8')
    return dict(folder=str(folder),runs=len(df),over_budget=int(df.over_budget.sum()),worker_errors=int(df.failed_worker.sum()),invalid=int((~df.valid).sum()))

def main():
    p=argparse.ArgumentParser();p.add_argument('folders',nargs='+');a=p.parse_args();reports=[]
    for name in a.folders:
        result=report(Path(name));
        if result:reports.append(result)
    print(json.dumps(reports,ensure_ascii=False))
if __name__=='__main__':main()
