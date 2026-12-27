exec(open('casino.py').read().split('keys=')[0].replace('Poker01','Poker02'))
import zipfile
data={}
def put(b,o,i):struct.pack_into('<I',b,o,i)
def append(l,s):
 l.extend(bytes(-len(l)%16));o=len(l);l.extend(s);return o
for name,tex,o in [('common_font','common_font',32),('drone_font','drone_font',32),('zombie_shooter_font','zombie_shooter',3920)]:
 keys=['en/font/'+name+'.bin','en/texlist/'+tex+'.bin','en/texture/'+name+'.dds']
 f,l,d=[bytearray(a.read(k)) for k in keys]
 oldf=f[:];u=lambda x:struct.unpack_from('<I',l,x)[0]
 W,H,p=read_rgba_png(name+'-new.png')
 w,h,orig=decode(d)
 assert W==w and H in [h,h*2] and len(d)==128+w*h
 d.extend(bytes((H-h)*w));put(d,12,H);put(d,20,W*H)
 count=u(o);ptr=[u(u(o+28)+4*i) for i in range(count)]
 assert [u(u(o+48)+4*i) for i in range(count)]==list(range(count))
 for pos in ptr:
  x,y,r,b=struct.unpack_from('<4f',l,pos);struct.pack_into('<4f',l,pos,x,y*h/H,r,b*h/H)
 mapping={}
 for line in Path(name+'.txt').read_text(encoding='utf-8-sig').splitlines():
  c,*z=line.split();x,y,width,height=map(int,z)
  mapping[c.lower()]=len(ptr)
  ptr.append(append(l,struct.pack('<4f',x/W,y/H,(x+width)/W,(y+height)/H)+l[ptr[1]+16:ptr[1]+32]))
 assert len(mapping)==33
 for code,ru in rufont.ENCODED_TO_CYR.items():
  j=128+16*ord(code);f[j:j+16]=oldf[1168:1184];put(f,j+8,mapping[ru])
 N=len(ptr);put(l,o,N)
 put(l,o+20,append(l,((1<<N)-2).to_bytes((N+7)//8,'little')))
 put(l,o+28,append(l,struct.pack('<%dI'%N,*ptr)))
 put(l,o+48,append(l,struct.pack('<%dI'%N,*range(N))))
 l.extend(bytes(-len(l)%16))
 for y in range(0,H,4):
  for x in range(0,W,4):
   px=[p[i:i+4] for yy in range(y,y+4) for i in range((yy*W+x)*4,(yy*W+x+4)*4,4)]
   if any(v[3] for v in px):
    j=128+y*W+4*x
    if y<h:assert not any(orig[(yy*W+xx)*4+3] for yy in range(y,y+4) for xx in range(x,x+4))
    d[j:j+16]=block(px)
 pix=decode(d)[2]
 for i in range(256):
  j=128+i*16
  if chr(i) not in rufont.ENCODED_TO_CYR:assert f[j:j+16]==oldf[j:j+16]
  else:
   idx=struct.unpack_from('<I',f,j+8)[0];assert idx==mapping[rufont.ENCODED_TO_CYR[chr(i)]]
   pos=u(u(o+28)+idx*4);x,y,r,b=[round(v*m) for v,m in zip(struct.unpack_from('<4f',l,pos),(W,H,W,H))]
   assert any(pix[(t*W+s)*4+3]>180 for t in range(y,b) for s in range(x,r))
 data.update(zip(keys,map(bytes,(f,l,d))))
 print(name,N,flush=True)
dst=Path('Fonts03/data/ui.judge.en.par')
dst.parent.mkdir(parents=True,exist_ok=True)
arc,_=build_par(a,{k:sllz_compress_v1(v,endian=a.endian) if a.entries[k].compressed else v for k,v in data.items()},{k:len(v) for k,v in data.items()})
dst.write_bytes(arc)
print(verify_par(a,str(dst),data),flush=True)
with zipfile.ZipFile('Judgment-Fonts03.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for k in ['ui.judge.en.par','db.judge.en.par','font.judge/en/meta_ot_cond_book.dds']:z.write(dst if k==dst.name else src/k,'data/'+k)
with zipfile.ZipFile('Judgment-Fonts03.zip') as z:assert z.testzip() is None
print('OK')
