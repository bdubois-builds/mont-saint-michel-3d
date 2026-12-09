# make_previews.py : aperçus JPG 800 px max, qualité 75, dans previews/<dossier>/ (reprend là où il s'est arrêté)
import json, os
from PIL import Image
R='/workspace/msm-references/'
m=json.load(open(R+'manifest.json'))
n=0
for r in m:
    src=R+r['filename']; dst=R+'previews/'+r['filename'][len('images/'):]
    if os.path.exists(dst): continue
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    im=Image.open(src); im.draft('RGB',(800,800)); im=im.convert('RGB'); im.thumbnail((800,800),Image.LANCZOS)
    im.save(dst+'.tmp',format='JPEG',quality=75,optimize=True,progressive=True); os.replace(dst+'.tmp',dst)
    n+=1
    if n%100==0: print(n,flush=True)
print('DONE',n,flush=True)
