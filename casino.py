exec(open('pack_poker.py').read().split('a=ParArchive')[0])
import struct,rufont
a=ParArchive('Poker01/data/ui.judge.en.par')
keys=['en/'+t+'/casino_font.'+ext for t,ext in [('font','bin'),('texlist','bin'),('texture','dds')]]
f,l,d=[bytearray(a.read(k)) for k in keys]
orig=decode(d)[2]
p=read_rgba_png('glyphs.png')[2]
slots=[*range(1,27),80,81,82,83,84,91,54]
rows=Path('glyphs.txt').read_text(encoding='utf-8-sig').splitlines()
assert len(rows)==33
for slot,line in zip(slots,rows):
 c,x,y,w=line.split();x,y,w=map(int,(x,y,w))
 pos=struct.unpack_from('<I',l,3080+slot*4)[0]
 struct.pack_into('<4f',l,pos,x/512,y/512,(x+w)/512,(y+56)/512)
 for code,ru in rufont.ENCODED_TO_CYR.items():
  if ru.upper()==c:struct.pack_into('<4I',f,128+16*ord(code),259,1,slot,0)
 for j in range(y,y+56,4):
  for i in range(x,x+32,4):
   off=128+j*512+i*4
   px=[p[h:h+4] for yy in range(j,j+4) for h in range((yy*512+i)*4,(yy*512+i+4)*4,4)]
   if any(v[3] for v in px):d[off:off+16]=block(px)
pix=decode(d)[2]
assert all(not v or pix[i]==v for i,v in enumerate(orig) if i%4==3)
for code,ru in rufont.ENCODED_TO_CYR.items():
 slot=f[136+16*ord(code)]
 assert rows[slots.index(slot)][0]==ru.upper()
out=bytearray(512*224*4)
for j,s in enumerate(['фишки ставка','общая ставка','колл чек фолд рейз','раунд структура']):
 x=0
 for c in rufont.encode(s):
  slot=f[136+16*ord(c)]
  pos=struct.unpack_from('<I',l,3080+slot*4)[0]
  u,v,r,h=[round(z*512) for z in struct.unpack_from('<4f',l,pos)]
  if c!=' ':assert any(pix[((v+t)*512+u)*4+3:((v+t)*512+r)*4:4].count(255) for t in range(56))
  for t in range(56):
   q=((j*56+t)*512+x)*4
   out[q:q+(r-u)*4]=pix[((v+t)*512+u)*4:((v+t)*512+r)*4]
  x+=r-u
write_png(Path('preview02.png'),512,224,out)
data=dict(zip(keys,map(bytes,(f,l,d))))
dst=Path('Poker02/data/ui.judge.en.par')
dst.parent.mkdir(parents=True,exist_ok=True)
exec(open('pack_poker.py').read().split("print(k,flush=True)")[1].replace("dst=out/'ui.judge.en.par'","").replace('Judgment-Poker01','Judgment-Poker02'))
