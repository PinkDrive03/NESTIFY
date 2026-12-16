import json

from sa_sparrow import production
from sa_sparrow.validator import validate


def exact_input(tmp_path):
    data = dict(L=6000, W=1500, pieces=[dict(id='circle', quantity=1, radius=750)])
    path = tmp_path/'input.json'
    path.write_text(json.dumps(data), encoding='utf8')
    return path, data


def test_certified_optimum_is_published_without_restricting_native_search(tmp_path, monkeypatch):
    path, data = exact_input(tmp_path)

    def unexpected(*args, **kwargs):
        raise AssertionError('A proved optimum needs no native search')

    monkeypatch.setattr(production.runner, 'run', unexpected)
    checkpoint = tmp_path/'solution.json'
    solution, metrics, events = production.run(path, 5, checkpoint=checkpoint)
    assert validate(data, json.loads(checkpoint.read_text(encoding='utf8')))['valid']
    assert metrics['complete_sets'] == metrics['certificate']['certified_upper_bound'] == 3
    assert solution == json.loads(checkpoint.read_text(encoding='utf8'))
    assert [x['type'] for x in events] == ['progress', 'best', 'done']
    assert not metrics['official_checker']


def test_certificate_switch_retains_the_original_runner_call(tmp_path, monkeypatch):
    path, _ = exact_input(tmp_path)
    sentinel = object()
    calls = []

    def native(*args):
        calls.append(args)
        return sentinel

    monkeypatch.setenv('SA_SPARROW_CERTIFICATES', '0')
    monkeypatch.setattr(production.runner, 'run', native)
    assert production.run(path, 15, 123, 'M4') is sentinel
    assert calls[0][:4] == (path, 15, 123, 'M4')


def test_optional_certificate_failure_reverts_to_native_route(tmp_path, monkeypatch):
    path, data = exact_input(tmp_path)
    from sa_sparrow import certificates

    def failed(_):
        raise RuntimeError('injected optional module failure')

    calls = []

    def native(input_path, budget, seed, method, callback, stop, checkpoint):
        calls.append(budget)
        solution = {'placements': []}
        return solution, validate(data, solution), []

    monkeypatch.setattr(certificates, 'certify', failed)
    monkeypatch.setattr(production.runner, 'run', native)
    _, metrics, events = production.run(path, 5)
    assert 0 < calls[0] <= 5
    assert metrics['valid']
    assert any('certificate_disabled' in x for x in events)
