"""Compare captured default-parallel runs, serial runs and isolated-test runs without weakening assertions."""
import json,os,subprocess
from pathlib import Path
file=Path('kite-x402-axum/tests/facilitator_log_privacy.rs')
fixed=file.read_bytes()
original=subprocess.check_output(['git','show','b20738277104cc52ab136d6a06935bbc9a9ac05e:'+file.as_posix()])
command=['cargo','test','-p','kite-x402-axum','--locked','--test','facilitator_log_privacy']
env=dict(os.environ,CARGO_INCREMENTAL='0',RUST_BACKTRACE='1',CARGO_TERM_COLOR='always')
def execute(extra):
 q=subprocess.run(command+extra,capture_output=True,env=env)
 out=q.stdout+q.stderr
 assert q.returncode in (0,101),out.decode(errors='replace')[-1800:]
 if q.returncode:
  assert b'test result: FAILED.' in out and b'facilitator_privacy_remote_failures_omit_body_and_decoder_values' in out
 return q.returncode,out
try:
 file.write_bytes(original)
 failures=0
 with Path('diagnosis-original.log').open('wb') as log:
  for i in range(30):
   code,out=execute([])
   failures+=code!=0
   log.write(('original parallel iteration '+str(i)+' exit '+str(code)+'\n').encode()+out)
 print('Original captured parallel failures:',failures,'/30',flush=True)
 assert failures>0,'Original concurrent failure did not reproduce; investigate before claiming cause'
 for i in range(5):
  code,out=execute(['--','--test-threads=1'])
  assert code==0,out.decode(errors='replace')[-2500:]
 print('Original serial control:5/5 passed',flush=True)
finally:
 file.write_bytes(fixed)
with Path('diagnosis-isolated.log').open('wb') as log:
 for i in range(30):
  code,out=execute([])
  log.write(('isolated parallel iteration '+str(i)+' exit '+str(code)+'\n').encode()+out)
  assert code==0,out.decode(errors='replace')[-2500:]
print('Isolated captured parallel control:30/30 passed',flush=True)
Path('diagnosis-summary.json').write_text(json.dumps({'originalCapturedParallelFailures':failures,'originalCapturedParallelRuns':30,'originalSerialPasses':5,'isolatedCapturedParallelPasses':30})+'\n')
