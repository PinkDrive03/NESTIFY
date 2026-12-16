"""M3 fixed-target feasibility adapter. No knapsack partial sets are exported."""
import json,math,sys,time
from pathlib import Path
import packingsolver.irregular as ps
from .model import Instance

def emit(x):print(json.dumps(x),flush=True)

def convert(inp,sol,target):
    if not sol.full() or sol.number_of_bins()!=1:return None
    out=[];counts=[0]*len(inp['pieces'])
    for item in sol.bin(0).items:
        i=item.item_type_id;p=inp['pieces'][i]
        if item.mirror:raise ValueError('Unexpected reflection from PackingSolver')
        a=math.radians(item.angle);c,s=math.cos(a),math.sin(a)
        # Despite its name, bl_corner is a translation applied AFTER rotation
        # of the original coordinates; verified against upstream solution.cpp.
        if 'radius' in p:
            placement={'center':[item.bl_corner.x,item.bl_corner.y]}
        else:
            v=[[c*x-s*y,s*x+c*y] for x,y in p['vertices']]
            placement={'vertices':[[x+item.bl_corner.x,y+item.bl_corner.y] for x,y in v]}
        counts[i]+=1
        out.append(dict(set_id=(counts[i]-1)//p['quantity']+1,piece_id=p['id'],**placement))
    if any(counts[i]!=target*p['quantity'] for i,p in enumerate(inp['pieces'])):return None
    return dict(placements=out)

def main():
    inp=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));inst=Instance.parse(inp)
    deadline=time.monotonic()+float(sys.argv[2])
    # Current Python binding exposes no RNG seed. Runs are sequential, but seed
    # reproducibility for this third-party solver is explicitly not guaranteed.
    for target in range(1,inst.upper_bound+1):
        remaining=deadline-time.monotonic()
        if remaining<=.01:break
        emit(dict(type='progress',phase='exploration',target_sets=target))
        b=ps.InstanceBuilder();b.set_objective(ps.Objective.Feasibility)
        b.set_item_item_minimum_spacing(1.0001)
        # Binding default for item-bin spacing is zero (edge contact is allowed).
        b.add_bin_type(ps.build_rectangle(0,inp['L'],0,inp['W']),copies=1)
        for p in inp['pieces']:
            shape=ps.build_circle(p['radius']) if 'radius' in p else ps.build_shape([tuple(v) for v in p['vertices']])
            b.add_item_type(shape,copies=p['quantity']*target,allowed_rotations=[(0,360,False)])
        params=ps.OptimizeParameters();params.verbosity_level=0
        params.time_limit=remaining
        params.optimization_mode=ps.OptimizationMode.NotAnytimeSequential
        params.use_tree_search=True
        sol=ps.optimize(b.build(),params).solution
        candidate=convert(inp,sol,target)
        if candidate is None:break
        emit(dict(type='candidate',phase='validation',solution=candidate))

if __name__=='__main__':main()
