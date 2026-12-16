"""Benchmark engines on identical instances/budgets; every reported score passes the unchanged validator.

Engine spec: label=path[,arg...]. The engine is called as `path input budget seed [args...]`.
"""
import argparse, json, statistics, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from sa_sparrow.model import Instance          # noqa: E402
from sa_sparrow.validator import validate      # noqa: E402

B2 = ROOT / 'releases/nestify-final-20261206/engines/frozen-b2.exe'
V2 = ROOT / 'target/release/nest-portfolio.exe'


def engines(specs):
    out = {}
    for spec in specs:
        label, _, rest = spec.partition('=')
        parts = rest.split(',')
        path = {'b2': B2, 'v2': V2}.get(parts[0], Path(parts[0]))
        out[label] = (str(path), parts[1:])
    return out


def run(label, engine, file, budget, seed):
    path, extra = engine
    # `replicas=N` runs N independent copies with different seeds (ablation: parallel B2).
    replicas = 1
    for arg in list(extra):
        if arg.startswith('replicas='):
            replicas = int(arg.split('=')[1])
            extra = [a for a in extra if a != arg]
    started = time.perf_counter()
    launch = [sys.executable, path] if path.endswith('.py') else [path]
    procs = [subprocess.Popen([*launch, str(file), str(budget), str(seed + i), *extra], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding='utf8') for i in range(replicas)]
    stdout, code = '', 0
    for proc in procs:
        try:
            out, _ = proc.communicate(timeout=budget + 10)
            code = code or proc.returncode
        except subprocess.TimeoutExpired:
            proc.kill()
            out, _ = proc.communicate()
            code = 'timeout'
        stdout += out
    wall = time.perf_counter() - started
    inst = Instance.parse(json.loads(file.read_text(encoding='utf8')))
    candidates = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get('type') == 'candidate':
            candidates.append(event)
    best, invalid = None, 0
    candidates.sort(key=lambda e: len(e['solution']['placements']), reverse=True)
    for event in candidates:
        metrics = validate(inst, event['solution'])
        if metrics['valid']:
            best = (metrics, event)
            break
        invalid += 1
    sets = best[0]['complete_sets'] if best else 0
    util = sets * inst.area_set / (inst.raw['L'] * inst.raw['W'])
    return dict(engine=label, instance=file.name, budget=budget, seed=seed, sets=sets, upper=inst.upper_bound,
                utilization=util, waste_mm2=inst.raw['L'] * inst.raw['W'] - sets * inst.area_set,
                valid=best is not None, invalid_candidates=invalid, exit=code, wall=wall,
                time_to_best=(best[1].get('elapsed') if best else None),
                operator=(best[1].get('operator') if best else None))


def summarize(rows, baseline=None):
    groups = {}
    for r in rows:
        groups.setdefault((r['budget'], r['engine']), {})[r['instance']] = r
    for (budget, label), rs in sorted(groups.items()):
        v = list(rs.values())
        line = (f"{budget:>5}s {label:<14} n={len(v):<4} sets={statistics.mean(x['sets'] for x in v):7.3f} "
                f"util={100 * statistics.mean(x['utilization'] for x in v):6.2f}% "
                f"waste={statistics.mean(x['waste_mm2'] for x in v) / 1e6:6.3f}m2 "
                f"wall={statistics.mean(x['wall'] for x in v):6.1f}s "
                f"ttb={statistics.mean(x['time_to_best'] or budget for x in v):6.1f}s "
                f"valid={sum(x['valid'] for x in v)}/{len(v)} bad={sum(x['invalid_candidates'] for x in v)}")
        base = groups.get((budget, baseline)) if baseline else None
        if base and label != baseline:
            common = [i for i in rs if i in base]
            d = [rs[i]['sets'] - base[i]['sets'] for i in common]
            line += (f"  vs {baseline}: {sum(x > 0 for x in d)}W/{sum(x == 0 for x in d)}T/{sum(x < 0 for x in d)}L "
                     f"d={statistics.mean(d):+.3f}")
        print(line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', action='append', default=[])
    ap.add_argument('--split', default='development')
    ap.add_argument('--files', nargs='*')
    ap.add_argument('--skip', type=int, default=0)
    ap.add_argument('--count', type=int, default=12)
    ap.add_argument('--budgets', type=float, nargs='+', default=[15])
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--out', required=True)
    ap.add_argument('--baseline', default='b2')
    args = ap.parse_args()
    if args.files:
        files = [Path(f) for f in args.files]
    else:
        folder = ROOT / 'vendor/ITHackathon/train'
        if args.split == 'all':
            names = sorted(p.name for p in folder.glob('set_*.json'))
        else:
            names = json.loads((ROOT / 'research/splits.json').read_text())[args.split]
        files = [folder / n for n in names[args.skip:args.skip + args.count]]
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r['engine'], r['instance'], r['budget'], r['seed']))
    table = engines(args.engine)
    tasks = [(label, table[label], f, b, args.seed) for b in args.budgets for f in files for label in table
             if (label, f.name, b, args.seed) not in done]
    with out.open('a') as sink, ThreadPoolExecutor(args.jobs) as pool:
        for row in pool.map(lambda t: run(*t), tasks):
            sink.write(json.dumps(row) + '\n')
            sink.flush()
    summarize([json.loads(x) for x in out.read_text().splitlines()], args.baseline)


if __name__ == '__main__':
    main()
