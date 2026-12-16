"""Paired independent trials; each watchdog budget includes CLI startup and export.

Four P cores, one logical processor per run (no SMT sibling sharing). Compilation
is separately pinned to E cores. No held-out inputs are selected by default.
"""
from __future__ import annotations
import argparse,json,sys,subprocess,time,hashlib,threading,queue,csv,platform,os
sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8')
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--methods',nargs='+',default=['B1','B2','B3','D0','E1','E2','E3','E4','E5','E6','E7','E8-trial'])
    p.add_argument('--budgets',nargs='+',type=int,default=[5,15,30,60,120]);p.add_argument('--seeds',nargs='+',type=int,default=[42,123]);p.add_argument('--count',type=int,default=2);p.add_argument('--split',choices=['development','validation','held_out'],default='development');p.add_argument('--inputs',nargs='+');p.add_argument('--workers',type=int,default=4);p.add_argument('--solver',choices=['dam_solver.py','ablation_solver.py'],default='dam_solver.py');a=p.parse_args()
    out=(ROOT/a.out).resolve();out.mkdir(parents=True,exist_ok=True)
    inputs=[Path(x).resolve() for x in a.inputs] if a.inputs else [ROOT/'vendor/ITHackathon/train'/x for x in json.loads((ROOT/'research/splits.json').read_text())[a.split][:a.count]]
    paths=[ROOT/'dam_solver.py',ROOT/'sa_sparrow/upgrade_worker.py',ROOT/'sa_sparrow/prepared_validator.py',ROOT/'sa_sparrow/validator.py',ROOT/'sa_sparrow/runner.py',ROOT/'sa_sparrow/model.py',ROOT/'sa_sparrow/packingsolver_adapter.py',ROOT/'scripts/benchmark_upgrades.py',*list((ROOT/'engine-upgrades/src').glob('*.rs')),*list((ROOT/'engine-baseline/src').glob('*.rs')),*list((ROOT/'target/release').glob('*sparrow*.exe'))]
    if a.solver=='ablation_solver.py':paths.extend([ROOT/'ablation_solver.py',ROOT/'sa_sparrow/ablation_worker.py'])
    hashes={str(x.relative_to(ROOT)):hashlib.sha256(x.read_bytes()).hexdigest() for x in paths}
    manifest=dict(source_hashes=hashes,inputs={str(x.relative_to(ROOT)):hashlib.sha256(x.read_bytes()).hexdigest() for x in inputs},methods=a.methods,budgets=a.budgets,seeds=a.seeds,split=a.split,platform=platform.platform(),python=sys.version,affinity=[0,2,4,6][:a.workers],start_utc=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())
    manifest['clock_origin']='external benchmark controller before interpreter/process launch'
    manifest['binary_source_map']={'target/release/dam-sparrow.exe':'research/upgrades/baselines/D0-v3','target/release/dam-sparrow-snapshot.exe':'engine-upgrades'}
    manifest_path=out/'manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text())['source_hashes']!=hashes:raise RuntimeError('Changed source/binary: use a new benchmark directory')
    if not manifest_path.exists():manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf8')
    tasks=queue.Queue();rows=[];lock=threading.Lock()
    for limit in a.budgets:
        for inp in inputs:
            for seed in a.seeds:
                for method in a.methods:tasks.put((inp,seed,limit,method))
    def worker(slot):
        while True:
            try:inp,seed,limit,method=tasks.get_nowait()
            except queue.Empty:return
            path=out/f'{inp.stem}_{method}_{limit}_{seed}.json';report=path.with_suffix('.json.report.json')
            if not report.exists():
                cmd=[sys.executable,str(ROOT/a.solver),str(inp),str(path),'--variant',method,'--seed',str(seed),'--time-limit',str(limit),'--affinity',str([0,2,4,6][slot])]
                started=time.perf_counter();watchdog=False;diagnostic='';process=None
                try:
                    process=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8',env={**os.environ,'DAM_ORIGIN':str(started),'PYTHONUTF8':'1'})
                    try:stdout,stderr=process.communicate(timeout=max(.01,limit-(time.perf_counter()-started)-.15))
                    except subprocess.TimeoutExpired:
                        watchdog=True
                        import psutil
                        try:
                            owner=psutil.Process(process.pid)
                            for child in reversed(owner.children(recursive=True)):
                                try:child.kill()
                                except psutil.NoSuchProcess:pass
                            owner.kill()
                        except psutil.NoSuchProcess:pass
                        stdout,stderr=process.communicate(timeout=.5)
                    observed=time.perf_counter()-started;diagnostic=stderr[-2000:]+stdout[-2000:]
                    if not report.exists():raise RuntimeError(diagnostic or 'No program report before external watchdog')
                    data=json.loads(report.read_text(encoding='utf8'));m=data['metrics'];m['program_reported_runtime']=m['runtime'];m['runtime']=observed;m['external_watchdog']=watchdog;m['external_clock_origin']=True;m['deadline_compliant']=bool(m['deadline_compliant'] and observed<=limit)
                    if watchdog:m['engine_error']=m.get('engine_error') or 'External watchdog stopped CLI'
                    report.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
                except Exception as e:
                    observed=time.perf_counter()-started
                    if not path.exists():path.write_text('{"placements":[]}',encoding='utf8')
                    from sa_sparrow.model import Instance
                    from sa_sparrow.validator import validate
                    checked=validate(Instance.parse(json.loads(inp.read_text(encoding='utf-8-sig'))),json.loads(path.read_text(encoding='utf8')))
                    data=dict(metrics={**checked,'runtime':observed,'time_limit':limit,'seed':seed,'variant':method,'deadline_compliant':observed<=limit,'engine_error':str(e),'external_clock_origin':True,'external_watchdog':watchdog,'peak_memory_bytes':None},telemetry={},events=[])
                    report.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
                    with lock:
                        with (out/'failures.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(input=inp.name,seed=seed,budget=limit,method=method,error=str(e)))+'\n')
            data=json.loads(report.read_text(encoding='utf8'));row={**data['metrics'],'dataset':inp.name,'method':method,'budget':limit}
            tel=data.get('telemetry',{});row['sample_evaluations']=tel.get('sample_evaluations');row['sample_evaluations_per_second']=tel.get('sample_evaluations_per_second')
            # Missing native instrumentation is null, never fabricated throughput.
            row={k:v for k,v in row.items() if not isinstance(v,(dict,list))}
            with lock:
                rows.append(row)
                with (out/'rows.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
                print(f'{len(rows)} {inp.name} {method} {limit}s seed={seed}: sets={row.get("complete_sets")} wall={row.get("runtime",0):.3f} valid={row.get("valid")} err={bool(row.get("engine_error"))}',flush=True)
            tasks.task_done()
    threads=[threading.Thread(target=worker,args=(i,)) for i in range(a.workers)]
    for t in threads:t.start()
    for t in threads:t.join()
    if rows:
        keys=sorted(set().union(*(r.keys() for r in rows)))
        with (out/'results.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
    print('DONE',len(rows),flush=True)

if __name__=='__main__':main()
