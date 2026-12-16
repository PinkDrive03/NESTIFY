"""Optional optimality certificates from ORIGINAL geometry, not a replacement search.

Only return when a simple construction attains a mathematically valid upper
bound. A failed certificate leaves native Sparrow free to search as before.
"""
from __future__ import annotations
import math
from fractions import Fraction
from .model import Instance
from .validator import validate
import json

def certify(instance:Instance):
    if len(instance.raw['pieces'])!=1:return None
    piece=instance.raw['pieces'][0];q=piece['quantity'];L,W=instance.raw['L'],instance.raw['W']
    x0,y0,x1,y1=instance.features[0]['bbox'];w,h=x1-x0,y1-y0
    if w>L or h>W:return None
    nx=math.floor((L+1)/(w+1)+1e-12);ny=math.floor((W+1)/(h+1)+1e-12)
    # Upper bounds use exact rational arithmetic on parsed polygon coordinates.
    # This does NOT turn the later floating-point geometry validator into an
    # exact-arithmetic checker. For non-line circles, pi > 3 gives a safe bound.
    if 'radius' in piece:
        lower_area=Fraction(3)*int(piece['radius'])**2*q
    else:
        v=[(Fraction(a),Fraction(b)) for a,b in piece['vertices']]
        lower_area=abs(sum(a*v[(i+1)%len(v)][1]-b*v[(i+1)%len(v)][0] for i,(a,b) in enumerate(v)))/2*q
    upper=int(Fraction(int(L)*int(W))//lower_area);proof='grid reaches rational area upper bound'
    # Two or more positive-area pieces with a positive mutual gap cannot cover
    # a connected rectangular sheet exactly. Tighten an integral area ratio.
    if Fraction(int(L)*int(W))%lower_area==0 and upper*q>=2:
        upper-=1;proof='grid reaches rational area bound tightened by positive clearance'
    if 'radius' in piece and (2*piece['radius']==W or 2*piece['radius']==L):
        # All centers are forced onto one line. Consecutive centers must be
        # at least 2r+1 apart, giving an exact interval-packing upper bound.
        diameter=2*int(piece['radius'])
        nx=(int(L)+1)//(diameter+1);ny=(int(W)+1)//(diameter+1)
        upper=(nx*ny)//q;proof='circle centers forced onto a line; integer interval upper bound'
    n=(nx*ny)//q
    if n!=upper or n*q>10000:return None
    placements=[]
    for i in range(n*q):
        x=float((i%nx)*(w+1)-x0);y=float((i//nx)*(h+1)-y0)
        p=dict(set_id=i//q+1,piece_id=piece['id'])
        if 'radius' in piece:p['center']=[x,y]
        else:p['vertices']=[[a+x,b+y] for a,b in piece['vertices']]
        placements.append(p)
    from .runner import json_fixed
    text=json_fixed(dict(placements=placements));solution=json.loads(text);metrics=validate(instance,solution)
    if not metrics['valid'] or metrics['complete_sets']!=upper:return None
    return solution,metrics,dict(method='C0-certified-boundary',proof=proof,certified_upper_bound=upper,
        area_upper_bound=instance.upper_bound,original_geometry=True,official_submission_checker=False)
