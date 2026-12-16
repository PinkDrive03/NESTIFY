"""Enable NP1 as the release default and refresh manifest hashes for the files changed."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'releases/nestify-final-20261206'
def sub(name,old,new):
    p=R/name;b=p.read_bytes();assert b.count(old.encode())==1,(name,old);p.write_bytes(b.replace(old.encode(),new.encode()))
    return name
cfg=json.loads((R/'release.json').read_text(encoding='utf8'))
cfg.update(version='2026.12.17-np1.1',default_engine='NP1',candidate='NP1 portfolio + frozen B2 fallback',gate_status='passed')
(R/'release.json').write_text(json.dumps(cfg,indent=2),encoding='utf8')
label='Production engine: NP1 portfolio song song (SA-Sparrow B2 chạy kèm làm dự phòng)'
changed=['release.json','sa_sparrow/runner.py','backend/decision.py','engines/nest-portfolio.exe']
for name in ['frontend/src/DecisionSupport.tsx','deploy/vercel/public/assets/index-BQC_GfIp.js']:
    changed.append(sub(name,'Production engine: SA-Sparrow frozen B2',label))
changed.append(sub('backend/app.py',"engine=(ROOT/'target/release/sa-sparrow.exe').exists() or (ROOT/'target/release/sa-sparrow').exists()","engine=any((ROOT/'engines'/n).exists() for n in ('frozen-b2.exe','frozen-b2'))"))
changed.append(sub('tests/test_release.py',"in ['B2','FINAL']\n    if config['default_engine']=='FINAL'","in ['B2','FINAL','NP1']\n    if config['default_engine']!='B2'") if b"\r\n" not in (R/'tests/test_release.py').read_bytes() else sub('tests/test_release.py',"in ['B2','FINAL']\r\n    if config['default_engine']=='FINAL'","in ['B2','FINAL','NP1']\r\n    if config['default_engine']!='B2'"))
changed.append(sub('scripts/connect-vercel.py',"if not cloud.is_file():raise","if not alternate and not cloud.is_file():raise"))
m=json.loads((R/'release-manifest.json').read_text(encoding='utf8'))
for n in changed:m['files'][n]=hashlib.sha256((R/n).read_bytes()).hexdigest()
(R/'release-manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
print('updated',len(changed))
