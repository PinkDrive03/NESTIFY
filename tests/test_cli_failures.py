import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_research_cli_never_overwrites_its_input(tmp_path):
    path = tmp_path/'input.json'
    original = (ROOT/'examples/mixed.json').read_bytes()
    path.write_bytes(original)
    result = subprocess.run([sys.executable, str(ROOT/'dam_solver.py'), str(path), str(path)],
                            capture_output=True, timeout=5)
    assert result.returncode != 0
    assert path.read_bytes() == original


def test_worker_failure_preserves_empty_schema_and_returns_failure(tmp_path):
    output = tmp_path/'solution.json'
    result = subprocess.run([sys.executable, str(ROOT/'dam_solver.py'),
                             str(ROOT/'examples/mixed.json'), str(output),
                             '--variant', 'unknown-operator', '--time-limit', '5'],
                            capture_output=True, timeout=6)
    assert result.returncode != 0
    assert json.loads(output.read_text(encoding='utf8')) == {'placements': []}
    report = json.loads(Path(str(output)+'.report.json').read_text(encoding='utf8'))
    assert report['metrics']['engine_error']
