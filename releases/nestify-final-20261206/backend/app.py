from __future__ import annotations
import asyncio,csv,io,json,threading,time,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI,HTTPException
from fastapi.responses import StreamingResponse,Response,FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from sa_sparrow.model import Instance
from sa_sparrow.runner import ROOT,METHODS,run,atomic_json,json_fixed
from sa_sparrow.supervisor import supervised_run
from sa_sparrow.validator import validate

app=FastAPI(title='Nestify',version='0.2.0')
pool=ThreadPoolExecutor(max_workers=1,thread_name_prefix='solver')
jobs={};lock=threading.RLock()
datasets=ROOT/'vendor/ITHackathon/train'
uploads=ROOT/'runs/uploads';uploads.mkdir(parents=True,exist_ok=True)
splits=json.loads((ROOT/'research/splits.json').read_text(encoding='utf8')) if (ROOT/'research/splits.json').exists() else {}

def resolve_dataset(name):
    if Path(name).name!=name or not name.endswith('.json'):raise HTTPException(400,'Invalid dataset ID')
    for folder in [uploads,datasets]:
        p=folder/name
        if p.is_file():return p
    raise HTTPException(404,'Dataset not found')

class RunRequest(BaseModel):
    dataset:str
    method:str='M4'
    time_limit:float=Field(default=30,ge=.2,le=120)
    seed:int=Field(default=42,ge=0,le=2**63-1)

class BenchmarkRequest(BaseModel):
    dataset:str
    methods:list[str]=Field(default=['M0','M1','M2','M3','M4'],min_length=1,max_length=8)
    time_limit:float=Field(default=10,ge=.2,le=120)
    seed:int=Field(default=42,ge=0,le=2**63-1)

@app.middleware('http')
async def bound_dataset_body(request,call_next):
    if request.method=='POST' and request.url.path=='/api/datasets':
        try:declared=int(request.headers.get('content-length','0'))
        except ValueError:return JSONResponse({'detail':'Invalid Content-Length'},status_code=400)
        if declared>8_000_000:return JSONResponse({'detail':'Dataset limit is 8 MB'},status_code=413)
        if len(await request.body())>8_000_000:return JSONResponse({'detail':'Dataset limit is 8 MB'},status_code=413)
    return await call_next(request)

@app.get('/api/health')
def health():
    config=json.loads((ROOT/'release.json').read_text(encoding='utf8'))
    return dict(release_version=config['version'],production_engine=config['default_engine'],gate_status=config['gate_status'],status='ok',engine=(ROOT/'target/release/sa-sparrow.exe').exists() or (ROOT/'target/release/sa-sparrow').exists(),methods=METHODS,checker='internal-shapely-f64')

@app.get('/api/datasets')
def list_datasets():
    development=set(splits.get('development',[]))
    return [dict(id=p.name,split='imported' if p.parent==uploads else 'development')
            for folder in [datasets,uploads] for p in sorted(folder.glob('*.json'))
            if p.parent==uploads or p.name in development]

@app.get('/api/datasets/{name}')
def get_dataset(name:str):
    data=json.loads(resolve_dataset(name).read_text(encoding='utf8'))
    return dict(data=data,summary=Instance.parse(data).summary())

@app.post('/api/datasets')
def upload(data:dict):
    try:inst=Instance.parse(data)
    except (ValueError,TypeError,KeyError) as e:raise HTTPException(422,str(e))
    name=f'import-{uuid.uuid4().hex[:12]}.json';atomic_json(uploads/name,data)
    return dict(id=name,summary=inst.summary())

def new_job(kind,request):
    with lock:
        if any(j['status'] in ['queued','running'] for j in jobs.values()):
            raise HTTPException(409,'A job is already active; stop it or wait for completion')
        # Bound RAM retention of large placement snapshots in a long-running local studio.
        while len(jobs)>=12:jobs.pop(next(iter(jobs)))
        jid=uuid.uuid4().hex
        job=dict(id=jid,kind=kind,request=request,status='queued',events=[],solution={'placements':[]},metrics=None,stop=threading.Event(),rows=[])
        jobs[jid]=job
    return job

def append(job,e):
    with lock:
        # Only retain one full solution, plus a bounded tail of scalar progress events.
        if e.get('type') in ['best','done']:
            job['solution']=e['solution'];job['metrics']=e['metrics']
        scalar={k:v for k,v in e.items() if k!='solution'}
        scalar['seq']=job.get('seq',0)+1;job['seq']=scalar['seq'];job['events'].append(scalar)
        if len(job['events'])>1500:job['events']=job['events'][-1000:]

def execute(job):
    job['status']='running';r=job['request'];out=ROOT/'runs'/job['id'];out.mkdir(parents=True,exist_ok=True)
    try:
        if job['kind']=='optimization':
            sol,m,events=supervised_run(resolve_dataset(r['dataset']),r['time_limit'],r['seed'],r['method'],lambda e:append(job,e),job['stop'],out/'solution.json')
            m.setdefault('production_engine',__import__('os').environ.get('NESTIFY_ENGINE',json.loads((ROOT/'release.json').read_text())['default_engine']) if r['method']=='M4' else r['method'])
            atomic_json(out/'report.json',dict(metrics=m,events=events,request=r))
            if m['engine_error']:raise RuntimeError(m['engine_error'])
        else:
            for method in r['methods']:
                if job['stop'].is_set():break
                sol,m,events=supervised_run(resolve_dataset(r['dataset']),r['time_limit'],r['seed'],method,
                                 lambda e,method=method:append(job,{**e,'method':method}),job['stop'])
                row=dict(dataset=r['dataset'],**{k:v for k,v in m.items() if k!='errors'})
                job['rows'].append(row);atomic_json(out/f'{method}.json',dict(solution=sol,metrics=m,events=events))
                append(job,dict(type='benchmark-row',phase='benchmark',row=row))
            atomic_json(out/'benchmark.json',job['rows'])
        job['status']='stopped' if job['stop'].is_set() else 'complete'
    except Exception as e:
        job['status']='failed';append(job,dict(type='error',message=str(e)))
    append(job,dict(type='job-end',status=job['status']))

