from approved_idec import before_idec_rows,before_idec_bytes,MANIFEST as IDEC
import json,unittest
from PIL import Image
from approved_cipherlab import ROOT as R,MANIFEST as M,IDS,sha,digest,before_cipherlab_rows,before_cipherlab_bytes
class CipherLab(unittest.TestCase):
 def test_reviewed_single(self):
  rows=before_idec_rows(json.loads((R/'data/catalog.json').read_text()));old=before_cipherlab_rows(rows)
  self.assertEqual(IDS,['cipherlab_8600_24']);self.assertEqual(len(rows),269);self.assertEqual(len(old),268)
  self.assertEqual(digest(old),M['baseRowsSha256'])
  self.assertEqual(sum(r['priority']>0 for r in rows),20)
  for p,h in M['baseFilesSha256'].items():self.assertEqual(sha(before_cipherlab_bytes(p)),h,p)
  for p,h in M['newFileHashes'].items():self.assertEqual(sha(before_idec_bytes(p)),h,p)
  actual={str(p.relative_to(R)) for p in R.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}
  self.assertEqual(actual-set(IDEC['newPaths']),set(M['baseFilesSha256'])|set(M['newPaths']))
  row=rows[-1];self.assertEqual(row['text'],'视野无限广，窗外有蓝天。');self.assertEqual(row['nativeEvidence']['gb2312Han'],6763);self.assertEqual(row['asciiOrigin'],'fullwidth-native');self.assertEqual(row['priority'],0)
  im=Image.open(R/row['specimen']);self.assertEqual(im.size,(max(len(row['text'])*24,len(row['asciiText'])*24),50));self.assertEqual(len(set(im.getdata())),2)
  for y0,text in [(0,row['text']),(26,row['asciiText'])]:
   for i,c in enumerate(text):
    if c not in '　 ':self.assertTrue(im.crop((i*24,y0,(i+1)*24,y0+24)).getbbox(),c)
if __name__=='__main__':unittest.main()
