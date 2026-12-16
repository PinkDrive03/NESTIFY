"""E2 optional final-geometry acceleration; derived from project validator, not jagua replacement."""
from __future__ import annotations
from collections import Counter, defaultdict
import math
import numpy as np
import shapely
from shapely.geometry import Polygon, Point, box
from shapely.strtree import STRtree
from .model import Instance, EPS, GAP, point

def rigid_fit(original, submitted):
    p, q = np.asarray(original, dtype=float), np.asarray(submitted, dtype=float)
    pc, qc = p.mean(axis=0), q.mean(axis=0)
    a, b = p-pc, q-qc
    real = np.sum(a[:, 0]*b[:, 0] + a[:, 1]*b[:, 1])
    imag = np.sum(a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0])
    theta = math.atan2(float(imag), float(real))
    c, s = math.cos(theta), math.sin(theta)
    rot = np.array([[c, -s], [s, c]])
    fitted = a @ rot.T + qc
    return fitted, float(np.max(np.linalg.norm(fitted-q, axis=1)))

def _validate(instance: Instance | dict, solution: dict, prepared):
    inst = instance if isinstance(instance, Instance) else Instance.parse(instance)
    source = {p['id']: p for p in inst.raw['pieces']}
    errors, shapes, counts = [], [], defaultdict(Counter)
    placements = solution.get('placements') if isinstance(solution, dict) else None
    if not isinstance(placements, list):
        placements = []
        errors.append(dict(code='SCHEMA', message='placements must be a list'))
    for i, p in enumerate(placements):
        def fail(code, message):
            errors.append(dict(code=code, placements=[i], message=message))
        if not isinstance(p, dict) or not isinstance(p.get('piece_id'), str) or p.get('piece_id') not in source:
            fail('UNKNOWN_PIECE', 'Unknown piece_id'); continue
        sid = p.get('set_id')
        if not isinstance(sid, int) or isinstance(sid, bool) or sid < 0:
            fail('SET_ID', 'set_id must be a nonnegative integer'); continue
        orig = source[p['piece_id']]
        counts[sid][p['piece_id']] += 1
        if 'radius' in orig:
            if not point(p.get('center')) or 'vertices' in p:
                fail('CIRCLE_SCHEMA', 'Circle requires only a finite center'); continue
            cx, cy = p['center']; r = orig['radius']
            geom, bounds = Point(cx, cy), (cx-r, cy-r, cx+r, cy+r)
        else:
            v = p.get('vertices')
            if not isinstance(v, list) or len(v) != len(orig['vertices']) or not all(point(x) for x in v) or 'center' in p:
                fail('VERTICES', 'Vertex count/order must match input'); continue
            fitted, residual = prepared.fit(orig['id'], v)
            if residual > EPS:
                fail('RIGIDITY', f'Rigid-fit residual {residual:.12g} mm exceeds tolerance'); continue
            geom, r = Polygon(fitted), 0.0
            bounds = geom.bounds
        x0, y0, x1, y1 = bounds
        if x0 < -EPS or y0 < -EPS or x1 > inst.raw['L']+EPS or y1 > inst.raw['W']+EPS:
            fail('BOUNDARY', 'Piece outside fabric')
        shapes.append((i, geom, float(r), bounds))
    expected = Counter({p['id']: p['quantity'] for p in source.values()})
    for sid, actual in counts.items():
        if actual != expected:
            errors.append(dict(code='INCOMPLETE_SET', set_id=sid, message=f'Expected {dict(expected)}, got {dict(actual)}'))
    # Bounds include actual circle radii; STRtree therefore cannot omit circle neighbours.
    if shapes:
        bounds = np.asarray([b for _, _, _, b in shapes])
        boxes = shapely.box(*bounds.T)
        expanded = shapely.box(bounds[:,0]-GAP,bounds[:,1]-GAP,bounds[:,2]+GAP,bounds[:,3]+GAP)
        tree = STRtree(boxes)
        pairs = tree.query(expanded)
    else:
        pairs = np.empty((2,0),dtype=int)
    checked = 0
    pair_a,pair_b=pairs[:,pairs[1]>pairs[0]]
    geoms=np.asarray([g for _,g,_,_ in shapes],dtype=object)
    radii=np.asarray([r for _,_,r,_ in shapes])
    distances=shapely.distance(geoms[pair_a],geoms[pair_b])-radii[pair_a]-radii[pair_b]
    for a,bi,distance in zip(pair_a,pair_b,distances):
        i,g,r,_=shapes[int(a)]
        j,h,s,_=shapes[int(bi)]
        checked += 1
        distance=float(distance)
        if distance < GAP-EPS:
            errors.append(dict(code='CLEARANCE', placements=[i, j], distance=distance,
                               message='Minimum Euclidean clearance below 1 mm'))
    valid = not errors
    n = len(counts) if valid else 0
    area = inst.raw['L']*inst.raw['W']
    return dict(valid=valid, complete_sets=n, waste_area=area-n*inst.area_set,
                utilization=n*inst.area_set/area, upper_bound=inst.upper_bound,
                optimality_gap=(inst.upper_bound-n)/inst.upper_bound if inst.upper_bound else 0,
                errors=errors, checked_pairs=checked, checker='internal-shapely-f64')


class PreparedValidator:
    """Bounded original-shape cache (at most 30 types) + vectorized distances.

    Independent original validator still gates the final serialized archive.
    No quantized transformations, approximate distances or partial native losses.
    """
    def __init__(self,instance):
        self.instance=instance
        self.centered={}
        for p in instance.raw['pieces']:
            if 'vertices' in p:
                array=np.asarray(p['vertices'],dtype=float)
                self.centered[p['id']]=array-array.mean(axis=0)
    def fit(self,key,submitted):
        a=self.centered[key];q=np.asarray(submitted,dtype=float);qc=q.mean(axis=0);b=q-qc
        real=np.sum(a[:,0]*b[:,0]+a[:,1]*b[:,1]);imag=np.sum(a[:,0]*b[:,1]-a[:,1]*b[:,0])
        theta=math.atan2(float(imag),float(real));c,s=math.cos(theta),math.sin(theta)
        fitted=a@np.array([[c,-s],[s,c]]).T+qc
        return fitted,float(np.max(np.linalg.norm(fitted-q,axis=1)))
    def validate(self,solution):return _validate(self.instance,solution,self)
