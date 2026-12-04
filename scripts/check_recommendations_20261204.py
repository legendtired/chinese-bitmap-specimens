"""Audit the approved 20-entry recommendation order and preserve every prior check."""
from pathlib import Path
import base64, hashlib, json, subprocess, sys, tempfile, zlib
ROOT=Path(__file__).resolve().parents[1]
NAME='data/update-recommendations-20261204.json'
M=json.loads((ROOT/NAME).read_text())
PATCHES=json.loads(zlib.decompress(base64.b64decode(M['reversePatchZlib'],validate=True)))
def sha(data):return hashlib.sha256(data).hexdigest()
def run(cmd,root=ROOT):subprocess.run(cmd,cwd=root,check=True)
def project(target):
 new=set(M['addedSha256'])|{NAME}
 actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and not set(p.relative_to(ROOT).parts)&{'.git','__pycache__'}}
 assert new<=actual
 for p,h in M['addedSha256'].items():assert sha((ROOT/p).read_bytes())==h,p
 for p in actual-new:
  f=ROOT/p
  assert not f.is_symlink() and f.stat().st_nlink==1,p
  data=f.read_bytes()
  if p in M['afterSha256']:
   assert sha(data)==M['afterSha256'][p],p
   lines=data.decode().splitlines(keepends=True)
   for start,stop,original in reversed(PATCHES[p]):lines[start:stop]=original
   data=''.join(lines).encode()
   assert sha(data)==M['beforeSha256'][p],p
  dest=target/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 assert set(M['beforeSha256'])==set(M['afterSha256']) <= actual-new
def main():
 run(['node','tests/recommendations-20261204.test.cjs'])
 run(['node','tests/search.test.cjs'])
 for name in ['navigation','seo','assets','public_links','workspace','controls','html','mobile-header']:
  run([sys.executable,f'tests/{name}.test.py'])
 with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-recommendations-') as t:
  before=Path(t);project(before)
  past=json.loads((before/'data/catalog.json').read_text());now=json.loads((ROOT/'data/catalog.json').read_text())
  assert len(past)==len(now)==273
  for a,b in zip(past,now):
   assert a['id']==b['id']
   assert {k:v for k,v in a.items() if k!='priority'}=={k:v for k,v in b.items() if k!='priority'}
  assert {r['id']:r['priority'] for r in past if r['priority']>0}==M['beforePriorityById']
  run([sys.executable,'scripts/workspace.py','check'],before)
 print('Approved 20 recommendations in order; all nonpriority metadata, original sample pixels, and prior release checks preserved.',flush=True)
if __name__=='__main__':main()
