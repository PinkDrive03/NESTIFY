import json,os,subprocess,sys,time
from pathlib import Path
import pytest
from sa_sparrow.runner import ROOT
from sa_sparrow.supervisor import supervised_run
from sa_sparrow.validator import validate

ENGINE=ROOT/'target/release'/('sa-sparrow.exe' if os.name=='nt' else 'sa-sparrow')
pytestmark=pytest.mark.skipif(not ENGINE.exists(),reason='Build the Rust release engine first')

def test_native_mixed_search_and_all_phases():
    path=ROOT/'examples/mixed.json'
    sol,metrics,events=supervised_run(path,6,42,'M4')
    assert validate(json.loads(path.read_text()),sol)['valid']
    assert metrics['complete_sets']>0
    assert metrics['runtime']<6
    assert not metrics['engine_error']
    assert any(p.get('center') for p in sol['placements'])
    assert {'initialization','validation','complete'} <= {e.get('phase') for e in events}

def test_impossible_piece_returns_empty():
    sol,metrics,_=supervised_run(ROOT/'examples/impossible.json',5,42,'M4')
    assert metrics['valid'] and not sol['placements']

def test_cli_precision_and_deadline(tmp_path):
    output=tmp_path/'solution.json';started=time.perf_counter()
    result=subprocess.run([sys.executable,str(ROOT/'solver.py'),str(ROOT/'examples/mixed.json'),str(output),'--method','M0','--time-limit','5'],capture_output=True,text=True,timeout=6)
    assert result.returncode==0,result.stderr
    assert time.perf_counter()-started<5.5
    sol=json.loads(output.read_text())
    assert sol['placements'] and validate(json.loads((ROOT/'examples/mixed.json').read_text()),sol)['valid']
    import re
    assert re.search(r'\d+\.\d{12}',output.read_text())
