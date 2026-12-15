"""Relire les douze projections de face sur les sommets du verre dans les fichiers livrés."""
import json,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Quaternion
from lateral import VITRES
from ferrures import NORD
from assembler import sha,rendre_compte
R=Path(__file__).resolve().parents[1]
def lire(f):return json.loads(f.read_text())
def mesure(f,etat):
    assert sha(f)==lire(R/'mesures/operations.json')['empreinte' if etat=='avant' else 'sha256']
    with bpy.data.libraries.load(str(f))as (a,b):b.objects=[NORD]
    o=b.objects[0]
    s=bpy.context.scene;p=o
    while p:
        s.collection.objects.link(p);p=p.parent
    s.frame_set(398);bpy.context.view_layer.update()
    meta=lire(R/etat/'30-Calage.json');ref=lire(R/'mesures/calage.json')
    focale=meta['focale']*658/36
    rot=np.asarray(Quaternion(meta['rotation']).to_matrix())
    ecarts=[];ecarts_modele=[]
    details=[]
    for obs,fi in zip(ref['points'],reversed(VITRES)):
        m=o.data
        v=np.array([o.matrix_world@m.vertices[i].co for i in m.polygons[fi].vertices])
        a=(v-meta['position'])@rot
        uv=a[:,:2]*[focale,-focale]/(-a[:,2:])+[329.,450.]
        sommet=uv[v[:,2].argmax()]
        y=obs['observation'][1][1]
        x=[]
        for p,q in zip(uv,np.roll(uv,-1,axis=0)):
            if min(p[1],q[1])<=y<max(p[1],q[1]):
                x.append(float(p[0]+(y-p[1])/(q[1]-p[1])*(q[0]-p[0])))
        assert len(x)==2
        pts=np.array([sommet,[min(x),y],[max(x),y]])
        delta=np.linalg.norm(pts-obs['observation'],axis=1)
        ecarts.extend(delta)
        ecarts_modele.extend(np.linalg.norm(pts-obs[etat]['projection'],axis=1))
        details.append(dict(face=fi,projection=pts,ecarts_px=delta))
    r=dict(moyenne_px=np.mean(ecarts),max_ecart_au_calcul_px=max(ecarts_modele),detail=details)
    print(etat,r['moyenne_px'],r['max_ecart_au_calcul_px'])
    rendre_compte(R/('mesures/contours-'+etat+'.json'),r)
if __name__=='__main__':mesure(Path(sys.argv[1]).resolve(),sys.argv[2])
