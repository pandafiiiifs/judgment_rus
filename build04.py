from scan04 import *
import ispc_texcomp as bc
groups=collections.defaultdict(list)
for row in Path('labels04.txt').read_text(encoding='utf-8-sig').splitlines():
 i,x,y,r,b,c,t=row.split(' ',6);groups[int(i)].append((int(x),int(y),int(r),int(b)))
data={}
print(len(groups),sum(map(len,groups.values())))
for j,(i,rects) in enumerate(groups.items()):
 orig=Path(f'a{i}.dds').read_bytes();d=bytearray(orig)
 w,h,p=read_rgba_png(f'ru{i}.png');raw=bytearray(Image.open(f'a{i}.png').convert('RGBA').tobytes())
 blocks=set()
 for x,y,r,b in rects:
  x,r=round(x*w/398),round(r*w/398);y,b=round(y*h/230),round(b*h/230)
  for yy in range(y,b):
   start=(yy*w+x)*4;end=(yy*w+r)*4;raw[start:end]=p[start:end]
  blocks.update((yy*w//4+xx) for yy in range(y//4,(b+3)//4) for xx in range(x//4,(r+3)//4))
 if i in (219,226):
  assert len(d)==128+w*h*4
  raw[0::4],raw[2::4]=raw[2::4],raw[0::4];d[128:]=raw
 else:
  off=148 if i==212 else 128
  assert len(d)>=off+w*h
  surf=bc.RGBASurface(bytes(raw),w,h)
  blob=bc.compress_blocks_bc7(surf,bc.BC7EncSettings.from_profile('alpha_basic')) if i==212 else bc.compress_blocks_bc3(surf)
  for q in blocks:d[off+16*q:off+16*q+16]=blob[16*q:16*q+16]
 assert len(d)==len(orig) and d!=orig
 data[ks[i]]=bytes(d)
 if j%12==0:sh=Image.new('RGB',(1080,800),'#343645');g=ImageDraw.Draw(sh)
 im=Image.open(io.BytesIO(d)).convert('RGBA').resize((356,180));x=j%3*360;y=j%12//3*200;sh.paste(im,(x,y+18),im);g.text((x,y),str(i),'yellow')
 sh.save(f's{60+j//12}.jpg',quality=95)
if 'build' in sys.argv:
 dst=Path('Mini04/data/ui.judge.en.par')
 dst.parent.mkdir(parents=True,exist_ok=True)
 blobs={}
 for k,v in data.items():
  blobs[k]=sllz_compress_v1(v,endian=a.endian) if a.entries[k].compressed else v
  print(k,flush=True)
 arc,_=build_par(a,blobs,{k:len(v) for k,v in data.items()})
 dst.write_bytes(arc)
 print(verify_par(a,str(dst),data),flush=True)
 with zipfile.ZipFile('Judgment-Mini04.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for k in ['ui.judge.en.par','db.judge.en.par','font.judge/en/meta_ot_cond_book.dds']:z.write(dst if k==dst.name else src/k,'data/'+k)
 with zipfile.ZipFile('Judgment-Mini04.zip') as z:assert z.testzip() is None
 print('OK')
