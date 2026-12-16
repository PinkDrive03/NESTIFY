"""Bounded atomic publication, including Windows sync/antivirus contention."""
from __future__ import annotations

import os
from pathlib import Path
import tempfile
import time


def atomic_text(path, text: str, retry_seconds: float = .15):
    """Keep the previous complete file if replacement cannot finish in time.

    Each writer owns its staging file. PermissionError can be transient on a
    synchronized Windows directory; other IO failures are reported immediately.
    The retry is bounded so publication cannot consume an optimization budget.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf8', newline='',
                                         prefix=path.name+'.', suffix='.tmp',
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        deadline = time.perf_counter()+max(0., retry_seconds)
        while True:
            try:
                os.replace(temporary, path)
                return
            except PermissionError:
                remaining = deadline-time.perf_counter()
                if remaining <= 0:
                    raise
                time.sleep(min(.01, remaining))
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
