from scan04 import *
ids=[6,7,8,117,149,156,159,176,179,183,184,212,213,215,219,220,221,223,226,228,229,230,232,233,234,235,238,254,255,256,257,401,407,431,467,474,529,530,532]
for i in ids:
 d=a.read(ks[i]);Path(f'a{i}.dds').write_bytes(d)
 im=Image.open(io.BytesIO(d)).convert('RGBA');im.save(f'a{i}.png')
 if i in (212,219,226):print(i,d[88:108].hex(),d[128:132].hex())
for j in range(0,len(ids),12):
 sh=Image.new('RGB',(1200,1000),'#333344');g=ImageDraw.Draw(sh)
 for h,i in enumerate(ids[j:j+12]):
  im=Image.open(f'a{i}.png');x=h%3*400;y=h//3*250;im=im.resize((398,230));sh.paste(im,(x,y+18),im);g.text((x,y),str(i),'yellow')
  for m in range(1,10):g.text((x+m*40,y),str(m),'white');g.point((x+m*40,y+18),'red')
 sh.save(f's{j+10}.jpg',quality=95)
