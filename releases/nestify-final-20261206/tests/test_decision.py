import copy,json
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from backend.decision import ScenarioRequest,prepare_scenario,recorded_trace

def input_data():return {'L':6000,'W':1500,'pieces':[{'id':'p','quantity':1,'vertices':[[0,0],[10,0],[10,10],[0,10]]}]}

def test_modes_and_clearance_do_not_mutate_original():
    source=input_data();before=copy.deepcopy(source)
    result=prepare_scenario(source,ScenarioRequest(dataset='a.json',mode='industrial',length=2000,width=750))
    assert source==before and result['L']==2000 and result['W']==750
    assert result['pieces']==source['pieces'] and result['pieces'] is not source['pieces']
    with pytest.raises(ValueError):prepare_scenario(source,ScenarioRequest(dataset='a.json',clearance=2))
    with pytest.raises(ValueError):prepare_scenario(source,ScenarioRequest(dataset='a.json',length=2000))

def test_api_rejects_unsupported_and_core_engine_injection():
    client=TestClient(app);c=client.get('/api/industrial/capabilities').json();assert c['clearance_mm']==[1] and c['engine']=='B2'
    for body in [{'method':'FINAL'},{'length':20001},{'price_per_m2':-1},{'order_quantity':True},{'width':2.5}]:
        assert client.post('/api/industrial/scenarios',json={'dataset':'x.json',**body}).status_code==422

def test_convergence_uses_best_event_times_and_reports_missing_log():
    def event(t,n,kind='best'):return {'type':kind,'wall_elapsed':t,'metrics':{'valid':True,'complete_sets':n}}
    result=recorded_trace([event(2,1),event(4,2),event(10,2,'done')],{'complete_sets':2})
    assert result['time_to_first_feasible']==2 and result['time_to_best']==4 and result['includes_final_best']
    missing=recorded_trace([event(10,2,'done')],{'complete_sets':2})
    assert missing['points']==[] and missing['time_to_first_feasible'] is None and missing['time_to_best'] is None

def test_persisted_real_trace_endpoint():
    client=TestClient(app);rows=client.get('/api/runs').json()
    if not rows:pytest.skip('No recorded local runs')
    r=client.get('/api/decision/runs/'+rows[0]['id']);assert r.status_code==200
    assert r.json()['metrics']==rows[0]['metrics']

def test_scenario_history_preserves_utf8_names(tmp_path,monkeypatch):
    import backend.app as context
    monkeypatch.setattr(context,'ROOT',tmp_path)
    monkeypatch.setattr(context,'jobs',{})
    folder=tmp_path/'runs'/('d'*32);folder.mkdir(parents=True)
    payload={'dataset':'industrial-test.json','industrial':{'name':'Áo sơ mi – phương án thử','source_dataset':'input.json'}}
    (folder/'scenario.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf8')
    result=TestClient(app).get('/api/industrial/scenarios').json()
    assert result[0]['scenario']['name']==payload['industrial']['name']
    assert result[0]['status']=='interrupted' and result[0]['metrics'] is None

def test_local_alias_uses_only_the_production_backend():
    from backend.local_alias import app as alias
    response=TestClient(alias).get('/api/health?check=1',follow_redirects=False)
    assert response.status_code==307
    assert response.headers['location']=='http://127.0.0.1:8766/api/health?check=1'
