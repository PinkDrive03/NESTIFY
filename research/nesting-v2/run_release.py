"""Run one solve through the production release runner (NESTIFY_ENGINE = B2 or NP1) for bench.py."""
import json, os, sys
from pathlib import Path

RELEASE = Path(__file__).resolve().parents[2] / 'releases/nestify-final-20261206'

if __name__ == '__main__':
    path, budget, seed, engine = sys.argv[1:5]
    os.environ['NESTIFY_ENGINE'] = engine
    sys.path.insert(0, str(RELEASE))
    from sa_sparrow.runner import run
    best, metrics, events = run(path, float(budget), int(seed), 'M4')
    found = [e['wall_elapsed'] for e in events if e.get('type') == 'best']
    print(json.dumps({'type': 'candidate', 'solution': best, 'elapsed': found[-1] if found else None,
                      'operator': metrics['engine_error']}))
