"""Accepted conditional augmentation; the existing native runner stays intact.

Research portfolios are deliberately not selected from held-out results. C0
only bypasses search when a validated construction attains a proved bound.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import time

from . import runner
from .model import Instance
from .persistence import atomic_text
from .validator import validate


def atomic_json(path, value, fixed=False):
    text = runner.json_fixed(value) if fixed else json.dumps(value, ensure_ascii=False, allow_nan=False)
    atomic_text(path, text)


def run(input_path, time_limit=120., seed=42, method='M4', callback=None, stop=None, checkpoint=None):
    start = time.perf_counter()
    if method not in runner.METHODS:
        raise ValueError('Unknown method')
    if not .2 <= time_limit <= 120:
        raise ValueError('Time limit must be between 0.2 and 120 seconds')
    if method != 'M4' or os.environ.get('SA_SPARROW_CERTIFICATES', '1') == '0':
        return runner.run(input_path, time_limit, seed, method, callback, stop, checkpoint)

    events = []

    def emit(event):
        event = {**event, 'wall_elapsed': time.perf_counter()-start}
        events.append({k: v for k, v in event.items() if k != 'solution'})
        if callback:
            callback(event)

    raw = json.loads(Path(input_path).read_text(encoding='utf-8-sig'))
    certificate = None
    # No per-instance lookup, angle restriction, or motif layout is used here.
    if isinstance(raw, dict) and isinstance(raw.get('pieces'), list) and len(raw['pieces']) == 1:
        instance = Instance.parse(raw)
        emit(dict(type='progress', phase='initialization', summary=instance.summary()))
        from .certificates import certify
        certificate_start = time.perf_counter()
        try:
            certificate = certify(instance)
        except Exception as exc:
            # A failed optional certificate never discards the native route.
            emit(dict(type='progress', phase='initialization', certificate_disabled=str(exc)))
        if certificate is not None and not (stop and stop.is_set()):
            solution, metrics, proof = certificate
            reserve = min(.4, max(.05, time_limit*.08))
            if time.perf_counter()-start < time_limit-reserve:
                metrics = {**metrics, 'method': method, 'seed': seed, 'time_limit': time_limit,
                           'certificate': proof, 'runtime': time.perf_counter()-start,
                           'certificate_seconds': time.perf_counter()-certificate_start,
                           'validation_seconds': None,
                           'first_feasible_seconds': time.perf_counter()-start if metrics['complete_sets'] else None,
                           'best_solution_seconds': time.perf_counter()-start,
                           'stopped': False, 'deadline_reached': False,
                           'engine_error': None, 'official_checker': False}
                if checkpoint:
                    atomic_json(checkpoint, solution, True)
                    atomic_json(str(checkpoint)+'.report.json', dict(metrics=metrics, events=events))
                if metrics['complete_sets']:
                    emit(dict(type='best', phase='validation', solution=solution, metrics=metrics))
                metrics['runtime'] = time.perf_counter()-start
                emit(dict(type='done', phase='complete', solution=solution, metrics=metrics))
                return solution, metrics, events

    remaining = time_limit-(time.perf_counter()-start)
    if remaining < .2 or (stop and stop.is_set()):
        instance = Instance.parse(raw)
        solution = {'placements': []}
        metrics = {**validate(instance, solution), 'runtime': time.perf_counter()-start,
                   'method': method, 'seed': seed, 'time_limit': time_limit,
                   'validation_seconds': 0., 'engine_error': None, 'official_checker': False,
                   'stopped': bool(stop and stop.is_set()), 'deadline_reached': remaining < .2}
        if checkpoint:
            atomic_json(checkpoint, solution, True)
            atomic_json(str(checkpoint)+'.report.json', dict(metrics=metrics, events=events))
        emit(dict(type='done', phase='complete', solution=solution, metrics=metrics))
        return solution, metrics, events

    def forward(event):
        if event.get('type') == 'done':
            event = {**event, 'metrics': {**event['metrics'], 'time_limit': time_limit,
                                        'runtime': time.perf_counter()-start}}
        emit(event)

    solution, metrics, _ = runner.run(input_path, remaining, seed, method, forward, stop, checkpoint)
    metrics.update(runtime=time.perf_counter()-start, time_limit=time_limit)
    return solution, metrics, events
