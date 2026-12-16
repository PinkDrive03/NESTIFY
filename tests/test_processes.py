import queue
import subprocess
import sys
import threading

import psutil

from sa_sparrow.processes import kill_tree


def test_solver_cleanup_stops_descendants_including_venv_launchers():
    code = "import subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); print(p.pid,flush=True); time.sleep(30)"
    process = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE, text=True)
    lines = queue.Queue()
    thread = threading.Thread(target=lambda: lines.put(process.stdout.readline()), daemon=True)
    thread.start()
    try:
        assert int(lines.get(timeout=5)) > 0
        descendants = psutil.Process(process.pid).children(recursive=True)
        assert descendants
        kill_tree(process)
        process.wait(timeout=3)
        _, alive = psutil.wait_procs(descendants, timeout=3)
        assert not alive
    finally:
        kill_tree(process)
        process.wait(timeout=3)
        process.stdout.close()
        thread.join(timeout=.2)
