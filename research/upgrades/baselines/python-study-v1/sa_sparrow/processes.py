"""Stop an owned solver subprocess and its descendants before reaping it."""
import psutil


def kill_tree(process):
    if process.poll() is not None:
        return
    try:
        children = psutil.Process(process.pid).children(recursive=True)
    except psutil.NoSuchProcess:
        children = []
    # Windows venv launchers can introduce an extra Python process. Killing
    # just the launcher's PID may leave the actual native adapter running.
    for child in reversed(children):
        try:
            child.kill()
        except psutil.NoSuchProcess:
            pass
    try:
        process.kill()
    except ProcessLookupError:
        pass
