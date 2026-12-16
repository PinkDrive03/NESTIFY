"""Verify shipped source/assets/binaries; operational config and outputs are mutable."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'release-manifest.json').read_text())
bad=[name for name,expected in manifest['files'].items() if not (ROOT/name).is_file() or hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected]
if bad:raise SystemExit('Changed/missing release files: '+', '.join(bad))
print('Release integrity verified:',len(manifest['files']),'files')
