
# cand_sheet.py render.jpg out.jpg "slug|sub regex" [max]  -> planche : rendu + photos candidates numérotées
import sys, json, re
from PIL import Image, ImageDraw
R='/workspace/msm-references/'
rend, out, pat = sys.argv[1], sys.argv[2], re.compile(sys.argv[3], re.I)
mx=int(sys.argv[4]) if len(sys.argv)>4 else 15
recs=[r for r in json.load(open(R+'manifest.json')) if pat.search(r['location_slug']+'|'+r['sub_location'])]
recs.sort(key=lambda r: (not r['gps'], r['filename']))
recs=recs[:mx]
tw,th=256,170
cols=4; rows=(len(recs)+cols-1)//cols+2
S=Image.new('RGB',(cols*tw, rows*th),(20,20,20)); d=ImageDraw.Draw(S)
im=Image.open(rend); im.thumbnail((tw*2,th*2)); S.paste(im,(0,0)); d.text((4,4),'RENDU',fill=(255,80,80))
for i,r in enumerate(recs):
    im=Image.open(R+r['filename']); im.draft('RGB',(tw*2,th*2)); im=im.convert('RGB'); im.thumbnail((tw-4,th-14))
    x=(i%cols)*tw; y=(2+i//cols)*th; S.paste(im,(x+2,y+2))
    d.text((x+3,y+th-12),'%d %s%s'%(i,r['filename'].split('_')[-1],' G' if r['gps'] else ''),fill=(255,255,0))
S.save(out,quality=80)
json.dump([r['filename'] for r in recs],open(out+'.json','w'))