@app.post('/api/jobs',status_code=202)
def create_job(r:RunRequest):
    resolve_dataset(r.dataset)
    if r.method not in METHODS:raise HTTPException(422,'Unknown method')
    job=new_job('optimization',r.model_dump());pool.submit(execute,job)
    return dict(id=job['id'])

@app.post('/api/benchmarks',status_code=202)
def create_benchmark(r:BenchmarkRequest):
    resolve_dataset(r.dataset)
    if any(m not in METHODS for m in r.methods):raise HTTPException(422,'Unknown method')
    job=new_job('benchmark',r.model_dump());pool.submit(execute,job)
    return dict(id=job['id'])

def get_job(jid):
    if jid not in jobs:raise HTTPException(404,'Job not found')
    return jobs[jid]

@app.get('/api/jobs/{jid}')
def state(jid:str):
    with lock:
        j=get_job(jid)
        return {k:v for k,v in j.items() if k not in ['stop','solution']} | {'events':j['events'][-50:]}

@app.post('/api/jobs/{jid}/stop')
def stop_job(jid:str):
    j=get_job(jid);j['stop'].set()
    return dict(status='stop-requested')

@app.get('/api/jobs/{jid}/solution')
def solution(jid:str):
    return Response(json_fixed(get_job(jid)['solution']),media_type='application/json',headers={'Content-Disposition':'attachment; filename="nestify-solution.json"'})

@app.get('/api/jobs/{jid}/events')
async def events(jid:str):
    j=get_job(jid)
    async def stream():
        seq=0
        while True:
            with lock:pending=[e for e in j['events'] if e['seq']>seq];status=j['status']
            for e in pending:
                seq=e['seq'];yield 'data: '+json.dumps(e,ensure_ascii=True)+'\n\n'
            if status in ['complete','failed','stopped'] and not pending:break
            await asyncio.sleep(.15)
    return StreamingResponse(stream(),media_type='text/event-stream',headers={'Cache-Control':'no-cache'})

@app.get('/api/benchmark-results')
def stored_benchmarks():
    rows=[]
    for p in sorted((ROOT/'research/benchmarks').glob('*/results.json')):
        env=p.parent/'environment.json'
        if env.exists() and json.loads(env.read_text(encoding='utf8')).get('comparison_eligible') is False:continue
        rows.extend(json.loads(p.read_text(encoding='utf8')))
    # Finished comparisons survive server restarts; active jobs remain live.
    live_ids=set(jobs)
    for p in sorted((ROOT/'runs').glob('*/benchmark.json')):
        if p.parent.name in live_ids:continue
        try:
            stored=json.loads(p.read_text(encoding='utf8'))
            if isinstance(stored,list):rows.extend(r for r in stored if isinstance(r,dict))
        except (OSError,ValueError):continue
    for j in jobs.values():rows.extend(j['rows'])
    return rows

def saved_run(run_id):
    # Only the opaque IDs generated by this app can address stored run files.
    if len(run_id)!=32 or any(c not in '0123456789abcdef' for c in run_id):
        raise HTTPException(404,'Run not found')
    folder=ROOT/'runs'/run_id
    report=folder/'report.json';solution=folder/'solution.json'
    if not report.is_file() or not solution.is_file():raise HTTPException(404,'Run not found')
    try:
        raw=json.loads(report.read_text(encoding='utf8'));m=raw['metrics'];request=raw['request']
        from datetime import datetime,timezone
        item=dict(id=run_id,dataset=request['dataset'],method=request['method'],seed=request['seed'],
            time_limit=request['time_limit'],metrics=m,
            status='failed' if m.get('engine_error') else 'stopped' if m.get('stopped') else 'complete',
            created_at=datetime.fromtimestamp(report.stat().st_mtime,timezone.utc).isoformat())
        return item,solution
    except (OSError,ValueError,KeyError,TypeError):raise HTTPException(404,'Run unavailable')

@app.get('/api/runs')
def recent_runs():
    rows=[]
    for report in (ROOT/'runs').glob('*/report.json'):
        try:rows.append(saved_run(report.parent.name)[0])
        except HTTPException:continue
    return sorted(rows,key=lambda r:r['created_at'],reverse=True)[:20]

@app.get('/api/runs/{run_id}')
def read_run(run_id:str):
    item,path=saved_run(run_id)
    try:return {**item,'solution':json.loads(path.read_text(encoding='utf8'))}
    except (OSError,ValueError):raise HTTPException(404,'Solution unavailable')

@app.get('/api/runs/{run_id}/solution')
def export_run(run_id:str):
    _,path=saved_run(run_id)
    # Preserve the actual validated decimal JSON instead of reconstructing it.
    return FileResponse(path,media_type='application/json',filename='nestify-solution.json')

@app.get('/api/benchmark.csv')
def export_csv():
    rows=stored_benchmarks();f=io.StringIO()
    if rows:
        keys=sorted(set().union(*(r.keys() for r in rows)));w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
    return Response(f.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="benchmark.csv"'})

@app.post('/api/validate')
def validation(data:dict):
    try:return validate(data['input'],data['solution'])
    except (ValueError,TypeError,KeyError) as e:raise HTTPException(422,str(e))

from .decision import register_decision_routes
import sys
register_decision_routes(app,sys.modules[__name__])

dist=ROOT/'frontend/dist'
if dist.exists():app.mount('/',StaticFiles(directory=dist,html=True),name='studio')
