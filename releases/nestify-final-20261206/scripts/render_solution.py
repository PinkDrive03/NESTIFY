"""Render a VERIFIED measured JSON. SVG is auxiliary, never solver output."""
import sys,json,html,argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sa_sparrow.model import Instance
from sa_sparrow.validator import validate
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('solution');p.add_argument('svg');p.add_argument('--label',default='Measured research output');a=p.parse_args()
    inst=Instance.parse(json.loads(Path(a.input).read_text(encoding='utf-8-sig')));text=Path(a.solution).read_text(encoding='utf8');solution=json.loads(text);m=validate(inst,solution)
    if not m['valid']:raise ValueError('Refusing to visualize an invalid solution as feasible')
    L,W=inst.raw['L'],inst.raw['W'];scale=1000/L;height=W*scale;source={x['id']:x for x in inst.raw['pieces']}
    palette=['#286f7c','#8e6baf','#b58a39','#5b8c62','#9a6673','#617fa7','#96846b','#537e83','#a97c5e','#6c779d','#759653','#b17168']
    colors={k:palette[i%len(palette)]for i,k in enumerate(source)};esc=lambda x:html.escape(str(x),quote=True)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{int(height+300)}" viewBox="0 0 1120 {height+300}">',
        '<rect width="100%" height="100%" fill="#f3f5f7"/>',
        '<g font-family="Arial,sans-serif" fill="#192631">',
        f'<text x="60" y="38" font-size="22" font-weight="700">{esc(a.label)}</text>',
        '<text x="60" y="62" font-size="12" fill="#5b6975">Actual solver JSON · original geometry · internal f64 validation · not official submission-checker certification</text>',
        f'<text x="60" y="94" font-size="16">Complete sets: {m["complete_sets"]}   |   Utilization: {m["utilization"]:.2%}   |   Waste: {m["waste_area"]/1e6:.4f} m²</text>',
        f'<g transform="translate(60,120)"><rect x="0" y="0" width="1000" height="{height}" fill="#e4e9ec" stroke="#8e9aa3"/>',
        f'<g transform="translate(0,{height}) scale({scale},-{scale})" stroke="#283b47" stroke-width="1.5">']
    for piece in solution['placements']:
        pid=piece['piece_id'];color=colors[pid];title=f'{pid} · set {piece["set_id"]}'
        if 'center' in piece:
            x,y=piece['center'];out.append(f'<circle cx="{x:.9f}" cy="{y:.9f}" r="{source[pid]["radius"]}" fill="{color}"><title>{esc(title)}</title></circle>')
        else:
            points=' '.join(f'{x:.9f},{y:.9f}'for x,y in piece['vertices']);out.append(f'<polygon points="{points}" fill="{color}"><title>{esc(title)}</title></polygon>')
    out.extend(['</g></g>',f'<text x="60" y="{height+143}" font-size="12">{L:g} × {W:g} mm · 1 mm minimum piece clearance · border contact permitted</text>'])
    for i,(pid,color)in enumerate(colors.items()):
        x=60+(i%8)*125;y=height+174+(i//8)*23
        out.append(f'<rect x="{x}" y="{y-10}" width="12" height="12" rx="2" fill="{color}"/><text x="{x+18}" y="{y}" font-size="11">{esc(pid)}</text>')
    digest=hashlib.sha256(text.encode()).hexdigest()
    out.extend([f'<text x="60" y="{height+253}" font-size="10" fill="#66737f">Input: {esc(Path(a.input).name)} · JSON SHA-256: {digest[:24]}…</text>',f'<text x="60" y="{height+273}" font-size="10" fill="#66737f">Visualization only. Submit/export the original placements JSON; do not measure validity from this SVG.</text>','</g></svg>'])
    path=Path(a.svg);path.parent.mkdir(parents=True,exist_ok=True);path.write_text('\n'.join(out),encoding='utf8');print(json.dumps(dict(svg=str(path),**{k:v for k,v in m.items()if k!='errors'})))
if __name__=='__main__':main()
