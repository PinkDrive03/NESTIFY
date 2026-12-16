"""Create an integrity manifest and portable ZIP; never package runtime secrets."""
import argparse,hashlib,json,os,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKIP={'.git','.venv','node_modules','.runtime','.vercel','__pycache__','.pytest_cache'}
def shipped():
    for base,dirs,names in os.walk(ROOT,followlinks=True):
        folder=Path(base);rel=folder.relative_to(ROOT)
        dirs[:]=[d for d in dirs if d not in SKIP and not (d=='target' and 'vendor' in rel.parts)]
        for name in names:
            file=folder/name;path=file.relative_to(ROOT).as_posix()
            if path.startswith('runs/') or name.startswith('.env') or name.endswith(('.pyc','.log')) or name=='release-manifest.json':continue
            yield path,file
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--manifest-only',action='store_true');args=parser.parse_args()
    files=sorted(shipped());config=json.loads((ROOT/'release.json').read_text())
    manifest={'version':config['version'],'files':{p:hashlib.sha256(f.read_bytes()).hexdigest() for p,f in files if p!='release.json'}}
    mf=ROOT/'release-manifest.json';mf.write_text(json.dumps(manifest,indent=2),encoding='utf8')
    if args.manifest_only:print('Manifest:',len(manifest['files']),'files');return
    output=ROOT.parent/('nestify-industrial-20261207.zip' if config['version'].startswith('2026.12.07-industrial') else ROOT.name+'.zip')
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path,file in files:archive.write(file,ROOT.name+'/'+path)
        archive.write(mf,ROOT.name+'/release-manifest.json')
    digest=hashlib.sha256(output.read_bytes()).hexdigest();output.with_suffix('.zip.sha256').write_text(digest+'  '+output.name+'\n')
    print('Packaged:',output.name,round(output.stat().st_size/1e6,1),'MB;',len(files),'files; SHA256',digest)
if __name__=='__main__':main()
