"""Offline CLI with an outer deadline watchdog and atomic feasible checkpoints."""
import time
ORIGIN=time.perf_counter()
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

def main():
    began=float(os.environ.get('SA_SPARROW_ORIGIN',str(ORIGIN)))
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input');p.add_argument('output')
    p.add_argument('--time-limit',type=float,default=120)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--method',choices=['M0','M1','M2','M3','M4','no-set','no-repair','no-adaptive'],default='M4')
    p.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    a=p.parse_args()
    if not .2<=a.time_limit<=120:p.error('time-limit must be 0.2–120 seconds')
    if not 0<=a.seed<=2**64-1:p.error('seed must be an unsigned 64-bit integer')
    input_path=Path(a.input).resolve();output=Path(a.output).resolve()
    if input_path==output:p.error('Input and output paths must differ')
    if not input_path.is_file():p.error('Input file not found')
    if a.worker:
        from sa_sparrow.production import run,atomic_json
        best,metrics,events=run(input_path,a.time_limit,a.seed,a.method,checkpoint=output)
        atomic_json(output,best,True)
        atomic_json(str(output)+'.report.json',dict(metrics=metrics,events=events))
        print(json.dumps(metrics))
        if metrics.get('engine_error'):raise SystemExit(1)
        return
    # The parent does not import scientific or web packages. It can enforce wall time
    # even if a third-party engine or validator ignores its cooperative deadline.
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text('{"placements":[]}',encoding='utf8')
    budget=max(.2,a.time_limit-min(1.,a.time_limit*.1))
    cmd=[sys.executable,str(Path(__file__).resolve()),str(input_path),str(output),'--time-limit',str(budget),'--seed',str(a.seed),'--method',a.method,'--worker']
    process=subprocess.Popen(cmd,start_new_session=(os.name!='nt'))
    watchdog=False
    try:
        process.wait(timeout=max(.01,a.time_limit-(time.perf_counter()-began)-min(.8,a.time_limit*.1)))
    except subprocess.TimeoutExpired:
        watchdog=True
        if os.name=='nt':
            import psutil
            try:
                descendants=psutil.Process(process.pid).children(recursive=True)
                for child in reversed(descendants):
                    try:child.kill()
                    except psutil.NoSuchProcess:pass
            except psutil.NoSuchProcess:pass
            process.kill()
        else:
            # Worker handles its engine deadline normally; kill group on Unix watchdog.
            import signal
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:pass
        process.wait(timeout=2)
        print('Watchdog stopped worker; retained last validated checkpoint.',file=sys.stderr)
    report=Path(str(output)+'.report.json')
    if report.exists():
        result=json.loads(report.read_text(encoding='utf8'));result['cli_wall_seconds']=time.perf_counter()-began;result['watchdog_stopped']=watchdog;result['requested_time_limit']=a.time_limit
        report.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
    if process.returncode and process.returncode>0 and not watchdog:sys.exit(process.returncode)

if __name__=='__main__':
    project_python=Path(__file__).resolve().parent/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if project_python.exists() and Path(sys.executable).resolve()!=project_python.resolve():
        # Preserve the required `python solver.py input output` invocation without
        # installing anything or accessing the network while solving.
        env={**os.environ,'SA_SPARROW_ORIGIN':os.environ.get('SA_SPARROW_ORIGIN',str(ORIGIN))}
        sys.exit(subprocess.call([str(project_python),str(Path(__file__).resolve()),*sys.argv[1:]],env=env))
    main()
