"""Record augmentation source separately; never overwrite the original snapshot."""
import sys,json,hashlib,zipfile,datetime,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXCLUDE={'.git','.venv','.tools','node_modules','__pycache__','target','dist','.pytest_cache'}
EXT={'.py','.ps1','.rs','.ts','.tsx','.css','.mjs','.toml','.lock','.json','.ini','.md','.yaml','.yml','.patch','.html','.svg','.txt'}
def main():
    paths=set(ROOT.glob('*.md'))|set(ROOT.glob('*.py'))|set(ROOT.glob('requirements*.txt'))
    for name in ['Cargo.toml','Cargo.lock','pytest.ini','.gitignore','.cargo/config.toml','frontend/package.json','frontend/pnpm-lock.yaml']:
        p=ROOT/name
        if p.exists():paths.add(p)
    for directory in ['src','engine-baseline','engine-upgrades','sa_sparrow','backend','frontend','scripts','tests','patches','examples','research/upgrades/provenance','research/upgrades/baselines','research/upgrades/stress']:
        for p in (ROOT/directory).rglob('*'):
            if p.is_file() and p.suffix in EXT and not any(x in EXCLUDE for x in p.relative_to(ROOT).parts):paths.add(p)
    for name in ['research/splits.json','research/engine-revision.json','research/upgrades/acceptance-policy.json','research/upgrades/evidence-summary.json','research/upgrades/hardware.json',
                 'research/upgrades/default-selection-lock.json','research/upgrades/policy-implementation.json','research/upgrades/final-evidence.json','research/upgrades/verification-release.json',
                 'research/upgrades/cli-release.json','research/upgrades/web-release.json','research/upgrades/research-cli-release.json','research/upgrades/web-checker-release-default.json',
                 'research/upgrades/tests-release.xml','research/upgrades/rust-tests-release.txt']:
        if (ROOT/name).exists():paths.add(ROOT/name)
    files={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    now=datetime.datetime.now(datetime.timezone.utc);tag=now.strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]
    out=ROOT/'research/upgrades/precontest';out.mkdir(parents=True,exist_ok=True)
    original=ROOT/'research/precontest/manifest.json'
    manifest=dict(created_at_utc=now.isoformat(),client_timezone='Asia/Saigon',stage='private pre-contest research prototype',publication='local only; no automatic publish',independent_timestamp_proof=False,original_manifest_sha256=hashlib.sha256(original.read_bytes()).hexdigest() if original.exists() else None,files=files)
    archive=out/f'source-{tag}.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in files:z.write(ROOT/name,name)
        z.writestr('SOURCE_MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    target=out/f'manifest-{tag}.json';target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    (out/'latest.json').write_text(json.dumps(dict(manifest=target.name,archive=archive.name,files=len(files),archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest()),indent=2),encoding='utf8')
    print(json.dumps(dict(files=len(files),archive=str(archive)),ensure_ascii=True))
if __name__=='__main__':main()
