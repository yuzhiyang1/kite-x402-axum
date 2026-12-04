"""Assert fixed input blobs; restore actual SDK and service business prefix with final tests intact."""
import json,subprocess,sys
from pathlib import Path
m=json.loads(Path('.ci/webhook-origin-20261204/manifest.json').read_text())
for x in m['files']:
 actual=subprocess.check_output(['git','hash-object',x['path']]).decode().strip()
 assert actual==x['fixedBlob'],x['path']
 print('Fixed input '+x['path']+' '+actual)
if '--before' in sys.argv:
 sdk='kite-x402-axum/src/webhook.rs'
 Path(sdk).write_bytes(subprocess.check_output(['git','show',m['base']+':'+sdk]))
 assert subprocess.check_output(['git','hash-object',sdk]).decode().strip()==m['originalSdkBlob']
 print('Original SDK '+m['originalSdkBlob'])
 file='service/src/webhooks.rs'
 original=subprocess.check_output(['git','show',m['base']+':'+file]).decode()
 fixed=Path(file).read_text()
 before=original.split('#[cfg(test)]',1)[0]+'#[cfg(test)]'+fixed.split('#[cfg(test)]',1)[1]
 Path(file).write_text(before)
 assert subprocess.check_output(['git','hash-object',file]).decode().strip()==m['beforeServiceBlob']
 print('Original service business prefix with final tests '+m['beforeServiceBlob'])
