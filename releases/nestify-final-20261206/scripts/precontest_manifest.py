"""Record all first-party source and document bytes without publishing anything."""
from pathlib import Path
import hashlib,json,datetime,zipfile,os
ROOT=Path(__file__).resolve().parents[1]
exclude={'.git','.venv','.tools','target','vendor','node_modules','dist','__pycache__','.pytest_cache','runs','sources','precontest'}
files=[]
for folder,dirs,names in os.walk(ROOT):
    dirs[:]=[d for d in dirs if d not in exclude]
    for name in names:
        p=Path(folder)/name
        if not name.endswith(('.pyc','.tsbuildinfo','.log')) and not name.startswith('precontest-'):
            files.append(p)
files.sort()
out=ROOT/'research/precontest';out.mkdir(exist_ok=True)
rows=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
manifest=dict(created_at=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).isoformat(),
              classification='Pre-contest research prototype, AI-assisted. Not a final competition submission.',
              publication='local-only; not published',files=rows)
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
with zipfile.ZipFile(out/'source-snapshot.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(ROOT).as_posix())
    z.write(out/'manifest.json','PRECONTEST_MANIFEST.json')
print(json.dumps(dict(files=len(files),archive=str(out/'source-snapshot.zip')),ensure_ascii=True))
