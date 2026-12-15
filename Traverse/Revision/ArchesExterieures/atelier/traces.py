"""Projeter l'arête des claveaux enregistrés. Dix-huit lectures distinctes des repères de pose."""
from pathlib import Path
import json,math
import bpy
import numpy as np
from mathutils import Quaternion
import gaultier

R=Path(__file__).resolve().parents[1]
def lire(n):return json.loads((R/n).read_text())
# Mesure du bord inférieur de la face des arcs, au départ de l'ombre.
# Même détail triplé du JPEG D064 que dans calage.py.
COTES=(
    [(178,185),(235,185),(264,190),(292,202),(316,219),(334,241)],
    [(389,249),(412,219),(448,193),(513,191),(551,213),(578,245)],
    [(623,243),(644,214),(668,193),(687,180),(729,180),(754,192)],
)
def relever():
    meta=lire('avant/24-Calage.json')
    cal=lire('mesures/calage.json')
    journal=lire('mesures/operations.json')
    with bpy.data.libraries.load(str(R/journal['fichier']))as (_,chargement):
        chargement.objects=[gaultier.NOM]
    ob=chargement.objects[0]
    assert ob.name==journal['gaultier']['objet']
    # Chaque voussoir comprend cinq sections et sept arêtes de profil.
    p=np.array([ob.matrix_world@v.co for v in ob.data.vertices[:69*5*7]])
    p=p.reshape(69,5,7,3)[:,:,2,:].reshape(-1,3)
    assert -18.05<p[0][0]<-17.8 and 75.1<p[0][2]<75.3
    rotation=np.asarray(Quaternion(meta['rotation']).to_matrix())
    u=(p-np.array(meta['position']))@rotation
    x0,y0,w,h=cal['recadrage']
    proj=(u[:,:2]*[1,-1]/-u[:,2:]*meta['focale']/36*w)+[x0+w/2,y0+h/2+meta['decalage'][1]*w]
    details=[]
    for label,obs,profil in zip(('ouest','centre','est'),COTES,np.split(proj,[110,250])):
        # Les branches partent de deux naissances. Rétablir la continuité d'ouest en est.
        profil=profil[::-1] if label=="ouest" else np.concatenate([profil[:70],profil[70:][::-1]])
        q=np.array(obs)/3+[240,150]
        a=profil[:-1]
        d=profil[1:]-a
        assert np.max(np.linalg.norm(d,axis=1))<4
        v=q[:,None,:]-a
        pied=a+np.clip(np.sum(v*d,axis=2)/np.maximum(np.sum(d*d,axis=1),1.e-9),0,1)[:,:,None]*d
        j=np.linalg.norm(q[:,None,:]-pied,axis=2).argmin(axis=1)
        pied=pied[np.arange(len(j)),j]
        details.append(dict(arc=label,contour=profil.round(3).tolist(),lectures=q.round(3).tolist(),
            proximites=pied.round(3).tolist(),distances_px=np.linalg.norm(q-pied,axis=1).round(3).tolist()))
    e=np.array([t['distances_px']for t in details])
    sortie=dict(sha256_blend=journal['sha256'],photo='D064',n=int(e.size),mediane_px=float(np.median(e)),maximum_px=float(e.max()),profils=details)
    (R/'mesures/profils.json').write_text(json.dumps(sortie,indent=2,ensure_ascii=False)+'\n')
    print(e,sortie['mediane_px'],sortie['maximum_px'])
if __name__=='__main__':relever()
