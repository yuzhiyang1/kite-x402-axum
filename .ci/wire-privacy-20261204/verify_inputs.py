"""Verify exact repaired inputs; restore only the original decoder for the same final tests."""
import json, subprocess, sys
from pathlib import Path
m=json.loads(Path('.ci/wire-privacy-20261204/manifest.json').read_text())
for x in m['files']:
 actual=subprocess.check_output(['git','hash-object',x['path']]).decode().strip()
 assert actual==x['fixedBlob'], x['path']
 print(x['path']+': fixed blob '+actual)
if '--before' in sys.argv:
 file='kite-x402-axum/src/wire.rs'
 original=subprocess.check_output(['git','show',m['base']+':'+file])
 Path(file).write_bytes(original)
 assert subprocess.check_output(['git','hash-object',file]).decode().strip()==m['originalWireBlob']
 print('Original decoder blob restored: '+m['originalWireBlob'])
