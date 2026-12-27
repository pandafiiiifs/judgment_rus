import sys,zipfile,collections
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'tools'))
from build_ui_screen import *
from encode_dxt5 import block,read_rgba_png
from preview_dxt5 import decode,write_png
src=root/'build-screen-all01/data'
a=ParArchive(src/'ui.judge.en.par')
Path('inventory.txt').write_text('\n'.join(k for k in a.entries if '/mg_' in k or 'poker' in k))
out=Path('Poker01/data')
out.mkdir(parents=True,exist_ok=True)
data={}
for n in (2,4,7):
 k=f'en/texture/mg_poker_0{n}.dds'
 old=a.read(k); b=bytearray(old);w,h,p=read_rgba_png(f'font{n}.png')
 assert len(b)==128+w*h
 for y in range(0,h,4):
  for x in range(0,w,4):
   if n==2 and not (548<=x<784 and y<112 or 188<=x<700 and y>=172):continue
   j=128+y*w+x*4
   px=[p[i:i+4] for yy in range(y,y+4) for i in range((yy*w+x)*4,(yy*w+x+4)*4,4)]
   b[j:j+16]=block(px) if any(v[3] for v in px) else bytes(16)
 data[k]=bytes(b)
 write_png(Path(f'test{n}.png'),*decode(b))
 print(k,flush=True)
arc,_=build_par(a,{k:sllz_compress_v1(v,endian=a.endian) for k,v in data.items()},{k:len(v) for k,v in data.items()})
dst=out/'ui.judge.en.par'
dst.write_bytes(arc)
print(verify_par(a,str(dst),data),flush=True)
with zipfile.ZipFile('Judgment-Poker01.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for k in ['ui.judge.en.par','db.judge.en.par','font.judge/en/meta_ot_cond_book.dds']:z.write(dst if k==dst.name else src/k,'data/'+k)
with zipfile.ZipFile('Judgment-Poker01.zip') as z:assert z.testzip() is None
print('OK')
