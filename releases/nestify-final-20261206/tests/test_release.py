import json,os,subprocess,sys
from pathlib import Path
from sa_sparrow.validator import validate
ROOT=Path(__file__).resolve().parents[1]

def test_both_engines_export_original_schema(tmp_path):
    data=json.loads((ROOT/'examples/mixed.json').read_text())
    for engine in ['B2','FINAL']:
        out=tmp_path/(engine+'.json')
        result=subprocess.run([sys.executable,str(ROOT/'solver.py'),str(ROOT/'examples/mixed.json'),str(out),'--time-limit','5'],env={**os.environ,'NESTIFY_ENGINE':engine},capture_output=True,timeout=7)
        assert result.returncode==0,result.stderr
        exported=json.loads(out.read_text());assert set(exported)=={'placements'}
        assert validate(data,exported)['valid']

def test_release_config_defaults_to_a_gated_engine():
    config=json.loads((ROOT/'release.json').read_text())
    assert config['default_engine'] in ['B2','FINAL','NP1']
    if config['default_engine']!='B2':assert config['gate_status']=='passed'


def test_invalid_checkpoint_recovers_last_valid_event_on_worker_failure(tmp_path,monkeypatch):
    from sa_sparrow import supervisor
    original=supervisor.subprocess.Popen
    data={'L':10,'W':10,'pieces':[{'id':'p','quantity':1,'vertices':[[0,0],[10,0],[10,10],[0,10]]}]}
    inp=tmp_path/'input.json';inp.write_text(json.dumps(data))
    good={'placements':[{'set_id':1,'piece_id':'p','vertices':data['pieces'][0]['vertices']}]}
    metrics=validate(data,good)
    def failed_worker(cmd,**kwargs):
        script="import json,sys;from pathlib import Path;Path(sys.argv[1]).write_text('invalid JSON');print(sys.argv[2],flush=True);sys.stderr.write('injected worker failure');sys.exit(1)"
        return original([sys.executable,'-c',script,cmd[-1],json.dumps({'type':'best','solution':good,'metrics':metrics})],**kwargs)
    monkeypatch.setattr(supervisor.subprocess,'Popen',failed_worker)
    sol,metric,_=supervisor.supervised_run(inp,5,checkpoint=tmp_path/'checkpoint.json')
    assert sol==good and metric['valid'] and metric['complete_sets']==1
    assert metric['engine_error'] and metric['checkpoint_recovery']


def test_oversized_upload_is_rejected_before_parse():
    from fastapi.testclient import TestClient
    from backend.app import app
    response=TestClient(app).post('/api/datasets',content=b'{}',headers={'content-length':'8000001','content-type':'application/json'})
    assert response.status_code==413
