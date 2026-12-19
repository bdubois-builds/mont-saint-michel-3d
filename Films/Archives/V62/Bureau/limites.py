"""Contre-épreuve des berges, hors du couloir central. Conserve le premier appui bas ou l'absence de support jusqu'à 12 m."""
import sys,json,bpy
from pathlib import Path as P
import numpy as np
sys.path.insert(0,str(P("Atelier").resolve()))
from reseau import axe,sonder,BANDES,enregistrer
from commun import sha
scene=P("Village/Scenes/Voirie.blend")
bpy.ops.wm.open_mainfile(filepath=str(scene.resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
liste=[];pts=[]
for r in json.load(open("Controle/reseau-apres.json"))['voies']:
    for j in (3,4):
        d=r['contacts'][BANDES[j]]
        if d.get('vide') or d.get('bas'):
            for i,p in enumerate(axe(r)[:,j]):
                pts.append(p)
                liste.append(dict(voie=r['id'],station=i,bande=BANDES[j],xyz=p.round(4).tolist()))
z,n,idx,noms=sonder(s,np.array(pts))
import reseau
reseau.BAS=12.
z2,_,id2,names=sonder(s,np.array(pts))
out=[]
for a,h,k,b,l in zip(liste,z,idx,z2,id2):
    if h<a['xyz'][2]-.36 or not np.isfinite(h):
        a.update(classe='vide' if not np.isfinite(h) else 'bas',
                 appui=names[l] if np.isfinite(b) else None,
                 distance_m=round(a['xyz'][2]-float(b),4) if np.isfinite(b) else None)
        out.append(a)
print('Limites',len(out))
enregistrer('limites',dict(scene=sha(scene),limites=out))

