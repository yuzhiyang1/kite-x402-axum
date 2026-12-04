import json,subprocess,sys
from pathlib import Path
m=json.loads(Path('.ci/chain-index-20261204/manifest.json').read_text())
def blob(path):return subprocess.check_output(['git','hash-object',path]).decode().strip()
for item in m['files']:
 assert blob(item['path'])==item['fixedBlob'],item['path']
 print('Fixed input '+item['path']+' '+item['fixedBlob'])
if '--before' in sys.argv:
 path=m['file'];fixed=Path(path).read_text();original=subprocess.check_output(['git','show',m['base']+':'+path]).decode()
 before=original.split('#[cfg(test)]',1)[0]+'#[cfg(test)]'+fixed.split('#[cfg(test)]',1)[1]
 Path(path).write_text(before)
 assert blob(path)==m['beforeBlob']
 print('Original reconciliation business with identical final tests '+m['beforeBlob'])
