"""Convert literature nesting instances (ESICUP/sparrow set) into the Nestify input format.

Each instance becomes one product set: one piece type per shape, quantities reduced proportionally to at
most 40 pieces, and uniformly scaled so that 16-32 sets would fill 6000 x 1500 mm at 100% utilisation.
The conversion is fixed here before any engine is run on it.
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'research/nesting-v2/external'
NAMES = ['albano', 'blaz1', 'dagli', 'fu', 'jakobs1', 'jakobs2', 'mao', 'marques', 'shapes0', 'shapes1',
         'shirts', 'swim', 'trousers', 'gardeyn0', 'gardeyn1', 'gardeyn2', 'gardeyn3', 'gardeyn4',
         'gardeyn5', 'gardeyn6']
L, W = 6000, 1500


def signed_area(v):
    return sum(v[i][0] * v[(i + 1) % len(v)][1] - v[i][1] * v[(i + 1) % len(v)][0] for i in range(len(v))) / 2


def main():
    from shapely.geometry import Polygon
    OUT.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(NAMES):
        source = ROOT / 'vendor/jagua-rs/assets' / f'{name}.json'
        if not source.exists():
            source = ROOT / 'vendor/sparrow/data/input' / f'{name}.json'
        data = json.loads(source.read_text())
        shapes = []
        for item in data['items']:
            shape = item['shape']
            v = shape['data'] if shape['type'] == 'simple_polygon' else shape['data']['outer']
            if v[0] == v[-1]:
                v = v[:-1]
            poly = Polygon(v)
            tolerance = 0.0
            while len(v) > 96 or not Polygon(v).is_valid:
                tolerance = max(tolerance * 1.5, poly.length * 1e-4)
                v = [list(c) for c in poly.simplify(tolerance).exterior.coords][:-1]
            shapes.append((v, int(item['demand'])))
        if len(shapes) > 30:
            shapes = sorted(shapes, key=lambda s: -s[1] * abs(signed_area(s[0])))[:30]
        total = sum(d for _, d in shapes)
        factor = min(1.0, 40 / total)
        quantity = [max(1, int(d * factor)) for _, d in shapes]
        while sum(quantity) > 40:
            quantity[quantity.index(max(quantity))] -= 1
        area = sum(abs(signed_area(v)) * q for (v, _), q in zip(shapes, quantity))
        target = 16 + (index * 7) % 17
        scale = math.sqrt(L * W / target / area)
        # No piece may be wider than the fabric in its narrowest orientation.
        worst = max(min(max(p[0] for p in v) - min(p[0] for p in v), max(p[1] for p in v) - min(p[1] for p in v))
                    for v, _ in shapes)
        scale = min(scale, 0.9 * W / worst)
        pieces = []
        for i, ((v, _), q) in enumerate(zip(shapes, quantity)):
            x0, y0 = min(p[0] for p in v), min(p[1] for p in v)
            out = [[round((x - x0) * scale, 3), round((y - y0) * scale, 3)] for x, y in v]
            out = [p for k, p in enumerate(out) if p != out[k - 1]]
            if signed_area(out) < 0:
                out.reverse()
            pieces.append({'id': f'piece{i}', 'quantity': q, 'vertices': out})
        (OUT / f'{name}.json').write_text(json.dumps({'L': L, 'W': W, 'pieces': pieces}))


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(ROOT))
    from sa_sparrow.model import Instance
    main()
    for f in sorted(OUT.glob('*.json')):
        try:
            inst = Instance.parse(json.loads(f.read_text()))
            d = json.loads(f.read_text())
            print(f.name, len(d['pieces']), sum(p['quantity'] for p in d['pieces']), inst.upper_bound)
        except Exception as exc:
            print(f.name, 'REJECTED', exc)
            f.unlink()
