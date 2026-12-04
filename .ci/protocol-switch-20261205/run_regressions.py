"""Run actual SDK proxy and real-service tests, retaining final fixtures across original/fixed input."""
import json,re,subprocess,sys
from pathlib import Path
m=json.loads(Path('.ci/protocol-switch-20261205/manifest.json').read_text())
proxy='kite-x402-axum/src/proxy.rs'
def git(*a):return subprocess.check_output(['git',*a]).decode().strip()
def blob(p):return git('hash-object','--path='+p,p)
stage=sys.argv[1]
if stage=='restore':
    Path(proxy).write_bytes(subprocess.check_output(['git','show','HEAD:'+proxy]))
    for row in m['files']:assert blob(row['path'])==row['fixedBlob'],row['path']
    print('FIXED_INPUTS_RESTORED '+json.dumps({p:blob(p) for p in [x['path'] for x in m['files']]}),flush=True)
    raise SystemExit(0)
assert stage in ['fixed','original']
for row in m['files']:assert blob(row['path'])==row['fixedBlob'],row['path']
if stage=='original':
    Path(proxy).write_bytes(subprocess.check_output(['git','show',m['base']+':'+proxy]))
    assert blob(proxy)==m['originalProxyBlob']
commands=[('sdk',['cargo','test','-p','kite-x402-axum','--locked','--test','proxy_forwarding','upstream_protocol_switch','--','--nocapture'],1),('process',['cargo','test','-p','kite-x402-service','--locked','--test','e2e','upstream_protocol_switch','--','--nocapture'],2)]
results={}
for label,args,total in commands:
    q=subprocess.run(args,capture_output=True,text=True)
    raw=q.stdout+q.stderr
    Path(stage+'-'+label+'.log').write_text(raw)
    print(raw,flush=True)
    expected=(total,0) if stage=='fixed' else (0,total)
    matches=re.findall(r'test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;',raw)
    assert len(matches)==1 and tuple(map(int,matches[0]))==expected,(label,q.returncode,matches)
    assert q.returncode==(0 if stage=='fixed' else 101)
    if stage=='original' and label=='process':
        assert raw.count('upstream protocol switch reached settlement')>=2,'No proof of erroneous settlement'
        assert raw.count('left: 1')>=2 and raw.count('right: 0')>=2,'Original must actually settle once per case'
    if stage=='original' and label=='sdk':assert 'left: 101' in raw and 'right: 502' in raw
    results[label]=dict(exit=q.returncode,passed=expected[0],failed=expected[1])
for row in m['files']:
    if row['path']!=proxy:assert blob(row['path'])==row['fixedBlob']
print('INPUT_'+stage.upper()+'_REGRESSIONS '+json.dumps(dict(results=results,proxyBlob=blob(proxy),fixtureBlobs={x['path']:blob(x['path']) for x in m['files'] if x['path']!=proxy})),flush=True)
