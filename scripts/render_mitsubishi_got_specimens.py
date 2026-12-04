#!/usr/bin/env python3
"""Render only the three approved fixed GOT1000 samples from a matching local source."""
import argparse,gzip,hashlib,struct,zipfile
from pathlib import Path
from PIL import Image
SIMPLIFIED='视野无限广，窗外有蓝天。'
TRADITIONAL='視野無限廣，窗外有藍天。'
ASCII='0123456789 AaBb GgMm !?:+-.'
FORMS={
 'mitsubishi_got1000_unicode_gothic_12':('G1F12SLG',12,'d386e6d09b20a6678e955443d94689ad2e7ac6390664eb26275f6ffca00fda84'),
 'mitsubishi_got1000_unicode_gothic_16':('G1F16SLG',16,'3857bb8523506e4e1e6dbcd97def0c60fbc7fcb155265bed76a27a6ac969cb1f'),
 'mitsubishi_got1000_unicode_mincho_16':('G1F16SLM',16,'19619d1a65b5d447c821899834285b2a9deb3eb8f49fb8d2180fe10630953e71'),
}
SIZE=1442464
BASE=0x42020
def sha(data):return hashlib.sha256(data).hexdigest()
def read_source(archive,ident):
 name,_,expected=FORMS[ident]
 with zipfile.ZipFile(archive) as z:
  suffix='/'+name+'.FON'
  matches=[p for p in z.namelist() if p.upper().endswith(suffix)]
  if not matches:raise ValueError('Matching FON member absent: '+name)
  for p in matches:
   info=z.getinfo(p)
   if info.file_size>SIZE:continue
   with z.open(info) as member, gzip.GzipFile(fileobj=member) as src:
    raw=src.read(SIZE+1)
   if len(raw)==SIZE and sha(raw)==expected:return raw
 raise ValueError('Source decoded size/SHA256 mismatch: '+name)
def render(archive,ident):
 _,h,_=FORMS[ident];raw=read_source(archive,ident)
 table=struct.unpack_from('<65536I',raw,32)
 # Only fixed, present specimen characters, not an arbitrary font export.
 image=Image.new('RGBA',(max(len(SIMPLIFIED)*h,len(TRADITIONAL)*h,len(ASCII)*h//2),h*3+4),(0,0,0,0))
 px=image.load()
 for i,(line,w) in enumerate(((SIMPLIFIED,h),(TRADITIONAL,h),(ASCII,h//2))):
  stride=1 if i==2 else 2
  for j,ch in enumerate(line):
   offset=table[ord(ch)]
   assert offset>32 or ch==' ',ch
   bitmap=raw[BASE+offset:BASE+offset+stride*16]
   assert len(bitmap)==stride*16
   assert not any(bitmap[h*stride:]),ch
   assert ch==' ' or any(bitmap),ch
   for y in range(h):
    bits=int.from_bytes(bitmap[y*stride:(y+1)*stride],'big')
    assert bits&((1<<(stride*8-w))-1)==0,ch
    for x in range(w):
     if bits&(1<<(stride*8-1-x)):px[j*w+x,i*(h+2)+y]=(28,31,33,255)
 return image
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output-directory',type=Path,required=True);a=p.parse_args()
 a.output_directory.mkdir(parents=True,exist_ok=True)
 for ident in FORMS:render(a.archive,ident).save(a.output_directory/(ident+'.png'))
if __name__=='__main__':main()
