"""Tirages des deux vues témoins de la V35 à cadrages identiques. Aucune correction colorimétrique."""
from pathlib import Path
from PIL import Image
import numpy as np,OpenEXR,hashlib,json
d=Path('temoins')
e=Path('avant')
e.mkdir(exist_ok=True)
reg=json.loads((d/'reglages.json').read_text())
assert json.loads((d/'reprises.json').read_text())=={} and reg['echantillons']==24 and reg['arbre']
assert [x[0] for x in json.loads((d/'temps.json').read_text())]==[30,210]
fichiers=[]
for n,i in [(1,30),(4,210)]:
    p=e/f'Avant-{n:02d}.jpg'
    Image.open(d/f'image_{i:04d}.png').save(p,quality=95,subsampling=0)
    a=OpenEXR.File(str(d/f'matiere_{i:04d}.exr')).channels()['RGB'].pixels.astype(np.float32)
    a=np.clip(a,0,1)
    albedo=np.uint8(np.round(255*np.where(a<.0031308,12.92*a,1.055*a**(1/2.4)-.055)))
    b=e/f'Matiere-{n:02d}.jpg'
    Image.fromarray(albedo).save(b,quality=94,subsampling=0)
    fichiers.extend([p,b])
def empreinte(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest=''.join(f'{empreinte(p)} {p.stat().st_size} {p.name}\n'for p in fichiers)
print(manifest)
(e/'liste.txt').write_text(manifest)
