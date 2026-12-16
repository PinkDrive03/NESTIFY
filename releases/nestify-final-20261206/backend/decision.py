"""Decision support around the frozen B2 pipeline; no solver/validator changes."""
import copy,json,math,os,uuid
from pathlib import Path
from typing import Literal
from fastapi import HTTPException
from pydantic import BaseModel,ConfigDict,Field
from sa_sparrow.model import Instance
from sa_sparrow.runner import atomic_json

class ScenarioRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    dataset:str
    name:str=Field(default='Phương án',min_length=1,max_length=80)
    mode:Literal['competition','industrial']='competition'
    length:int=Field(default=6000,ge=1,le=20000,strict=True)
    width:int=Field(default=1500,ge=1,le=20000,strict=True)
    clearance:float=1
    time_limit:float=Field(default=30,ge=.2,le=120)
    seed:int=Field(default=42,ge=0,le=2**63-1)
    order_quantity:int=Field(default=100,ge=0,le=10**9,strict=True)
    stock_sheets:int=Field(default=0,ge=0,le=10**9,strict=True)
    price_per_m2:float=Field(default=0,ge=0,le=10**12)

def prepare_scenario(data:dict,r:ScenarioRequest):
    if r.clearance!=1:raise ValueError('B2 hiện chỉ hỗ trợ khe cắt 1 mm; không chạy kịch bản khe khác.')
    if r.mode=='competition' and (r.length!=6000 or r.width!=1500 or data['L']!=6000 or data['W']!=1500):
        raise ValueError('Competition Mode yêu cầu input và tấm vải 6000 × 1500 mm, khe cắt 1 mm.')
    result=copy.deepcopy(data);result['L']=r.length;result['W']=r.width
    Instance.parse(result)
    return result

def recorded_trace(events:list,metrics:dict):
    points=[];best=0
    for event in events:
        m=event.get('metrics') or {};t=event.get('wall_elapsed');n=m.get('complete_sets',0)
        if event.get('type')!='best' or m.get('valid') is not True or not isinstance(t,(float,int)) or not math.isfinite(t) or t<0 or n<=best:continue
        if points and t<points[-1]['seconds']:continue
        points.append(dict(seconds=t,sets=n));best=n
    target=metrics.get('complete_sets',0)
    return dict(points=points,time_to_first_feasible=points[0]['seconds'] if points else None,
                time_to_best=next((p['seconds'] for p in points if p['sets']==target),None),
                source='Recorded validated best events, supervisor monotonic wall_elapsed',
                includes_final_best=bool(points and best==target))

def register_decision_routes(app,context):
    @app.get('/api/industrial/capabilities')
    def capabilities():
        return dict(engine='B2',clearance_mm=[1],dimensions_mm=dict(min=1,max=20000,integer=True),
                    competition=dict(length=6000,width=1500,clearance=1,max_seconds=120),
                    ai_external_requests=False,industrial_changes_competition=False)

    @app.post('/api/industrial/scenarios',status_code=202)
    def create_scenario(r:ScenarioRequest):
        root=context.ROOT;config=json.loads((root/'release.json').read_text(encoding='utf8'))
        if os.environ.get('NESTIFY_ENGINE',config['default_engine'])!='B2':raise HTTPException(409,'Kịch bản sản xuất chỉ chạy production B2.')
        data=json.loads(context.resolve_dataset(r.dataset).read_text(encoding='utf-8-sig'))
        try:prepared=prepare_scenario(data,r)
        except (ValueError,KeyError,TypeError) as error:raise HTTPException(422,str(error))
        filename='industrial-'+uuid.uuid4().hex+'.json'
        atomic_json(root/'runs/uploads'/filename,prepared)
        metadata=r.model_dump();metadata['source_dataset']=metadata.pop('dataset')
        payload=dict(dataset=filename,method='M4',time_limit=r.time_limit,seed=r.seed,industrial=metadata)
        job=context.new_job('optimization',payload)
        folder=root/'runs'/job['id'];folder.mkdir(parents=True,exist_ok=True)
        atomic_json(folder/'scenario.json',payload)
        context.pool.submit(context.execute,job)
        return dict(id=job['id'],dataset=filename,scenario=metadata)

    @app.get('/api/industrial/scenarios')
    def scenarios():
        result=[]
        for path in sorted((context.ROOT/'runs').glob('*/scenario.json'),key=lambda p:p.stat().st_mtime,reverse=True)[:50]:
            try:
                r=json.loads(path.read_text(encoding='utf8'));live=context.jobs.get(path.parent.name)
                report=path.parent/'report.json';m=json.loads(report.read_text(encoding='utf8')).get('metrics') if report.exists() else None
                status=live['status'] if live else ('failed' if m.get('engine_error') else 'stopped' if m.get('stopped') else 'complete') if m else 'interrupted'
                result.append(dict(id=path.parent.name,dataset=r['dataset'],scenario=r['industrial'],status=status,metrics=m or (live.get('metrics') if live else None)))
            except (OSError,ValueError,KeyError,TypeError):continue
        return result

    @app.get('/api/decision/runs/{run_id}')
    def run_analysis(run_id:str):
        item,path=context.saved_run(run_id)
        try:report=json.loads((path.parent/'report.json').read_text(encoding='utf8'))
        except (OSError,ValueError):raise HTTPException(404,'Run analysis unavailable')
        return dict(run_id=run_id,trace=recorded_trace(report.get('events',[]),item['metrics']),
                    validation={k:item['metrics'].get(k) for k in ['valid','errors','checker','checked_pairs','official_checker']},
                    request=report['request'],metrics=item['metrics'])
