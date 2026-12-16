import os
import time

import pytest

from sa_sparrow.persistence import atomic_text


def test_transient_windows_contention_retains_previous_file_until_commit(tmp_path, monkeypatch):
    target = tmp_path/'solution.json'
    target.write_text('previous', encoding='utf8')
    replace = os.replace
    attempts = []

    def transient(source, destination):
        attempts.append(source)
        if len(attempts) < 3:
            assert target.read_text(encoding='utf8') == 'previous'
            raise PermissionError('simulated sync lock')
        replace(source, destination)

    monkeypatch.setattr(os, 'replace', transient)
    atomic_text(target, 'new complete JSON')
    assert target.read_text(encoding='utf8') == 'new complete JSON'
    assert len(attempts) == 3
    assert not list(tmp_path.glob('*.tmp'))


def test_persistent_contention_is_bounded_and_preserves_last_file(tmp_path, monkeypatch):
    target = tmp_path/'solution.json'
    target.write_text('previous', encoding='utf8')

    def locked(*_):
        raise PermissionError('persistent simulated lock')

    monkeypatch.setattr(os, 'replace', locked)
    start = time.perf_counter()
    with pytest.raises(PermissionError):
        atomic_text(target, 'replacement', retry_seconds=.025)
    assert time.perf_counter()-start < .5
    assert target.read_text(encoding='utf8') == 'previous'
    assert not list(tmp_path.glob('*.tmp'))


def test_io_error_is_not_hidden(tmp_path, monkeypatch):
    def failed(*_):
        raise OSError('simulated disk failure')

    monkeypatch.setattr(os, 'replace', failed)
    with pytest.raises(OSError, match='disk failure'):
        atomic_text(tmp_path/'solution.json', 'replacement')
    assert not list(tmp_path.glob('*.tmp'))
