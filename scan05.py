from scan04 import *
a=ParArchive('Mini04/data/ui.judge.en.par')
ls=[k for k in a.entries if k.startswith(('en/texture/help_','en/texture/tutorial_'))]+[ks[i] for i in [237,258,476,477,482,530,177,461,515,514]]
if __name__=='__main__':
 Path('refs05').mkdir(exist_ok=True)
 for i,k in enumerate(ls):
  if i%40==0:sh=Image.new('RGB',(1400,8*166),'#374356');g=ImageDraw.Draw(sh)
  im=Image.open(io.BytesIO(a.read(k))).convert('RGBA');im.save(f'refs05/{i}.png')
  x=i%5*280;y=i%40//5*166;im.thumbnail((278,150));sh.paste(im,(x,y+15),im);g.text((x,y),str(i)+' '+Path(k).stem,'yellow')
  if i%40==39 or i==len(ls)-1:sh.save(f'refs05/page{i//40}.jpg',quality=92)
