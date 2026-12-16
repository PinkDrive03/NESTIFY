"""Offline experimental CLI; legacy solver.py and web defaults remain unchanged."""
from __future__ import annotations
import sys,time
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
ORIGIN=time.perf_counter()
import argparse,json,os,subprocess,tempfile,hashlib,uuid
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description='DAM-Sparrow research CLI (explicit experimental variants)')
    parser.add_argument('input');parser.add_argument('output');parser.add_argument('--time-limit',type=float,default=120.)
    parser.add_argument('--seed',type=int,default=42);parser.add_argument('--variant',default='D0')
    parser.add_argument('--affinity',type=int,nargs='+');a=parser.parse_args()
    if not .5<=a.time_limit<=120:parser.error('time-limit must be between 0.5 and 120 seconds')
    if not 0<=a.seed<=2**64-1:parser.error('seed must be an unsigned 64-bit integer')
    input_path=Path(a.input).resolve();output=Path(a.output).resolve()
    if input_path==output:parser.error('Input and output paths must differ')
    if not input_path.is_file():parser.error('Input file not found')
    root=Path(__file__).resolve().parent
    # Bootstrap once into the installed project interpreter; retain the original
    # clock/deadline across this additional process startup.
    python=root/'.venv/Scripts/python.exe'
    if python.exists() and Path(sys.prefix).resolve()!=python.parent.parent.resolve():
        env={**os.environ,'DAM_ORIGIN':os.environ.get('DAM_ORIGIN',str(ORIGIN))}
        return subprocess.call([str(python),str(Path(__file__).resolve()),*sys.argv[1:]],env=env)
    origin=float(os.environ.get('DAM_ORIGIN',ORIGIN));deadline=origin+a.time_limit
    import psutil
    owner=psutil.Process()
    if a.affinity:owner.cpu_affinity(a.affinity)
    output=Path(a.output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    archive=Path(tempfile.mkdtemp(prefix='dam-sparrow-'))
    cmd=[sys.executable,'-m','sa_sparrow.upgrade_worker',str(Path(a.input).resolve()),str(archive),a.variant,str(a.seed),str(deadline),str(origin),str(a.time_limit)]
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','RAYON_NUM_THREADS':'1','PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'}
    peak=0;forced=False
    with tempfile.TemporaryFile() as logs, tempfile.TemporaryFile() as errors:
        p=subprocess.Popen(cmd,cwd=root,stdout=logs,stderr=errors,env=env)
        while p.poll() is None:
            try:
                family=[owner,*owner.children(recursive=True)];peak=max(peak,sum(x.memory_info().rss for x in family if x.is_running()))
            except (psutil.NoSuchProcess,psutil.AccessDenied):pass
            if time.perf_counter()>=deadline-min(2.,max(1.,a.time_limit*.02)):
                forced=True
                try:
                    proc=psutil.Process(p.pid)
                    for child in proc.children(recursive=True):
                        try:child.kill()
                        except psutil.NoSuchProcess:pass
                    proc.kill()
                except psutil.NoSuchProcess:pass
                break
            time.sleep(.025)
        try:p.wait(timeout=.1)
        except subprocess.TimeoutExpired:pass
        errors.seek(0);error=errors.read().decode('utf8',errors='replace')[-4000:]
        logs.seek(0);event_log=logs.read().decode('utf8',errors='replace')
    data=None
    for snapshot in sorted(archive.glob('*.json'),reverse=True):
        try:
            candidate=json.loads(snapshot.read_text(encoding='utf8'))
            if hashlib.sha256(candidate['solution_text'].encode()).hexdigest()==candidate['sha256']:data=candidate;break
        except (OSError,ValueError,KeyError):continue
    if data is not None:text=data['solution_text']
    else:
        text='{"placements":[]}';data={'metrics':{'valid':True,'complete_sets':0,'engine_error':error or 'No validated archive'},'telemetry':{},'events':[]}
    from sa_sparrow.persistence import atomic_text
    atomic_text(output,text)
    metrics={**data['metrics'],'runtime':time.perf_counter()-origin,'time_limit':a.time_limit,'hard_stop':forced,
        'deadline_compliant':time.perf_counter()-origin<=a.time_limit,'peak_memory_bytes':peak,'worker_exit_code':p.returncode,
        'variant':a.variant,'seed':a.seed,'affinity':a.affinity,'official_checker':False}
    if p.returncode not in (0,None) and not forced:metrics['engine_error']=error or f'Worker exited {p.returncode}'
    metrics['archive_directory']=str(archive)
    if error:metrics['worker_stderr']=error
    report={k:v for k,v in data.items() if k!='solution_text'};report['metrics']=metrics
    output.with_suffix(output.suffix+'.events.jsonl').write_text(event_log,encoding='utf8')
    report_path=output.with_suffix(output.suffix+'.report.json')
    report_path.write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
    metrics['runtime']=time.perf_counter()-origin
    metrics['deadline_compliant']=metrics['runtime']<=a.time_limit
    report_path.write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
    print(json.dumps(metrics,ensure_ascii=False));return 0 if metrics['valid'] and metrics['deadline_compliant'] and not metrics.get('engine_error') else 1

if __name__=='__main__':raise SystemExit(main())
