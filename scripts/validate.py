from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sa_sparrow.validator import validate
p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('solution');a=p.parse_args()
r=validate(json.loads(Path(a.input).read_text(encoding='utf-8-sig')),json.loads(Path(a.solution).read_text(encoding='utf-8-sig')))
print(json.dumps(r,indent=2,ensure_ascii=True));sys.exit(0 if r['valid'] else 1)
