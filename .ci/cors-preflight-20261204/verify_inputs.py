"""Pin repaired inputs and restore only baseline CORS business logic, retaining all final tests."""
import json, subprocess, sys
from pathlib import Path
m=json.loads(Path('.ci/cors-preflight-20261204/manifest.json').read_text())
for x in m['files']:
 actual=subprocess.check_output(['git','hash-object',x['path']]).decode().strip()
 assert actual==x['fixedBlob'], x['path']
 print(x['path']+': fixed blob '+actual)
if '--before' in sys.argv:
 f='service/src/cors.rs'
 original=subprocess.check_output(['git','show',m['base']+':'+f]).decode()
 fixed=Path(f).read_text()
 before=original.split('#[cfg(test)]',1)[0]+'#[cfg(test)]'+fixed.split('#[cfg(test)]',1)[1]
 assert subprocess.check_output(['git','hash-object','--stdin'],input=before.encode()).decode().strip()==m['beforeCorsBlob']
 Path(f).write_text(before)
 assert before.split('#[cfg(test)]',1)[0]==original.split('#[cfg(test)]',1)[0]
 print('Original CORS business prefix with identical final tests restored: '+m['beforeCorsBlob'])
