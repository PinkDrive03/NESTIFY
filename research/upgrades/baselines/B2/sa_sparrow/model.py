from __future__ import annotations
from dataclasses import dataclass
import math
from shapely.geometry import Polygon

EPS = 1e-6
GAP = 1.0

def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def point(p):
    return isinstance(p, (list, tuple)) and len(p) == 2 and all(number(x) for x in p)

@dataclass(frozen=True)
class Instance:
    raw: dict
    area_set: float
    upper_bound: int
    features: list[dict]

    @classmethod
    def parse(cls, data):
        if not isinstance(data, dict):
            raise ValueError('Input must be an object')
        if any(not number(data.get(k)) or data[k] <= 0 or int(data[k]) != data[k] for k in ('L', 'W')):
            raise ValueError('L and W must be positive integers')
        # Small containers are deliberately allowed for geometry and regression tests.
        pieces = data.get('pieces')
        if not isinstance(pieces, list) or not 1 <= len(pieces) <= 30:
            raise ValueError('Expected 1–30 piece types')
        ids, features, total = set(), [], 0
        for p in pieces:
            if not isinstance(p, dict) or not isinstance(p.get('id'), str) or not p['id'] or p['id'] in ids:
                raise ValueError('Piece IDs must be nonempty unique strings')
            ids.add(p['id'])
            q = p.get('quantity')
            if not isinstance(q, int) or isinstance(q, bool) or q <= 0:
                raise ValueError('Quantity must be a positive integer')
            total += q
            if ('vertices' in p) == ('radius' in p):
                raise ValueError('Provide exactly vertices or radius')
            if 'radius' in p:
                r = p['radius']
                if not number(r) or r < 1 or int(r) != r:
                    raise ValueError('Circle radius must be an integer >= 1')
                area, bounds, centroid, convexity = math.pi * r*r, [-r, -r, r, r], [0, 0], 1.0
            else:
                v = p['vertices']
                if not isinstance(v, list) or not 3 <= len(v) <= 256 or not all(point(x) for x in v):
                    raise ValueError('Polygon needs 3–256 finite vertices')
                if any(v[i] == v[(i+1) % len(v)] for i in range(len(v))):
                    raise ValueError('Adjacent duplicate polygon vertices')
                shape = Polygon(v)
                if not shape.is_valid or shape.area <= 0 or not shape.exterior.is_ccw:
                    raise ValueError('Polygon must be simple, positive area and counterclockwise')
                area, bounds = shape.area, list(shape.bounds)
                centroid = list(shape.centroid.coords[0])
                convexity = area / shape.convex_hull.area
            features.append(dict(id=p['id'], quantity=q, area=area, bbox=bounds,
                                 centroid=centroid, convexity=convexity,
                                 vertices=len(p.get('vertices', [])), kind='circle' if 'radius' in p else 'polygon'))
        if total > 40:
            raise ValueError('A set may contain at most 40 pieces')
        area_set = math.fsum(f['area']*f['quantity'] for f in features)
        return cls(data, area_set, math.floor(data['L']*data['W']/area_set), features)

    def summary(self):
        return dict(L=self.raw['L'], W=self.raw['W'], area_set=self.area_set,
                    upper_bound=self.upper_bound, pieces_per_set=sum(p['quantity'] for p in self.raw['pieces']),
                    features=self.features)
