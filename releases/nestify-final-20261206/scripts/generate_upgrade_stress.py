"""Independently generated geometry stress instances. Not competition measurements."""
import json,math,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'research/upgrades/stress';out.mkdir(parents=True,exist_ok=True)
    cases={}
    cases['exact-border']={'L':100,'W':100,'pieces':[dict(id='full',quantity=1,vertices=[[0,0],[100,0],[100,100],[0,100]])]}
    cases['circle-border']={'L':100,'W':100,'pieces':[dict(id='disc',quantity=1,radius=50)]}
    cases['circle-fabric-line']={'L':6000,'W':1500,'pieces':[dict(id='disc',quantity=1,radius=750)]}
    cases['exact-clearance']={'L':101,'W':100,'pieces':[dict(id='strip',quantity=1,vertices=[[0,0],[50,0],[50,100],[0,100]])]}
    cases['mixed-cavity']={'L':240,'W':160,'pieces':[dict(id='L',quantity=1,vertices=[[0,0],[60,0],[60,10],[10,10],[10,60],[0,60]]),dict(id='disc',quantity=2,radius=9)]}
    cases['thin-offset']={'L':1000,'W':100,'pieces':[dict(id='sliver',quantity=3,vertices=[[1e5,1e5],[1e5+300,1e5],[1e5+300,1e5+1],[1e5,1e5+1]]),dict(id='disc',quantity=1,radius=3)]}
    rng=random.Random(20261206)
    for name,types,quantity,vertices in [('repeat',2,8,8),('heterogeneous',12,1,11),('complex256',2,2,256),('demand-skew',3,1,20)]:
        pieces=[]
        for i in range(types):
            r=rng.uniform(20,60);v=[]
            for j in range(vertices):
                a=2*math.pi*j/vertices;rad=r*(.55 if j%2 else 1);v.append([rad*math.cos(a),rad*math.sin(a)])
            pieces.append(dict(id=f'p{i}',quantity=(10 if i==0 else 1) if name=='demand-skew' else quantity,vertices=v))
        cases[name]=dict(L=600,W=300,pieces=pieces)
    for name,data in cases.items():(out/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
    (out/'generation.json').write_text(json.dumps(dict(seed=20261206,files=list(cases),purpose='geometry stress, independent of official held-out data'),indent=2))
if __name__=='__main__':main()
