
import sys, json
from PIL import Image, ImageDraw, ImageFont
spec=json.load(open(sys.argv[1]))
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
except Exception: F=ImageFont.load_default()
for t in spec:
    H=t.get('h',620); ims=[]
    for p in t['panels']:
        im=Image.open(p['f']).convert('RGB'); W,Hh=im.size
        if 'crop' in p:
            x0,y0,x1,y1=p['crop']; im=im.crop((int(x0*W),int(y0*Hh),int(x1*W),int(y1*Hh)))
        im=im.resize((round(im.width*H/im.height),H),Image.LANCZOS); ims.append((im,p['label']))
    bar=36; S=Image.new('RGB',(sum(i.width for i,_ in ims)+8*(len(ims)-1),H+bar),(18,18,18)); x=0; d=ImageDraw.Draw(S)
    for im,l in ims:
        S.paste(im,(x,bar)); d.text((x+8,6),l,fill=(240,200,90),font=F); x+=im.width+8
    S.save(t['out'],quality=90); print('OK',t['out'],S.size)
