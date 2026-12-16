"""Collect, independently verify and summarize completed measured studies.

Does not enable modules or publish anything. Original precontest snapshot is
never overwritten. Integration decisions remain explicit in acceptance docs.
"""
import sys,time,subprocess,json,shutil,hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
ROOT=Path(__file__).resolve().parents[1];CACHE=Path('C:/Users/lenovo/.cache/sa-sparrow-benchmarks');DEST=ROOT/'research/upgrades/benchmarks'
sys.path.insert(0,str(ROOT))
def main():
    import psutil
    psutil.Process().cpu_affinity([8,9,10,11])
    while not (CACHE/'strict-primary-complete.json').exists():time.sleep(2)
    names=['development-v3','validation-v1','stress-v1','held-out-v1','ablations-v1',
           'io-development-v1','io-validation-v1','io-stress-v1','io-held_out-v1','strict-primary-v1']
    summary=[]
    for name in names:
        folder=CACHE/name
        if not (folder/'results.csv').exists():raise RuntimeError('Incomplete study '+name)
        subprocess.run([sys.executable,'scripts/verify_upgrade_outputs.py',str(folder)],cwd=ROOT,check=True)
        subprocess.run([sys.executable,'scripts/report_upgrades.py',str(folder)],cwd=ROOT,check=True)
        manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
        verification=json.loads((folder/'verification.json').read_text(encoding='utf8'))
        summary.append(dict(study=name,runs=verification['runs'],all_valid=verification['all_valid'],all_counts_match=verification['all_counts_match'],clock_origin=manifest.get('clock_origin','CLI first-statement clock; diagnostic'),official_submission_checker=False))
        shutil.copytree(folder,DEST/name,dirs_exist_ok=True)
    certificates=[]
    from sa_sparrow.model import Instance
    from sa_sparrow.validator import validate
    for name in ['certificates-v1','integrated-certificates-v1']:
        folder=CACHE/name;rows=json.loads((folder/'rows.json').read_text(encoding='utf8'));checks=[]
        for row in rows:
            path=folder/f"{row['case']}_{row['method']}_{row['budget']}_{row['seed']}.json"
            inp=ROOT/'research/upgrades/stress'/f"{row['case']}.json"
            result=validate(Instance.parse(json.loads(inp.read_text(encoding='utf8'))),json.loads(path.read_text(encoding='utf8')))
            checks.append(dict(output=path.name,valid=result['valid'],counts_match=result['complete_sets']==row['complete_sets'],sha256=hashlib.sha256(path.read_bytes()).hexdigest(),post_run_input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest()))
        verification=dict(runs=len(checks),all_valid=all(x['valid'] for x in checks),all_counts_match=all(x['counts_match'] for x in checks),official_submission_checker=False,rows=checks)
        (folder/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf8')
        if not verification['all_valid'] or not verification['all_counts_match']:raise RuntimeError('Certificate output mismatch '+name)
        certificates.append({k:v for k,v in verification.items() if k!='rows'}|dict(study=name))
        shutil.copytree(folder,DEST/name,dirs_exist_ok=True)
    shutil.copytree(CACHE/'original-strip',DEST/'original-strip',dirs_exist_ok=True)
    for name in ['suite-complete.json','io-selection-before-held-out.json','io-study-complete.json','ablations-complete.json','strict-primary-complete.json']:
        shutil.copy2(CACHE/name,DEST/name)
    # Supplement the original diagnostic manifest without modifying its hashes.
    frozen=ROOT/'research/upgrades/baselines/D0-v3'
    diagnostic=json.loads((CACHE/'development-v3/manifest.json').read_text(encoding='utf8'))
    check={}
    for relative,expected in diagnostic['source_hashes'].items():
        normalized=relative.replace('\\','/')
        if normalized.startswith('engine-upgrades/src/'):
            path=frozen/'src'/Path(normalized).relative_to('engine-upgrades/src');check[normalized]=path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==expected
    payload=dict(studies=summary,certificate_studies=certificates,frozen_D0_diagnostic_source_matches=check,solver_outputs_official_checker=False,
        notes=['Original-strip widths are a different objective and are not complete-set scores.',
               'Certificate rows have independent per-output validation in their own paired harness.',
               'First-statement clock matrices remain diagnostic; startup-inclusive matrices are explicitly identified.'])
    (ROOT/'research/upgrades/evidence-summary.json').write_text(json.dumps(payload,indent=2),encoding='utf8')
    (CACHE/'evidence-complete.json').write_text(json.dumps({'runs':sum(x['runs'] for x in summary)+sum(x['runs'] for x in certificates)+30,'complete':True},indent=2))
    print('EVIDENCE COMPLETE',sum(x['runs'] for x in summary),flush=True)
if __name__=='__main__':main()
