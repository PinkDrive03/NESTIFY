"""Check the accepted certificate gate through the actual default CLI.

This is an integration confirmation, not a new module-selection experiment.
SA_SPARROW_CERTIFICATES=0 retains the legacy search route for paired controls.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sa_sparrow.model import Instance
from sa_sparrow.validator import validate


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True)
    p.add_argument('--affinity', type=int, default=0)
    a = p.parse_args()
    psutil.Process().cpu_affinity([a.affinity])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = dict(clock='external process launch through output revalidation', affinity=[a.affinity],
                    selection='confirmation of the preregistered C0 certificate only',
                    source_hashes={str(x.relative_to(ROOT)): hashlib.sha256(x.read_bytes()).hexdigest()
                                   for x in [ROOT/'solver.py', *sorted((ROOT/'sa_sparrow').glob('*.py'))]})
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    rows = []
    for budget in [5, 15, 30, 60, 120]:
        for case in ['exact-border', 'circle-border', 'exact-clearance', 'circle-fabric-line']:
            inp = ROOT/'research/upgrades/stress'/f'{case}.json'
            instance = Instance.parse(json.loads(inp.read_text(encoding='utf8')))
            for seed in [42, 123]:
                for enabled in [False, True]:
                    method = 'M4+C0' if enabled else 'M4-legacy-route'
                    output = out/f'{case}_{method}_{budget}_{seed}.json'
                    env = {**os.environ, 'SA_SPARROW_CERTIFICATES': str(int(enabled)),
                           'PYTHONUTF8': '1', 'OMP_NUM_THREADS': '1',
                           'OPENBLAS_NUM_THREADS': '1', 'RAYON_NUM_THREADS': '1'}
                    started = time.perf_counter()
                    env['SA_SPARROW_ORIGIN'] = str(started)
                    cmd = [sys.executable, str(ROOT/'solver.py'), str(inp), str(output),
                           '--seed', str(seed), '--time-limit', str(budget)]
                    peak = 0
                    forced = False
                    with output.with_suffix('.stdout.log').open('wb') as log, output.with_suffix('.stderr.log').open('wb') as err:
                        process = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=err, env=env)
                        owner = psutil.Process(process.pid)
                        seen = {}
                        while process.poll() is None:
                            try:
                                family = [owner, *owner.children(recursive=True)]
                                peak = max(peak, sum(x.memory_info().rss for x in family))
                                seen.update({x.pid: x.create_time() for x in family})
                            except psutil.NoSuchProcess:
                                pass
                            if time.perf_counter()-started >= budget-.25:
                                forced = True
                                break
                            time.sleep(.025)
                        for pid, created in reversed(list(seen.items())):
                            try:
                                child = psutil.Process(pid)
                                if child.create_time() == created:
                                    child.kill()
                            except psutil.NoSuchProcess:
                                pass
                        process.wait(timeout=.5)
                    if not output.exists():
                        raise RuntimeError(f'CLI produced no JSON: {output.name}')
                    result = validate(instance, json.loads(output.read_text(encoding='utf8')))
                    report = json.loads(Path(str(output)+'.report.json').read_text(encoding='utf8'))
                    runtime = time.perf_counter()-started
                    row = dict(case=case, method=method, seed=seed, budget=budget, **result,
                               runtime=runtime, deadline_compliant=runtime <= budget,
                               returncode=process.returncode, forced=forced, peak_memory_bytes=peak,
                               certificate=report['metrics'].get('certificate'))
                    rows.append(row)
                    (out/'rows.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
                    print(case, method, budget, seed, result['complete_sets'], round(runtime, 3), flush=True)
    (out/'complete.json').write_text(json.dumps(dict(runs=len(rows),
        all_valid=all(x['valid'] for x in rows), all_within_deadline=all(x['deadline_compliant'] for x in rows),
        all_exit_zero=all(x['returncode'] == 0 for x in rows)), indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
