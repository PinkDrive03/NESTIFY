"""Real public upload, solver, event transport, exact export and cancellation."""
import hashlib,json,sys,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sa_sparrow.validator import validate
BASE='https://nestify-murex.vercel.app'
def request(path,body=None,raw=False,base=BASE):
    req=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=35) as response:
        data=response.read();return data if raw else json.loads(data)
def main():
    data=json.loads((ROOT/'vendor/ITHackathon/train/set_000624.json').read_text(encoding='utf-8-sig'))
    health=request('/api/health');assert health['production_engine']=='B2'
    upload=request('/api/datasets',data);dataset=upload['id']
    job=request('/api/jobs',{'dataset':dataset,'method':'M4','time_limit':10,'seed':42})['id']
    eventtypes=[]
    with urllib.request.urlopen(BASE+'/api/jobs/'+job+'/events',timeout=35) as stream:
        for line in stream:
            if line.startswith(b'data: '):eventtypes.append(json.loads(line[6:]).get('type'))
    state=request('/api/jobs/'+job);assert state['status']=='complete',state
    exported=request('/api/jobs/'+job+'/solution',raw=True)
    local=request('/api/jobs/'+job+'/solution',raw=True,base='http://127.0.0.1:8766');assert exported==local
    verdict=validate(data,json.loads(exported));assert verdict['valid'] and verdict['complete_sets']>0
    assert 'best' in eventtypes and 'job-end' in eventtypes,eventtypes
    (ROOT/'release-evidence/public-export.json').write_bytes(exported)
    cancel=request('/api/jobs',{'dataset':dataset,'method':'M4','time_limit':120,'seed':42})['id']
    time.sleep(3);request('/api/jobs/'+cancel+'/stop',{})
    for _ in range(30):
        stopped=request('/api/jobs/'+cancel)
        if stopped['status'] not in ['queued','running']:break
        time.sleep(.3)
    assert stopped['status']=='stopped',stopped
    stopped_verdict=validate(data,request('/api/jobs/'+cancel+'/solution'));assert stopped_verdict['valid']
    bad=False
    try:request('/api/datasets',{'invalid':True})
    except urllib.error.HTTPError as error:bad=error.code==422
    assert bad
    report={'frontend':BASE,'health':health,'upload':upload,'job':job,'metrics':state.get('metrics'),'validation':verdict,'event_types':eventtypes,'export_sha256':hashlib.sha256(exported).hexdigest(),'public_export_matches_local_bytes':True,'cancellation':{'job':cancel,'status':stopped['status'],'validation':stopped_verdict},'invalid_input_422':bad}
    (ROOT/'release-evidence/public-integration.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
