"""Mesure indépendante sur l'intérieur d'une baie, dans la partie restant visible pendant le passage du contrefort."""
from pathlib import Path
import json,hashlib,time
from prises import *
import cv2 as cv
cv.setNumThreads(2)
d=Path('final')
e=Path('losange')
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
    # Décalages relevés sur les images aux deux extrémités de la passe et pendant le défilement.
    # Conserver la bande de verre visible à gauche du contrefort.
    correction=np.interp(x,[667,690,723,770,829,873],[41,42,45,60,75,80])
    a,b=int(round(x-correction)),int(round(y))
    crop=im[b-26:b+70,a-10:a+10]
    y0=cv.transform(crop.astype(np.float32),np.float32([[.0722,.7152,.2126]]))
    pts.append([i,a,b,*[round(float(v),4)for v in (y0.mean(),y0.std(),np.percentile(y0,5),np.percentile(y0,95))]])
p=e/'Verre.json'
p.write_text(json.dumps(dict(centre=[14.474,-4.933,100.039],offset=[-10,-26,10,70],colonnes=['image','x','y','moyenne','ecart_type','p05','p95'],valeurs=pts),indent=1))
manifest=f'{hashlib.sha256(p.read_bytes()).hexdigest()} {p.stat().st_size} {p.name}\n'
(e/'liste.txt').write_text(manifest)
print(manifest)
