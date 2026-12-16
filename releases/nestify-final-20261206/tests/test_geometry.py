import math
from copy import deepcopy
import pytest
from sa_sparrow.model import Instance
from sa_sparrow.validator import validate

def rect(q=1):
    return {'L':100,'W':100,'pieces':[{'id':'p','quantity':q,'vertices':[[0,0],[10,0],[10,20],[0,20]]}]}

def placed(x=0,y=0,theta=0,sid=1):
    c,s=math.cos(theta),math.sin(theta)
    return dict(set_id=sid,piece_id='p',vertices=[[x+c*a-s*b,y+s*a+c*b] for a,b in rect()['pieces'][0]['vertices']])

def test_empty_and_border():
    assert validate(rect(),{'placements':[]})['valid']
    assert validate(rect(),{'placements':[placed()]})['valid']
    assert not validate(rect(),{'placements':[placed(-0.00001)]})['valid']

@pytest.mark.parametrize('distance,ok',[(1,True),(0.9999995,True),(.99999,False),(0,False),(-5,False)])
def test_gap(distance,ok):
    assert validate(rect(2),{'placements':[placed(),placed(10+distance)]})['valid'] == ok

def test_reflection_scale_order_and_vertex_count():
    for mut in ['reflection','scale','order','count']:
        p=placed(30,30)
        if mut=='reflection':p['vertices']=[[60-x,y] for x,y in p['vertices']]
        if mut=='scale':p['vertices'][1][0]+=.01
        if mut=='order':p['vertices'][1],p['vertices'][2]=p['vertices'][2],p['vertices'][1]
        if mut=='count':p['vertices'].pop()
        assert not validate(rect(),{'placements':[p]})['valid']

def test_continuous_rotation():
    assert validate(rect(),{'placements':[placed(30,30,.372193)]})['valid']

def test_missing_and_extra_quantity():
    assert not validate(rect(2),{'placements':[placed()]})['valid']
    assert not validate(rect(),{'placements':[placed(),placed(40)]})['valid']

def test_circle_circle_and_polygon():
    d={'L':100,'W':100,'pieces':[{'id':'c','quantity':2,'radius':5}]}
    p=[dict(set_id=0,piece_id='c',center=[5,5]),dict(set_id=0,piece_id='c',center=[16,5])]
    assert validate(d,{'placements':p})['valid']
    p[1]['center'][0]-=.001
    assert not validate(d,{'placements':p})['valid']
    d=rect();d['pieces'].append(dict(id='c',quantity=1,radius=5))
    p=[placed(),dict(set_id=1,piece_id='c',center=[16,10])]
    assert validate(d,{'placements':p})['valid']
    p[1]['center']=[5,10]
    assert not validate(d,{'placements':p})['valid']

def test_concave_cavity():
    d={'L':100,'W':100,'pieces':[dict(id='l',quantity=1,vertices=[[0,0],[30,0],[30,5],[5,5],[5,30],[0,30]]),dict(id='c',quantity=1,radius=3)]}
    p=[dict(set_id=1,piece_id='l',vertices=d['pieces'][0]['vertices']),dict(set_id=1,piece_id='c',center=[12,12])]
    assert validate(d,{'placements':p})['valid']

@pytest.mark.parametrize('value',[float('nan'),float('inf'),True])
def test_nonfinite(value):
    p=placed();p['vertices'][0][0]=value
    assert not validate(rect(),{'placements':[p]})['valid']

def test_reject_self_intersection():
    d=rect();d['pieces'][0]['vertices']=[[0,0],[10,10],[0,10],[10,0]]
    with pytest.raises(ValueError):Instance.parse(d)
