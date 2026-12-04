"""Check repaired blobs, then restore exact original business files while retaining final tests."""
import json,subprocess,sys
from pathlib import Path
m=json.loads(Path('.ci/facilitator-privacy-20261204/manifest.json').read_text())
for x in m['files']:
 actual=subprocess.check_output(['git','hash-object',x['path']]).decode().strip()
 assert actual==x['fixedBlob'],x['path']
 print('Fixed blob '+x['path']+' '+actual)
if '--before' in sys.argv:
 for file,blob in m['originalBlobs'].items():
  Path(file).write_bytes(subprocess.check_output(['git','show',m['base']+':'+file]))
  assert subprocess.check_output(['git','hash-object',file]).decode().strip()==blob
  print('Original business blob '+file+' '+blob)
