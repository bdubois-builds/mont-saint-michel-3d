"""Mesure indépendante sur un cadre large de la baie, avec occultation par le contrefort."""
from pathlib import Path
import json,hashlib,time
from prises import *
import cv2 as cv
cv.setNumThreads(2)
d=Path('final')
e=Path('verre')
e.mkdir(exist_ok=True)
for _ in range(360):
    try:
        if len(json.loads((d/'temps.json').read_text()))==60:break
    except (FileNotFoundError,json.JSONDecodeError):pass
    time.sleep(3)
else:raise TimeoutError(d)
pts=[]
for i in range(121,181):
    im=cv.imread(str(d/f'image_{i:04d}.png'))
    x,y,z=proj(cadre(i),(14.474,-4.933,100.039),1536,864)
    a,b=int(round(x)),int(round(y))
    crop=im[b-68:b+112,a-64:a+64]
    y0=cv.transform(crop.astype(np.float32),np.float32([[.0722,.7152,.2126]]))
    pts.append([i,a,b,*[round(float(v),4)for v in (y0.mean(),y0.std(),np.percentile(y0,5),np.percentile(y0,95))]])
p=e/'Baie.json'
p.write_text(json.dumps(dict(centre=[14.474,-4.933,100.039],offset=[-64,-68,64,112],colonnes=['image','x','y','moyenne','ecart_type','p05','p95'],valeurs=pts),indent=1))
manifest=f'{hashlib.sha256(p.read_bytes()).hexdigest()} {p.stat().st_size} {p.name}\n'
(e/'liste.txt').write_text(manifest)
print(manifest)
