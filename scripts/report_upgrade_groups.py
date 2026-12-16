"""Describe sampled IU input strata without inferring unsampled performance."""
import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('folders', nargs='+')
    a = p.parse_args()
    features = pd.read_csv(ROOT/'research/upgrades/dataset-features.csv')
    features['type_group'] = features.types.map(lambda x: '1-10' if x <= 10 else '11-30')
    features['piece_group'] = features.pieces.map(lambda x: '1-20' if x <= 20 else '21-40')
    features['repetition_group'] = features.repetition_ratio.map(lambda x: 'below 2' if x < 2 else 'at least 2')
    features['area_group'] = features.set_area_fraction.map(lambda x: 'below 4%' if x < .04 else 'at least 4%')
    dimensions = ['type_group', 'piece_group', 'complexity_group', 'concavity_group', 'repetition_group', 'area_group']
    for name in a.folders:
        folder = Path(name)
        frame = pd.read_csv(folder/'measured.csv').merge(features, on='dataset', how='inner', validate='many_to_one')
        summaries = []
        comparisons = []
        if not frame.empty:
            for dimension in dimensions:
                summary = frame.groupby(['method', 'budget', dimension]).agg(
                    inputs=('dataset', 'nunique'), runs=('complete_sets', 'size'),
                    mean_effective_sets=('effective_sets', 'mean'),
                    validity_rate=('valid', 'mean'), over_budget=('over_budget', 'sum'),
                    mean_runtime=('runtime', 'mean')).reset_index().rename(columns={dimension: 'group'})
                summary['dimension'] = dimension
                summaries.append(summary)
                control = frame[frame.method == 'B2'][['dataset', 'budget', 'seed', 'effective_sets']]
                if control.empty:
                    continue
                pairs = frame.merge(control, on=['dataset', 'budget', 'seed'], suffixes=('', '_B2'), validate='many_to_one')
                pairs['delta'] = pairs.effective_sets-pairs.effective_sets_B2
                comparison = pairs.groupby(['method', 'budget', dimension]).agg(
                    inputs=('dataset', 'nunique'), pairs=('delta', 'size'),
                    mean_set_delta=('delta', 'mean'), worst_set_delta=('delta', 'min')).reset_index().rename(columns={dimension: 'group'})
                comparison['dimension'] = dimension
                comparisons.append(comparison)
        if summaries:
            pd.concat(summaries, ignore_index=True).to_csv(folder/'groups.csv', index=False)
        if comparisons:
            pd.concat(comparisons, ignore_index=True).to_csv(folder/'groups-vs-B2.csv', index=False)
        (folder/'group-coverage.json').write_text(json.dumps(dict(
            official_inputs=int(frame.dataset.nunique()),
            covered={d: sorted(frame[d].unique().tolist()) for d in dimensions},
            note='Overlapping descriptive strata, not independent tests. Missing strata are unmeasured; held-out results are reporting only.'
        ), indent=2), encoding='utf8')
        print(folder.name, 'official inputs', frame.dataset.nunique())


if __name__ == '__main__':
    main()
