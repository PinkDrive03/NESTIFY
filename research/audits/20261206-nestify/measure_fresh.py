"""Audit-only measurement controller; does not change application or baseline source."""
from pathlib import Path
import os,sys,time,subprocess,json,hashlib,platform,datetime
import psutil
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));OUT=ROOT/'research/audits/20261206-nestify/fresh-120-v2';OUT.mkdir(parents=True,exist_ok=True)
psutil.Process().cpu_affinity([0])
INPUT=ROOT/'vendor/ITHackathon/train/set_000286.json'
plan=[('B1',42),('Nestify',42),('Nestify',123),('B1',123)]
manifest={'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'dataset':str(INPUT.relative_to(ROOT)),'input_sha256':hashlib.sha256(INPUT.read_bytes()).hexdigest(),'affinity':[0],'processor':platform.processor(),'platform':platform.platform(),'python':sys.version,'budget':120,'plan':plan,'clock':'perf_counter before Popen to communicate return; includes validation and JSON export; post-hoc audit validation separate','checker':'internal-shapely-f64; no official submission checker','thread_limits':1}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
rows=[]
for method,seed in plan:
 output=OUT/f'{method}-{seed}.json'
 if output.exists():raise RuntimeError('Refusing to replace an existing audit run')
 cmd=[sys.executable,str(ROOT/('dam_solver.py' if method=='B1' else 'solver.py')),str(INPUT),str(output),'--time-limit','120','--seed',str(seed)]
 if method=='B1':cmd+=['--variant','B1','--affinity','0']
 env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','RAYON_NUM_THREADS':'1','PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'}
 start=time.perf_counter();env.update(DAM_ORIGIN=str(start),SA_SPARROW_ORIGIN=str(start))
 process=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8',env=env)
 forced=False
 try:stdout,stderr=process.communicate(timeout=120)
 except subprocess.TimeoutExpired:
  forced=True
  for child in reversed(psutil.Process(process.pid).children(recursive=True)):
   try:child.kill()
   except psutil.NoSuchProcess:pass
  process.kill();stdout,stderr=process.communicate()
 wall=time.perf_counter()-start
 output.with_suffix('.stdout.txt').write_text(stdout,encoding='utf8');output.with_suffix('.stderr.txt').write_text(stderr,encoding='utf8')
 report=Path(str(output)+'.report.json');data=json.loads(report.read_text()) if report.exists() else {}
 from sa_sparrow.validator import validate
 validation_start=time.perf_counter();validation=validate(json.loads(INPUT.read_text()),json.loads(output.read_text())) if output.exists() else {'valid':False,'errors':['Missing JSON']}
 row={'method':method,'seed':seed,'requested_budget':120,'external_wall_seconds':wall,'deadline_compliant':wall<=120,'returncode':process.returncode,'forced':forced,'posthoc_validation_seconds':time.perf_counter()-validation_start,'validation':validation,'reported_metrics':data.get('metrics'),'command':cmd,'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest() if output.exists() else None}
 rows.append(row);(OUT/'results.json').write_text(json.dumps(rows,indent=2));print(json.dumps({k:row[k] for k in ['method','seed','external_wall_seconds','returncode','validation']}),flush=True)
print('AUDIT COMPLETE',flush=True)
