from fastapi.testclient import TestClient
from backend.app import app
client=TestClient(app)

def test_catalogue_and_validation():
    assert client.get('/api/health').status_code==200
    ids=client.get('/api/datasets').json();assert len(ids)>=600
    d=client.get('/api/datasets/'+ids[0]['id']).json()
    assert d['summary']['upper_bound']>=1
    assert client.post('/api/validate',json={'input':d['data'],'solution':{'placements':[]}}).json()['valid']

def test_bad_requests():
    assert client.post('/api/jobs',json={'dataset':'../x.json','time_limit':121}).status_code==422
    assert client.post('/api/jobs',json={'dataset':'..x.json'}).status_code==404
    assert client.post('/api/datasets',json={'L':6000}).status_code==422
    assert client.get('/api/jobs/missing').status_code==404


def test_saved_history_and_exact_json_export(tmp_path,monkeypatch):
    import json
    import backend.app as backend
    from sa_sparrow.validator import validate
    from sa_sparrow.runner import json_fixed
    monkeypatch.setattr(backend,'ROOT',tmp_path)
    run_id='a'*32;folder=tmp_path/'runs'/run_id;folder.mkdir(parents=True)
    data={'L':10,'W':10,'pieces':[{'id':'p','quantity':1,'vertices':[[0,0],[10,0],[10,10],[0,10]]}]}
    solution={'placements':[{'set_id':1,'piece_id':'p','vertices':[[0.,0.],[10.,0.],[10.,10.],[0.,10.]]}]}
    metrics=validate(data,solution);assert metrics['valid'];metrics.update(runtime=.1,stopped=True)
    text=json_fixed(solution);(folder/'solution.json').write_text(text,encoding='utf8')
    (folder/'report.json').write_text(json.dumps({'metrics':metrics,'request':{'dataset':'fixture.json','method':'M4','seed':42,'time_limit':5}}),encoding='utf8')
    runs=client.get('/api/runs').json();assert len(runs)==1 and runs[0]['status']=='stopped'
    detail=client.get('/api/runs/'+run_id).json();assert detail['solution']==solution
    exported=client.get('/api/runs/'+run_id+'/solution');assert exported.content==text.encode('utf8')
    assert '.000000000000' in exported.text


def test_saved_history_rejects_paths_and_skips_incomplete_runs(tmp_path,monkeypatch):
    import backend.app as backend
    monkeypatch.setattr(backend,'ROOT',tmp_path)
    folder=tmp_path/'runs'/('b'*32);folder.mkdir(parents=True)
    (folder/'report.json').write_text('not JSON')
    assert client.get('/api/runs').json()==[]
    for run_id in ['x'*32,'not-a-run','b'*32]:
        assert client.get('/api/runs/'+run_id).status_code==404
        assert client.get('/api/runs/'+run_id+'/solution').status_code==404


def test_benchmark_history_survives_restart_without_live_duplicates(tmp_path,monkeypatch):
    import json
    import backend.app as backend
    monkeypatch.setattr(backend,'ROOT',tmp_path)
    row=dict(dataset='fixture.json',method='M4',seed=42,time_limit=5,complete_sets=2)
    folder=tmp_path/'runs'/('c'*32);folder.mkdir(parents=True)
    (folder/'benchmark.json').write_text(json.dumps([row]))
    monkeypatch.setattr(backend,'jobs',{})
    assert client.get('/api/benchmark-results').json()==[row]
    monkeypatch.setattr(backend,'jobs',{'c'*32:{'rows':[row]}})
    assert client.get('/api/benchmark-results').json()==[row]
