"""Check the public search UI, then replay the exact pre-search catalog audits."""
from pathlib import Path
import base64, hashlib, json, subprocess, sys, tempfile, zlib
ROOT=Path(__file__).resolve().parents[1]
NAME='data/release-search-20261204.json'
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
  targetfile=target/p;targetfile.parent.mkdir(parents=True,exist_ok=True);targetfile.write_bytes(data)
 assert set(M['beforeSha256'])==set(M['afterSha256']) <= actual-new
def main():
 run(['node','tests/search.test.cjs'])
 for name in ['filters','priority','state','curation','recent-sort']:run(['node',f'tests/{name}.test.cjs'])
 for name in ['navigation','seo','assets','public_links','workspace','controls','html','mobile-header','mitsubishi_got1000']:run([sys.executable,f'tests/{name}.test.py'])
 methods=['test_checked_in_versions_match_actual_bytes_and_file_paths','test_two_builds_are_byte_identical','test_each_changed_asset_updates_only_its_own_version','test_missing_or_duplicate_reference_fails_without_writing_outputs','test_existing_versions_are_upgraded_without_other_html_changes','test_unversioned_sources_are_upgraded']
 run([sys.executable,'tests/asset-versioning.test.py',*('AssetVersioning.'+n for n in methods)])
 with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-search-') as t:
  before=Path(t);project(before)
  # Historical audit independently verifies every original file, including the unchanged 273 entries.
  run([sys.executable,'scripts/workspace.py','check'],before)
 print('Search release checks passed; all historical bytes and audits preserved.',flush=True)
if __name__=='__main__':main()
