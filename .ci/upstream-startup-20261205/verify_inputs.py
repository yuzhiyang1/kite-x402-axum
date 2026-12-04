"""Match final source/test blobs or restore only original main; leave final process fixtures unchanged."""
import json, subprocess, sys
from pathlib import Path
m = json.loads(Path('.ci/upstream-startup-20261205/manifest.json').read_text())
for item in m['files']:
    actual = subprocess.check_output(['git', 'hash-object', item['path']]).decode().strip()
    assert actual == item['fixedBlob'], item['path']
    print('Exact final input ' + item['path'] + ' ' + actual)
if '--before' in sys.argv:
    file = 'service/src/main.rs'
    Path(file).write_bytes(subprocess.check_output(['git', 'show', m['base'] + ':' + file]))
    assert subprocess.check_output(['git', 'hash-object', file]).decode().strip() == m['originalMainBlob']
    print('Actual original main restored; final e2e tests retained: ' + m['originalMainBlob'])
