
import sys, json, math
from PIL import Image, ImageDraw, ImageFont
def sheet(items, out, cols=6, tw=320, title=None):
    # items: list of (path,label)
    th=int(tw*0.68); rows=math.ceil(len(items)/cols); top=40 if title else 0
    S=Image.new('RGB',(cols*tw,rows*(th+18)+top),(20,20,20)); d=ImageDraw.Draw(S)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
    except: f=F=ImageFont.load_default()
    if title: d.text((8,8),title,fill=(255,255,255),font=F)
    for n,(p,l) in enumerate(items):
        im=Image.open(p).convert('RGB'); im.thumbnail((tw-4,th-4))
        x=(n%cols)*tw; y=top+(n//cols)*(th+18)
        S.paste(im,(x+(tw-im.width)//2,y+(th-im.height)//2)); d.text((x+3,y+th),str(l)[:44],fill=(230,230,120),font=f)
    S.save(out,'JPEG',quality=82)
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]))
    sheet([tuple(x) for x in spec['items']], spec['out'], spec.get('cols',6), spec.get('tw',320), spec.get('title'))
