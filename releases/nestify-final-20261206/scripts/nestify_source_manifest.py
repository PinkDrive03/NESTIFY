"""Create a separate private Nestify snapshot without replacing earlier research evidence."""
from pathlib import Path
import datetime,hashlib,json,uuid,zipfile
ROOT=Path(__file__).resolve().parents[1]

def main():
    prior=ROOT/'research/upgrades/precontest/source-20261206T094315Z-b7f04a.zip'
    with zipfile.ZipFile(prior) as z:
        paths={n for n in z.namelist() if n!='SOURCE_MANIFEST.json' and (ROOT/n).is_file()}
    for folder in ['frontend/public','research/ui']:
        paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in {'.png','.svg','.md','.json','.csv','.xml'} and 'precontest' not in p.relative_to(ROOT/folder).parts)
    paths.add('scripts/nestify_source_manifest.py')
    files={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in sorted(paths)}
    now=datetime.datetime.now(datetime.timezone.utc)
    tag=now.strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]
    out=ROOT/'research/ui/precontest';out.mkdir(exist_ok=True)
    manifest={'created_at_utc':now.isoformat(),'timezone':'Asia/Saigon','stage':'private Nestify UI prototype','publication':'local only','independent_timestamp_proof':False,'prior_snapshot':prior.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),'files':files}
    archive=out/f'nestify-source-{tag}.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for name in files:z.write(ROOT/name,name)
        z.writestr('SOURCE_MANIFEST.json',json.dumps(manifest,indent=2,ensure_ascii=False))
    with zipfile.ZipFile(archive) as z:
        assert all(hashlib.sha256(z.read(name)).hexdigest()==sha for name,sha in files.items())
    target=out/f'manifest-{tag}.json';target.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
    result={'archive':archive.name,'manifest':target.name,'files':len(files),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'verified':True}
    (out/'latest.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result))

if __name__=='__main__':main()
