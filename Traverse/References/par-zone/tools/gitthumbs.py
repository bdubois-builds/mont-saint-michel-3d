import json,os
from PIL import Image
R='/workspace/msm-refs-par-zone';O=R+'/_gitthumbs';os.makedirs(O,exist_ok=True)
items=json.load(open(R+'/tools/items.json'))
seen={}
MAXPX=800
for it in items:
    if it['src_kind'] not in('commons','panoramax'): continue
    n=os.path.basename(it['libpath'])
    if n in seen: continue
    seen[n]=1
    f=O+'/'+n
    if os.path.exists(f): continue
    try:
        im=Image.open(it['origin']);im.draft('RGB',(MAXPX*2,MAXPX*2));im=im.convert('RGB');im.thumbnail((MAXPX,MAXPX));im.save(f,quality=62,optimize=True)
    except Exception as e: print('ERR',n,e)
tot=sum(os.path.getsize(O+'/'+n) for n in seen if os.path.exists(O+'/'+n))
print(len(seen),'images',round(tot/1e6,1),'Mo')
