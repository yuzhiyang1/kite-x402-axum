"""Check fixed blobs, or restore only baseline business code while keeping identical final regressions."""
import json,subprocess,sys
from pathlib import Path
m=json.loads(Path('.ci/webhook-debug-20261204/manifest.json').read_text())
for item in m['files']:
 p=Path(item['path'])
 actual=subprocess.check_output(['git','hash-object',str(p)]).decode().strip()
 assert actual==item['fixedBlob']
 if '--before' in sys.argv:
  original=subprocess.check_output(['git','show',m['base']+':'+str(p)]).decode()
  fixed=p.read_text()
  before=original.split('#[cfg(test)]',1)[0]+'#[cfg(test)]'+fixed.split('#[cfg(test)]',1)[1]
  digest=subprocess.check_output(['git','hash-object','--stdin'],input=before.encode()).decode().strip()
  assert digest==item['beforeBlob']
  p.write_text(before)
  assert p.read_text().split('#[cfg(test)]',1)[0]==original.split('#[cfg(test)]',1)[0]
  print(str(p)+': original business prefix and identical final tests verified')
 else: print(str(p)+': exact fixed blob '+actual)
