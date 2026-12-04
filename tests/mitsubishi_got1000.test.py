"""Verify native fixed GOT1000 specimen and optional exact local-source recreation."""
from pathlib import Path
from PIL import Image
import os,json,sys,unittest,hashlib,struct
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from render_mitsubishi_got_specimens import FORMS,SIMPLIFIED,TRADITIONAL,ASCII,render,read_source
class GOT1000(unittest.TestCase):
 def test_current_specimens(self):
  rows=json.loads((ROOT/'data/catalog.json').read_text())[-3:]
  self.assertEqual([r['id'] for r in rows],list(FORMS))
  for row,(id,(_,h,expected)) in zip(rows,FORMS.items()):
   self.assertEqual(row['width'],h);self.assertEqual(row['height'],h)
   self.assertEqual(row['text'],SIMPLIFIED+'\n'+TRADITIONAL)
   self.assertEqual(row['asciiText'],ASCII);self.assertEqual(row['asciiOrigin'],'native')
   self.assertEqual(row['missing'],[]);self.assertEqual(row['hanMissing'],[]);self.assertEqual(row['asciiMissing'],[])
   self.assertEqual(row['scripts'],['简体','繁体']);self.assertEqual(row['priority'],0)
   ev=row['nativeEvidence'];self.assertEqual(ev['mappedUnicode'],36758);self.assertEqual(ev['nonblankGlyphs'],36721);self.assertEqual(ev['blankGlyphs'],37)
   self.assertEqual(ev['basicHan'],20902);self.assertEqual(ev['gb2312Han'],6763);self.assertEqual(ev['nativeAscii'],95)
   self.assertEqual(ev['sourceSha256'],expected)
   p=ROOT/row['specimen'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),row['specimenSha256'])
   im=Image.open(p).convert('RGBA');self.assertEqual(im.size,(len(ASCII)*h//2,h*3+4));a=im.getchannel('A');self.assertEqual(set(a.tobytes()),{0,255})
   for i,(line,w) in enumerate(((SIMPLIFIED,h),(TRADITIONAL,h),(ASCII,h//2))):
    for j,c in enumerate(line):
     self.assertEqual(bool(a.crop((j*w,i*(h+2),(j+1)*w,i*(h+2)+h)).getbbox()),c!=' ',(row['id'],c))
    if i<2:self.assertIsNone(a.crop((0,i*(h+2)+h,im.width,i*(h+2)+h+2)).getbbox())
 @unittest.skipUnless(os.environ.get('MITSUBISHI_GOT1000_ARCHIVE'),'Private local exact archive not supplied; fixed PNG and metadata checks still run.')
 def test_exact_source_pixels_and_coverage(self):
  archive=Path(os.environ['MITSUBISHI_GOT1000_ARCHIVE'])
  for ident,(_,h,_) in FORMS.items():
   raw=read_source(archive,ident);table=struct.unpack_from('<65536I',raw,32)
   distinct=sorted({v for v in table if v});span={v:k-v for v,k in zip(distinct,distinct[1:]+[len(raw)-0x42020])}
   visible=blank=han=ascii=0
   for cp,v in enumerate(table):
    if cp!=32 and v<=32:continue
    stride=1 if cp==32 or span[v]!=32 else 2
    stored=raw[0x42020+v:0x42020+v+stride*16]
    self.assertEqual(len(stored),stride*16)
    self.assertFalse(any(stored[h*stride:]))
    if any(stored):visible+=1
    else:blank+=1
    if 0x4e00<=cp<=0x9fa5:self.assertTrue(any(stored));han+=1
    if 32<=cp<=126:ascii+=1
   self.assertEqual((visible,blank,han,ascii),(36721,37,20902,95))
   expected=Image.open(ROOT/'assets/specimens'/f'{ident}.png').convert('RGBA')
   self.assertEqual(render(archive,ident).tobytes(),expected.tobytes())
if __name__=='__main__':unittest.main()
