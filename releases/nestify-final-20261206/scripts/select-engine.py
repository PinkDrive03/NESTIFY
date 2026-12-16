"""Only a passing acceptance can promote FINAL; B2 is always available."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sa_sparrow.persistence import atomic_text
name=sys.argv[1]
if name not in ['B2','FINAL']:raise SystemExit('Choose B2 or FINAL')
config=json.loads((ROOT/'release.json').read_text())
if name=='FINAL':
    gate=json.loads((ROOT/'release-evidence/gate.json').read_text())
    if not gate['passed']:raise SystemExit('FINAL did not pass the release gate')
    lock=json.loads((ROOT/'release-evidence/candidate-lock.json').read_text())
    if not all(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h for n,h in lock['files'].items()):raise SystemExit('Candidate changed after acceptance')
config['default_engine']=name
atomic_text(ROOT/'release.json',json.dumps(config,indent=2))
print('Default engine:',name)
