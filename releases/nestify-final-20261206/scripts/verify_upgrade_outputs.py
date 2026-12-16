"""Post-run independent validation; not counted as solver runtime or tuning."""
import argparse,json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sa_sparrow.model import Instance
from sa_sparrow.validator import validate
def main():
    p=argparse.ArgumentParser();p.add_argument('folder');args=p.parse_args();folder=Path(args.folder)
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'));inputs={Path(name).name:ROOT/name for name in manifest['inputs']}
    instances={name:Instance.parse(json.loads(path.read_text(encoding='utf-8-sig'))) for name,path in inputs.items()};rows=[]
    for report_path in sorted(folder.glob('*.json.report.json')):
        report=json.loads(report_path.read_text(encoding='utf8'));m=report['metrics'];suffix=f"_{m['variant']}_{int(m['time_limit'])}_{m['seed']}.json.report.json";name=report_path.name.removesuffix(suffix)+'.json'
        output=report_path.with_name(report_path.name.removesuffix('.report.json'));text=output.read_text(encoding='utf8');result=validate(instances[name],json.loads(text))
        rows.append(dict(output=output.name,input=name,sha256=hashlib.sha256(text.encode()).hexdigest(),valid=result['valid'],complete_sets=result['complete_sets'],reported_sets=m['complete_sets'],counts_match=result['complete_sets']==m['complete_sets'],errors=result['errors'][:5]))
    summary=dict(runs=len(rows),all_valid=all(x['valid'] for x in rows),all_counts_match=all(x['counts_match'] for x in rows),official_submission_checker=False,rows=rows)
    (folder/'verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in summary.items() if k!='rows'}))
    return 0 if summary['all_valid'] and summary['all_counts_match'] else 1
if __name__=='__main__':raise SystemExit(main())
