
# make_pairs.py pairs.json -> benchmark/pairs/<id>.jpg  (photo | rendu Workbench, hauteur 540 px)
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
B='/workspace/msm-references/benchmark/'; R='/workspace/msm-references/'
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except Exception: F=ImageFont.load_default()
H=540
for p in json.load(open(sys.argv[1])):
    out=B+'pairs/'+p['id']+'.jpg'
    if os.path.exists(out) and not p.get('force'): continue
    ph=Image.open(R+p['photo']); ph.draft('RGB',(H*3,H*2)); ph=ph.convert('RGB')
    rd=Image.open(B+'renders/'+p['render']+'.jpg').convert('RGB')
    def fit(im):
        w=round(im.width*H/im.height); im=im.resize((w,H),Image.LANCZOS)
        return im if w<=960 else im.crop(((w-960)//2,0,(w-960)//2+960,H))
    a,b=fit(ph),fit(rd)
    S=Image.new('RGB',(a.width+b.width+8,H+30),(15,15,15)); S.paste(a,(0,30)); S.paste(b,(a.width+8,30))
    d=ImageDraw.Draw(S)
    d.text((6,6),'PHOTO  '+os.path.basename(p['photo']),font=F,fill=(255,230,120))
    d.text((a.width+14,6),'RENDU Workbench  '+p['render'],font=F,fill=(140,200,255))
    S.save(out,quality=82)
    print('pair',p['id'])
