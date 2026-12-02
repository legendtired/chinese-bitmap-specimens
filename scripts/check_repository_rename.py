"""Verify current renamed site and replay the unmodified immutable pre-rename suite.

The projection validates every current file first, then reverses only the
approved text edits. Historical files, release manifests, snapshots and tests
are byte-identical to their original commit; no historical assertions are
disabled, hashes rewritten, or raw font sources added.
"""
from pathlib import Path, PurePosixPath
import base64, hashlib, json, re, subprocess, sys, tempfile, zlib
ROOT=Path(__file__).resolve().parents[1]
NAME='data/repository-rename-20261202.json'
M=json.loads((ROOT/NAME).read_text())
PATCHES=json.loads(zlib.decompress(base64.b64decode(M['reversePatchZlib'],validate=True)))
OLD_REPO='https://github.com/legendtired/'+'chinese-bitmap-specimens'
REPO='https://github.com/legendtired/cn-bitmap'
OLD_SITE='https://legendtired.github.io/'+'chinese-bitmap-specimens/'
SITE='https://fonts.resmx.com/'

def sha(data):return hashlib.sha256(data).hexdigest()
def digest(value):return sha(json.dumps(value,ensure_ascii=False,sort_keys=True).encode())
def normalized(value):
 if isinstance(value,list):return [normalized(x) for x in value]
 if isinstance(value,dict):return {k:normalized(v) for k,v in value.items()}
 if isinstance(value,str):return value.replace(OLD_REPO, REPO).replace(OLD_SITE,SITE)
 return value

def legacy_bytes(path,data):
 if path not in M['afterSha256']:return data
 assert sha(data)==M['afterSha256'][path],f'Unreviewed rename change: {path}'
 lines=data.decode().splitlines(keepends=True)
 for start,stop,original in reversed(PATCHES[path]):
  lines[start:stop]=original
 old=''.join(lines).encode()
 assert sha(old)==M['beforeSha256'][path],f'Incorrect inverse: {path}'
 return old

def legacy_projection(target):
 # Exact path scope and hashes include all specimens, release fixtures and tests.
 expected=set(M['beforeSha256'])|set(M['newSha256'])|{NAME}
 actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and not set(p.relative_to(ROOT).parts)&{'.git','__pycache__'}}
 assert actual==expected,(actual-expected,expected-actual)
 for path in expected:
  p=ROOT/path
  assert not p.is_symlink() and p.stat().st_nlink==1,path
  assert not PurePosixPath(path).is_absolute() and '..' not in PurePosixPath(path).parts,path
 for path,h in M['newSha256'].items():
  assert sha((ROOT/path).read_bytes())==h,path
 for path,h in M['beforeSha256'].items():
  original=legacy_bytes(path,(ROOT/path).read_bytes())
  assert sha(original)==h,path
  p=target/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(original)

def current_checks(legacy):
 oldrows=json.loads((legacy/'data/catalog.json').read_text())
 rows=json.loads((ROOT/'data/catalog.json').read_text())
 assert len(rows)==len(oldrows)==270
 assert rows==normalized(oldrows),'Only reviewed own-repo and old-site URL substitutions permitted'
 assert sum(r['priority']>0 for r in rows)==20
 assert (ROOT/'data/summary.json').read_bytes()==(legacy/'data/summary.json').read_bytes()
 assert (ROOT/'data/collection-history.json').read_bytes()==(legacy/'data/collection-history.json').read_bytes()
 for row in rows:
  assert sha((ROOT/row['specimen']).read_bytes())==sha((legacy/row['specimen']).read_bytes()),row['id']
 assert not (ROOT/'CNAME').exists()
 workflow=(ROOT/'.github/workflows/cloudflare-pages.yml').read_text()
 assert "github.ref == 'refs/heads/main' && (github.repository == 'legendtired/cn-bitmap' || github.repository == 'legendtired/chinese-bitmap-specimens')" in workflow
 assert '--project-name=resmx-fonts --branch=main' in workflow
 assert '（原仓库名 `chinese-bitmap-specimens`）' in (ROOT/'README.md').read_text()
 live=[ROOT/'index.html',ROOT/'data/catalog.json',ROOT/'data/catalog.js',ROOT/'sitemap.xml',ROOT/'scripts/generate_static.py',*(ROOT/'fonts').glob('*.html')]
 for f in live:
  s=f.read_text()
  assert OLD_REPO not in s and OLD_SITE not in s and 'io.resmx.com' not in s,f
 for id in ['psa_c_screen_12','psa_c_screen_14']:
  assert REPO+'/issues' in (ROOT/'fonts'/f'{id}.html').read_text()
 # A fresh build is separately requested by workflow. Check current entry-point
 # navigation, canonicals, generated asset URLs, content hashes and behavior.
 for name in ['navigation','seo','assets','public_links','workspace','controls','html','mobile-header']:
  subprocess.run([sys.executable,str(ROOT/'tests'/f'{name}.test.py')],cwd=ROOT,check=True)
 # Current asset-version tests; the historical builder test runs unchanged below.
 methods=['test_checked_in_versions_match_actual_bytes_and_file_paths','test_two_builds_are_byte_identical','test_each_changed_asset_updates_only_its_own_version','test_missing_or_duplicate_reference_fails_without_writing_outputs','test_existing_versions_are_upgraded_without_other_html_changes','test_unversioned_sources_are_upgraded']
 subprocess.run([sys.executable,str(ROOT/'tests/asset-versioning.test.py'),*('AssetVersioning.'+name for name in methods)],cwd=ROOT,check=True)
 for name in ['filters','priority','state','curation','recent-sort']:
  subprocess.run(['node',f'tests/{name}.test.cjs'],cwd=ROOT,check=True)
 print('Renamed current site: exact URLs-only metadata, all 270 PNGs unchanged, 20 recommendations and current navigation/SEO/logic verified.',flush=True)

def main():
 with tempfile.TemporaryDirectory(prefix='cn-bitmap-legacy-audit-') as t:
  legacy=Path(t)
  legacy_projection(legacy)
  current_checks(legacy)
  # The original workspace entry point runs all pre-rename historical tests
  # (including snapshot audits) against exact original bytes.
  subprocess.run([sys.executable,str(legacy/'scripts/workspace.py'),'check'],cwd=legacy,check=True)
 print('Repository rename and all unchanged historical snapshots verified.',flush=True)
if __name__=='__main__':main()
