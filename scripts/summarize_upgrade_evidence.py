"""Compact, reproducible index of measured evidence; never selects a solver."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'research/upgrades/benchmarks'


def main():
    evidence = json.loads((ROOT/'research/upgrades/evidence-summary.json').read_text(encoding='utf8'))
    studies = []
    inputs = set()
    for entry in evidence['studies']:
        folder = BASE/entry['study']
        frame = pd.read_csv(folder/'measured.csv')
        manifest = json.loads((folder/'manifest.json').read_text(encoding='utf8'))
        for name in manifest['inputs']:
            if 'ITHackathon' in name:
                inputs.add(name.replace('\\', '/'))
        studies.append(dict(study=entry['study'], runs=len(frame),
            invalid=int((~frame.valid).sum()), late=int(frame.over_budget.sum()),
            worker_errors=int(frame.failed_worker.sum()), clock=entry['clock_origin'],
            all_counts_match=entry['all_counts_match']))
    certificates = []
    for name in ['certificates-v1', 'integrated-certificates-v1']:
        rows = json.loads((BASE/name/'rows.json').read_text(encoding='utf8'))
        for method in sorted({x['method'] for x in rows}):
            selected = [x for x in rows if x['method'] == method]
            certificates.append(dict(study=name, method=method, runs=len(selected),
                invalid=sum(not x['valid'] for x in selected),
                late=sum(not x['deadline_compliant'] for x in selected),
                exit_errors=sum(x['returncode'] != 0 for x in selected),
                mean_runtime=sum(x['runtime'] for x in selected)/len(selected),
                max_runtime=max(x['runtime'] for x in selected),
                case_sets={case: sorted({x['complete_sets'] for x in selected if x['case'] == case})
                           for case in sorted({x['case'] for x in selected})}))
    strict = pd.read_csv(BASE/'strict-primary-v1/summary.csv')
    pairs = pd.read_csv(BASE/'strict-primary-v1/paired.csv')
    payload = dict(studies=studies, certificate_studies=certificates,
        original_strip_runs=30, unique_official_inputs=len(inputs), official_inputs=sorted(inputs),
        total_runs=sum(x['runs'] for x in studies)+sum(x['runs'] for x in certificates)+30,
        strict_summary=json.loads(strict.to_json(orient='records')),
        strict_pairs=json.loads(pairs.to_json(orient='records')),
        default_selection=json.loads((ROOT/'research/upgrades/default-selection-lock.json').read_text(encoding='utf8')),
        official_submission_checker=False)
    (ROOT/'research/upgrades/final-evidence.json').write_text(json.dumps(payload, indent=2), encoding='utf8')
    lines = ['# Upgrade evidence index', '',
        f"{payload['total_runs']} measured upgrade trials; {len(inputs)} distinct official IU inputs. The 1,000-input audit is metadata analysis, not 1,000-instance solver benchmarking.", '',
        '| Study | Runs | Invalid JSON geometry | Over wall budget | Worker errors |',
        '|---|---:|---:|---:|---:|']
    for row in studies:
        lines.append(f"| {row['study']} | {row['runs']} | {row['invalid']} | {row['late']} | {row['worker_errors']} |")
    lines += ['', 'All exported IU/stress outputs were revalidated from their decimal JSON. Empty placements are valid with n=0; validity alone does not establish positive feasibility or operational success. Per-study REPORT.md / CSV files retain all budgets, paired wins/ties/losses, waste, utilization, memory, first/best time, seed variance and available native sample-evaluation counters.', '',
        '## Strict primary repeat', '', 'One official development input, two seeds, all five budgets, externally anchored process clock. These data do not establish broad superiority.', '',
        '| Method | Budget | Runs | Mean sets | Mean wall seconds | Over budget | Errors |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for _, row in strict.iterrows():
        lines.append(f'| {row.method} | {row.budget:g} | {row.runs:g} | {row.mean_sets:.2f} | {row.mean_runtime:.3f} | {row.over_budget:g} | {row.worker_errors:g} |')
    lines += ['', '## Conditional boundary certificates', '',
        '| Study / method | Runs | Invalid | Late | Mean seconds | Max seconds |',
        '|---|---:|---:|---:|---:|---:|']
    for row in certificates:
        lines.append(f"| {row['study']} / {row['method']} | {row['runs']} | {row['invalid']} | {row['late']} | {row['mean_runtime']:.3f} | {row['max_runtime']:.3f} |")
    lines += ['', 'Standalone certificate comparisons used P-core 0; actual default-CLI integration comparisons used E-core 8. Compare methods within a study, not runtimes across those two hardware allocations. Each contains four independent exact-fit cases, five budgets and two seeds. C0 applies only when a proved upper bound is attained; the audited official multi-type inputs are outside its single-type scope.', '',
        '## Interpretation', '',
        'Defaults are locked in default-selection-lock.json. C0 is conditionally accepted; no experimental search portfolio replaces B2. IO selection was locked before its held-out run, with neither IO0 nor IO1 eligible. Held-out results are reporting/confirmation only. All module variants remain available for reproducibility with explicit flags.', '',
        'The older first-Python-statement development/validation matrices remain diagnostic and are not relabeled as including top-level interpreter launch. The strict primary, ablation, IO and later stress/held-out clocks start in the external controller. B0 uses a separate strip objective; its 17 available final JSON files and 13 missing final exports are documented in original-strip/REPORT.md.', '',
        'No official submission-checker executable was available. Internal original-f64 validation and local runs of the public web worker do not confer official checker certification. Native sample-evaluator throughput is a measured proxy, not a count of every CDE query; missing counters remain unavailable.']
    (BASE/'SUMMARY.md').write_text('\n'.join(lines)+'\n', encoding='utf8')
    print(json.dumps(dict(total_runs=payload['total_runs'], unique_official_inputs=len(inputs), studies=studies)))


if __name__ == '__main__':
    main()
