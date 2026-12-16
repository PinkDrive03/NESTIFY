"""Audit source data and freeze disjoint development/validation/held-out splits."""
from pathlib import Path
import json,hashlib,random,subprocess,platform,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sa_sparrow.model import Instance

def main():
    root=Path(__file__).resolve().parents[1];files=sorted((root/'vendor/ITHackathon/train').glob('*.json'))
    rows=[]
    for path in files:
        b=path.read_bytes();inst=Instance.parse(json.loads(b))
        rows.append(dict(file=path.name,sha256=hashlib.sha256(b).hexdigest(),**inst.summary()))
    ids=[x['file'] for x in rows];random.Random(20261206).shuffle(ids)
    out=root/'research';out.mkdir(exist_ok=True)
    splits=dict(seed=20261206,development=ids[:600],validation=ids[600:800],held_out=ids[800:])
    (out/'splits.json').write_text(json.dumps(splits,indent=2),encoding='utf8')
    summary=dict(files=len(rows),types_range=[min(len(x['features']) for x in rows),max(len(x['features']) for x in rows)],
                 pieces_range=[min(x['pieces_per_set'] for x in rows),max(x['pieces_per_set'] for x in rows)],
                 vertices_range=[min(f['vertices'] for x in rows for f in x['features']),max(f['vertices'] for x in rows for f in x['features'])],
                 circles=sum(f['kind']=='circle' for x in rows for f in x['features']),
                 commits={name:subprocess.check_output(['git','-C',str(root/'vendor'/name),'rev-parse','HEAD'],text=True).strip() for name in ['ITHackathon','sparrow','jagua-rs','packingsolver']})
    (out/'dataset-audit.json').write_text(json.dumps(dict(summary=summary,instances=rows),indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
