import pytest
from sa_sparrow.model import Instance
from sa_sparrow.certificates import certify
from sa_sparrow.validator import validate

@pytest.mark.parametrize('data,expected',[
    ({'L':100,'W':100,'pieces':[dict(id='p',quantity=1,vertices=[[0,0],[100,0],[100,100],[0,100]])]},1),
    ({'L':101,'W':100,'pieces':[dict(id='p',quantity=1,vertices=[[0,0],[50,0],[50,100],[0,100]])]},2),
    ({'L':100,'W':100,'pieces':[dict(id='c',quantity=1,radius=50)]},1),
    ({'L':6000,'W':1500,'pieces':[dict(id='c',quantity=1,radius=750)]},3),
    ({'L':6000,'W':1500,'pieces':[dict(id='c',quantity=2,radius=750)]},1),
    ({'L':6000,'W':1500,'pieces':[dict(id='p',quantity=1,vertices=[[0,0],[3000,0],[3000,1500],[0,1500]])]},1),
    ({'L':6000,'W':1500,'pieces':[dict(id='p',quantity=2,vertices=[[0,0],[3000,0],[3000,1500],[0,1500]])]},0),
    ({'L':6000,'W':1500,'pieces':[dict(id='triangle',quantity=1,vertices=[[0,0],[6000,0],[0,1500]])]},1),
    ({'L':100,'W':101,'pieces':[dict(id='c',quantity=1,radius=50)]},1),
])
def test_constructed_solution_attains_proved_bound(data,expected):
    result=certify(Instance.parse(data));assert result is not None
    sol,m,proof=result;assert validate(data,sol)['valid'];assert m['complete_sets']==expected
    assert proof['certified_upper_bound']==expected

def test_inapplicable_instance_keeps_native_search_available():
    data={'L':100,'W':100,'pieces':[dict(id='c',quantity=1,radius=10)]}
    assert certify(Instance.parse(data)) is None
    data['pieces'].append(dict(id='d',quantity=1,radius=5))
    assert certify(Instance.parse(data)) is None
