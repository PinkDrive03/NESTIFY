"""Pristine B0, original strip objective. Never aggregate its score with IU sets."""
import argparse,concurrent.futures,subprocess,sys,json,time,math,threading,hashlib
from pathlib import Path
import psutil
from shapely.geometry import Polygon
from shapely import affinity
import shapely
from shapely.strtree import STRtree
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def check(data):
    source={x['id']:x for x in data['items']};sol=data['solution'];placed=sol['layout']['placed_items'];counts={k:0 for k in source};shapes=[];boundary=0.;overlap=0.
    for p in placed:
        item=source[p['item_id']];counts[p['item_id']]+=1;v=item['shape']['data'];g=Polygon(v);t=p['transformation']
        if t.get('reflected',False):g=affinity.scale(g,xfact=-1,yfact=1,origin=(0,0))
        g=affinity.rotate(g,t['rotation'],origin=(0,0));g=affinity.translate(g,*t['translation']);shapes.append(g)
        a,b,c,d=g.bounds;boundary=max(boundary,-a,-b,c-sol['strip_width'],d-data['strip_height'])
    if shapes:
        array=np.asarray(shapes,dtype=object);pairs=STRtree(array).query(array);a,b=pairs[:,pairs[1]>pairs[0]]
        if len(a):overlap=float(shapely.area(shapely.intersection(array[a],array[b])).max())
    # Diagnostic f64 reconstruction of native f32 transformation export. Report
    # residuals explicitly, rather than pretending it is IU checker validation.
    return dict(quantity_correct=all(counts[k]==x['demand'] for k,x in source.items()),max_boundary_violation=boundary,max_overlap_area=overlap,checker='strip-original-f64-diagnostic',official_checker=False)

def main():
    a=argparse.ArgumentParser();a.add_argument('--out',required=True);a.add_argument('--cases',nargs='+',default=['fu','albano']);a.add_argument('--budgets',type=int,nargs='+',default=[5,15,30,60,120]);a.add_argument('--seeds',type=int,nargs='+',default=[42,123]);args=a.parse_args();out=ROOT/args.out;out.mkdir(parents=True,exist_ok=True)
    engine=ROOT/'target/release/sparrow-original.exe';rows=[];q=__import__('queue').Queue();lock=threading.Lock()
    for b in args.budgets:
        for case in args.cases:
            for seed in args.seeds:q.put((case,b,seed))
    def worker(slot):
        while not q.empty():
            try:case,budget,seed=q.get_nowait()
            except __import__('queue').Empty:return
            folder=out/f'{case}_{budget}_{seed}';folder.mkdir(exist_ok=True);inp=ROOT/'vendor/sparrow-original/data/input'/f'{case}.json';start=time.perf_counter();peak=0;stopped=False
            with (folder/'stdout.log').open('w') as stdout,(folder/'stderr.log').open('w') as stderr:
                p=subprocess.Popen([str(engine),'-i',str(inp),'-t',str(max(1,budget-2)),'-s',str(seed),'--workers','1'],cwd=folder,stdout=stdout,stderr=stderr)
                proc=psutil.Process(p.pid);proc.cpu_affinity([[0],[2],[4],[6]][slot])
                while p.poll() is None:
                    try:peak=max(peak,proc.memory_info().rss)
                    except psutil.NoSuchProcess:pass
                    if time.perf_counter()-start>=budget-.2:p.kill();stopped=True;break
                    time.sleep(.025)
                p.wait()
            files=list((folder/'output').glob('final_*.json'));row=dict(method='B0',case=case,budget=budget,seed=seed,runtime=time.perf_counter()-start,hard_stop=stopped,peak_memory_bytes=peak,affinity=[0,2,4,6][slot],engine_sha256=hashlib.sha256(engine.read_bytes()).hexdigest())
            if files:
                data=json.loads(files[0].read_text());row.update(check(data));row.update(strip_width=data['solution']['strip_width'],density=data['solution']['density'])
            else:row.update(strip_width=None,density=None,error='No final native JSON within wall deadline')
            row['runtime']=time.perf_counter()-start
            row['deadline_compliant']=row['runtime']<=budget
            (folder/'report.json').write_text(json.dumps(row,indent=2));
            with lock:
                rows.append(row);print(case,budget,seed,row.get('strip_width'),'stop',stopped,flush=True)
            q.task_done()
    threads=[threading.Thread(target=worker,args=(i,))for i in range(4)]
    for t in threads:t.start()
    for t in threads:t.join()
    (out/'results.json').write_text(json.dumps(rows,indent=2));print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
