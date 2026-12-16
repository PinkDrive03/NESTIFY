import json,math,random,hashlib
from pathlib import Path
from copy import deepcopy
import pytest
from sa_sparrow.model import Instance
from sa_sparrow.validator import validate
from sa_sparrow.prepared_validator import PreparedValidator
from sa_sparrow.runner import json_fixed

ROOT=Path(__file__).resolve().parents[1]
def mixed():
    return Instance.parse({'L':200,'W':100,'pieces':[dict(id='p',quantity=1,vertices=[[0,0],[20,0],[20,5],[5,5],[5,20],[0,20]]),dict(id='c',quantity=1,radius=4)]})
def test_prepared_validator_differential():
    inst=mixed();cache=PreparedValidator(inst);rng=random.Random(20261206)
    for k in range(180):
        angle=rng.random()*2*math.pi;c,s=math.cos(angle),math.sin(angle);x,y=rng.uniform(-10,190),rng.uniform(-10,90)
        vertices=[[x+c*a-s*b,y+s*a+c*b] for a,b in inst.raw['pieces'][0]['vertices']]
        sol={'placements':[dict(set_id=1,piece_id='p',vertices=vertices),dict(set_id=1,piece_id='c',center=[rng.uniform(-4,204),rng.uniform(-4,104)])]}
        if k%7==0:sol['placements'][0]['vertices'][1][0]+=.01
        if k%11==0:sol['placements'][0]['vertices'].reverse()
        if k%13==0:sol['placements'].pop()
        sol=json.loads(json_fixed(sol));a,b=validate(inst,sol),cache.validate(sol)
        assert a['valid']==b['valid'];assert a['complete_sets']==b['complete_sets'];assert a['checked_pairs']==b['checked_pairs']
        assert [x['code'] for x in a['errors']]==[x['code'] for x in b['errors']]
@pytest.mark.parametrize('distance',[1.,.9999995,.99999,0.,-2.])
def test_prepared_analytic_circle_and_empty(distance):
    inst=Instance.parse(dict(L=100,W=100,pieces=[dict(id='c',quantity=2,radius=5)]));cache=PreparedValidator(inst)
    for sol in [{'placements':[]},{'placements':[dict(set_id=0,piece_id='c',center=[5,5]),dict(set_id=0,piece_id='c',center=[15+distance,5])]}]:
        assert validate(inst,sol)==cache.validate(sol)
def test_frozen_b2_unchanged():
    base=ROOT/'research/upgrades/baselines/B2';manifest=json.loads((base/'frozen-manifest.json').read_text(encoding='utf8'))
    files=manifest.get('files',manifest)
    if isinstance(files,list):files={x['path']:x['sha256'] for x in files}
    for name,expected in files.items():
        if isinstance(expected,dict):expected=expected['sha256']
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==expected,name
