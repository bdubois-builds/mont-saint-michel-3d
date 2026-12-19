"""Chemins POLY dans le repère du Mont. Correction en plan sur les sols disponibles.
Les clés sont les stations distantes d'environ 10 cm sur la V61. Distances en m
vers la gauche, du début vers la fin du chemin. Les cotes du bâti sont conservées.
"""
import json
from pathlib import Path
import numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator
from reseau import itineraires
import portillon
REGLES={
537969279:[(8,0),(22,-.37),(26,-.42),(39,0)],
948635360:[(25,0),(34,.13),(36,.142),(39,0)],
34589637:[(38,0),(59,.26),(97,.31),(122,.34),(144,.585),(172,.571),(192,.504),(219,0)],
949128743:[(5,0),(20,-.164),(55,-.195),(98,-.126),(116,0)],
948249092:[(53,0),(68,.122),(80,.108),(98,0),(344,0),(360,.185),(365,.112),(370,.031),(376,-.014),(384,.046),(399,-.118),(414,0)],
948342896:[(5,0),(18,.20),(25,.22),(30,.18),(46,0)],
50505949:[(1,0),(10,.165),(16,.124),(22,0),(29,0)],
1539426197:[(14,0),(29,.269),(31,.271),(38,0)],
948587905:[(5,0),(14,-.152),(18,-.145),(25,0)],
948587916:[(2,0),(10,.141),(12,.141),(22,0)],
948965564:[(0,0),(4,.187),(9,.206),(19,0)],
948973053:[(0,-.154),(5,-.174),(19,0)],
948973056:[(151,0),(164,-.10),(179,0)],
}
# Corrections en XY de part et d’autre des sommets partagés.
LIENS={
  949713956:[(0,.066,-.155),(7,.103,-.243),(21,0,0)],
  949681037:[(2,0,0),(21,.066,-.155)],
  948645130:[(0,.137,-.095),(3,.136,-.094),(13,0,0)],
  948645125:[(1,0,0),(11,.137,-.095)],
}
def adapter(r):
    k=int(r['id'][1:]);p=np.array(r['xyz'])
    ab=np.r_[0,np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).cumsum()]
    n=int(np.ceil(ab[-1]/.1))
    def point(ds):return np.column_stack([np.interp(ds,ab,q) for q in p.T])
    tab=np.array(REGLES.get(k,LIENS.get(k)),dtype=float)
    tab[:,0]=np.minimum(n,tab[:,0])
    if k in (949681037,948645125):tab[-1,0]=n
    # Conserver les points de tangence initiaux et raffiner au changement de pente.
    ds=np.unique(np.round(np.r_[ab,tab[:,0]*ab[-1]/n],6))
    ds=ds[np.r_[True,np.diff(ds)>.001]]
    h=point(ds)
    x=ds*n/ab[-1]
    values=PchipInterpolator(tab[:,0],tab[:,1:])(np.clip(x,*tab[[0,-1],0]))
    if k in REGLES:
        tang=point(ds+.26)-point(ds-.26)
        v=np.column_stack([-tang[:,1],tang[:,0]])
        values=values*v/np.maximum(1.e-8,np.linalg.norm(v,axis=1))[:,None]
    h[:,:2]+=values
    return h.round(5).tolist()

def construire(a):
    routes,_=itineraires(a.s)
    objets={o.get('source'):o for o in a.s.objects if o.type=='CURVE' and o.get('source')}
    manuels=json.loads(Path(__file__).with_name('perron.json').read_text())
    mesures={}
    for r in routes:
        k=r['id']
        if k in manuels:pts=manuels[k]
        elif k=='w1106362179':pts=portillon.voie(r)
        elif k=='w1279858824':pts=[[134.14734,-28.79996,16.7728],*r['xyz'][1:]]
        elif int(k[1:]) in REGLES or int(k[1:]) in LIENS:pts=adapter(r)
        else:continue
        n=objets[k].name
        o=a.local(n);m=o.matrix_world.inverted()
        o.data.splines.clear()
        f=o.data.splines.new('POLY')
        f.points.add(len(pts)-1)
        for point,co in zip(f.points,pts):point.co=(*(m@Vector(co[:3])),1.)
        o['V62']='Passage calé sur les travées et appuis du modèle'
        mesures[k]=dict(nom=r['nom'],avant=r['xyz'],apres=pts)
    return dict(axes=mesures)

