exec(open('pack_poker.py').read().split('a=ParArchive')[0])
import io,re,struct
sys.path.insert(0,'lib04')
from PIL import Image,ImageDraw,ImageFont
a=ParArchive('Fonts03/data/ui.judge.en.par')
ks=[k for k in a.entries if k.endswith('.dds') and re.search(r'(mg_|darts|zombie|zmb_|sugoroku|drone|shogi|blackjack|hanafuda|batting|mahjong|caba_|bet_|ufo_|kabu|poker|casino)',k)]
if __name__=='__main__':
 Path('list04.txt').write_text('\n'.join(f'{i} {k}' for i,k in enumerate(ks)))
 for i,k in enumerate(ks):
  if i%100==0:sheet=Image.new('RGB',(1400,900),'#303541');g=ImageDraw.Draw(sheet)
  x=i%10*140;y=i%100//10*90
  try:
   im=Image.open(io.BytesIO(a.read(k))).convert('RGBA');im.thumbnail((138,73));sheet.paste(im,(x,y+15),im)
  except Exception as e:print(i,e)
  g.text((x,y),str(i),'yellow')
  if i%100==99 or i==len(ks)-1:sheet.save('s%d.jpg'%(i//100),quality=92);print(i,flush=True)
