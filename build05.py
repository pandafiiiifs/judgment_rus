from scan05 import *
import ispc_texcomp as bc
data={}
out=Path('Mini05/data');out.mkdir(parents=True,exist_ok=True)
for i,k in enumerate(ls):
 path=Path(f'refs05/ru{i}.png')
 if not path.exists():continue
 orig=a.read(k);w,h,p=read_rgba_png(path)
 fmt=orig[84:88];off=148 if fmt==b'DX10' else 128
 if fmt==bytes(4):
  p[0::4],p[2::4]=p[2::4],p[0::4];blob=bytes(p)
 else:
  surf=bc.RGBASurface(bytes(p),w,h)
  if fmt==b'DX10':blob=bc.compress_blocks_bc7(surf,bc.BC7EncSettings.from_profile('alpha_basic'))
  elif fmt==b'DXT5':blob=bc.compress_blocks_bc3(surf)
  elif fmt==b'DXT1':blob=bc.compress_blocks_bc1(surf)[:w*h//2]
  else:raise ValueError(k)
  if i not in (119,120,121):
   raw=Image.open(io.BytesIO(orig)).convert('RGBA').tobytes()
   step=8 if fmt==b'DXT1' else 16
   tmp=bytearray(orig[off:])
   for y in range(0,h,4):
    for x in range(0,w,4):
     pos=(y*w+x)*4
     if any(raw[q:q+16]!=p[q:q+16] for q in range(pos,pos+16*w,4*w)):
      j=(y*w//16+x//4)*step;tmp[j:j+step]=blob[j:j+step]
   blob=bytes(tmp)
 d=orig[:off]+blob
 assert len(d)==len(orig) and d!=orig,k
 im=Image.open(io.BytesIO(d));im.load();assert im.size==(w,h)
 im.save(f'refs05/check{i}.png')
 data[k]=d
print(len(data),flush=True)
blobs={}
for k,v in data.items():
 blobs[k]=sllz_compress_v1(v,endian=a.endian) if a.entries[k].compressed else v
 if len(blobs)%10==0:print(len(blobs),flush=True)
arc,_=build_par(a,blobs,{k:len(v) for k,v in data.items()})
dst=out/'ui.judge.en.par';dst.write_bytes(arc)
print(verify_par(a,str(dst),data),flush=True)
with zipfile.ZipFile('Judgment-Mini05.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for k in ['ui.judge.en.par','db.judge.en.par','font.judge/en/meta_ot_cond_book.dds']:z.write(dst if k==dst.name else src/k,'data/'+k)
with zipfile.ZipFile('Judgment-Mini05.zip') as z:assert z.testzip() is None
print('OK')
