"""Strict new release checks, then replay all prior audits through exact projection."""
from pathlib import Path, PurePosixPath
import hashlib,json,sys,subprocess,tempfile,zlib,base64
ROOT=Path(__file__).resolve().parents[1]
NAME='data/release-mitsubishi-got1000.json'
M=json.loads((ROOT/NAME).read_bytes())
PATCHES=json.loads(zlib.decompress(base64.b64decode(M['reversePatchZlib'],validate=True)))
IDS=M['addedIds']
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(value):return sha(json.dumps(value,ensure_ascii=False,sort_keys=True).encode())
def inverse(path,data):
 if path not in M['afterSha256']:return data
 assert sha(data)==M['afterSha256'][path],'Unreviewed release change: '+path
 lines=data.decode().splitlines(keepends=True)
 for start,stop,original in reversed(PATCHES[path]):lines[start:stop]=original
 original=''.join(lines).encode()
 assert sha(original)==M['beforeSha256'][path],'Incorrect inverse: '+path
 return original
def project(target):
 base=set(M['beforeSha256']);new=set(M['newSha256'])|{NAME}
 expected=base|new
 actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and not set(p.relative_to(ROOT).parts)&{'.git','__pycache__'}}
 assert not base&new and actual==expected,(actual-expected,expected-actual)
 for p in expected:
  f=ROOT/p
  assert not f.is_symlink() and f.stat().st_nlink==1,p
  assert not PurePosixPath(p).is_absolute() and '..' not in PurePosixPath(p).parts,p
 for p,h in M['newSha256'].items():assert sha((ROOT/p).read_bytes())==h,p
 for p,h in M['beforeSha256'].items():
  data=inverse(p,(ROOT/p).read_bytes());assert sha(data)==h,p
  dest=target/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
def check_previous_release(legacy):
 oldrows=json.loads((legacy/'data/catalog.json').read_text());rows=json.loads((ROOT/'data/catalog.json').read_text())
 assert len(oldrows)==270 and len(rows)==273 and rows[:-3]==oldrows
 assert [r['id'] for r in rows[-3:]]==IDS and sum(r['priority']>0 for r in rows)==20
 assert all(r['priority']==0 for r in rows[-3:])
 assert digest(oldrows)==M['baseRowsSha256']
 assert {r['id']:digest(r) for r in rows[-3:]}==M['rowSha256ById']
 oldhistory=json.loads((legacy/'data/collection-history.json').read_text());history=json.loads((ROOT/'data/collection-history.json').read_text())
 assert history['batches'][-1]==M['batch']=={'sourceManifest':Path(NAME).name,'ids':IDS}
 history['batches'].pop();assert history==oldhistory
 for row in oldrows:
  p=row['specimen'];assert sha((ROOT/p).read_bytes())==sha((legacy/p).read_bytes())
 assert (ROOT/'scripts/check_repository_rename.py').read_bytes()==(legacy/'scripts/check_repository_rename.py').read_bytes()
 assert (ROOT/'data/repository-rename-20261202.json').read_bytes()==(legacy/'data/repository-rename-20261202.json').read_bytes()
 print('Exact release scope: all 270 baseline metadata and pixels unchanged, 20 recommendations, three approved GOT1000 entries only.',flush=True)
def main():
 with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-mitsubishi-') as t:
  prior=Path(t);project(prior);check_previous_release(prior)
  for n in ['mitsubishi_got1000','navigation','seo','assets','public_links','workspace','controls','html','mobile-header']:
   subprocess.run([sys.executable,str(ROOT/'tests'/f'{n}.test.py')],cwd=ROOT,check=True)
  methods=['test_checked_in_versions_match_actual_bytes_and_file_paths','test_two_builds_are_byte_identical','test_each_changed_asset_updates_only_its_own_version','test_missing_or_duplicate_reference_fails_without_writing_outputs','test_existing_versions_are_upgraded_without_other_html_changes','test_unversioned_sources_are_upgraded']
  subprocess.run([sys.executable,str(ROOT/'tests/asset-versioning.test.py'),*('AssetVersioning.'+n for n in methods)],cwd=ROOT,check=True)
  for n in ['filters','priority','state','curation','recent-sort']:subprocess.run(['node',f'tests/{n}.test.cjs'],cwd=ROOT,check=True)
  subprocess.run([sys.executable,str(prior/'scripts/workspace.py'),'check'],cwd=prior,check=True)
 print('GOT1000 release, exact repository-rename snapshot and all previous historical audits passed.',flush=True)
if __name__=='__main__':main()
