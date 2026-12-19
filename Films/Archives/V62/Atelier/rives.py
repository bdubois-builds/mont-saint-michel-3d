"""Restituer la largeur des marches engagées sous les pierres rapportées."""
import numpy as np
from mathutils import Vector

def retrait(o,origine,gauche,lo,hi,epaule,fonction):
    m=o.data
    monde=np.asarray(o.matrix_world)
    inverse=o.matrix_world.inverted()
    xyz=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',xyz)
    p=xyz.reshape(-1,3)@monde[:3,:3].T+monde[:3,3]
    d=np.r_[gauche,0.];d/=np.linalg.norm(d)
    x,y,z=((p-np.r_[origine,0.])@np.array([[d[1],d[0],0],[-d[0],d[1],0],[0,0,1]])).T
    facteur=np.clip(1+np.minimum(x-lo,hi-x)/epaule,0,1)
    u=facteur*fonction(y,z)
    idx=np.flatnonzero(np.abs(u)>1.e-5)
    if len(idx):
        avant={f.index:(f.area,f.normal.copy())for f in m.polygons if any(abs(u[i])>1.e-5 for i in f.vertices)}
        for i in idx:m.vertices[int(i)].co=inverse@Vector(p[i]+u[i]*d)
        m.update()
        for i,(area,n) in avant.items():
            if area>1e-7:
                f=m.polygons[i]
                assert f.area>.15*area and n.dot(f.normal)>.45,(o.name,i,f.area,area)
    return dict(objet=o.name,sommets=len(idx),deport_mm=round(float(np.abs(u).max()*1000),1))

def construire(a):
    nom='V26 • Jardin haut • parement sous la promenade'
    # Ramener la saillie des blocs dans le lit du parement. Conserver la
    # face arrière et le mur du côté opposé, ainsi que toutes les altitudes.
    def cour(y,z):
        return -.227*np.clip(1-abs(y)/.41,0,1)*((z>57.45)&(z<60.6))
    j=[retrait(a.murs(nom+suffixe),[-36.0465,33.0716],[.39,-.9208],-.68,.64,.96,cour)
       for suffixe in ('',' • arête',' • arêtes')]
    # Raccourcir le porte-à-faux de la dalle, biseau et retours compris.
    def moulin(y,z):
        return .073*np.clip((.475-y)/.145,0,1)*((z>18.41)&(z<18.64)&(y>.13))
    m=retrait(a.murs('V57 • Gabriel • Dalles du moulin'),[-108.91992,-43.230076],
              [-.668846,-.743404],-.37,.58,.34,moulin)
    assert j[0]['sommets'] and m['sommets']
    return dict(jardin=j,moulin=m,points=[[-36.0465,33.0716,58.40],[-108.92,-43.23,18.573]])
