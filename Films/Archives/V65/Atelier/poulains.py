"""Montée aux Poulains. Deux raccords entre le soutènement et le parapet de pierre."""
import numpy as np
from degre import MURET, tablette


def raccord(a, nom, source, origine, direction, longueur, cote, travees):
    # Origine et longueur définissent les joints de bout sur la rive sud.
    # Les deux ouvrages sont conservés jusque dans leurs retours d'angle.
    origine=np.array(origine)
    t=np.array(direction)
    t/=np.linalg.norm(t)
    n=np.array([-t[1],t[0]])
    mur=a.obj(MURET)
    m=mur.data
    xyz=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',xyz)
    mat=np.asarray(mur.matrix_world)
    p=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    p[:,:2]=(p[:,:2]-origine)@np.column_stack([t,n])
    rives=[[],[]]
    for f in m.polygons:
        if f.material_index!=2 or len(f.vertices)!=4:
            continue
        q=p[list(f.vertices)]
        u,v,h=q.mean(0)
        if not (-.1<u<longueur+.8 and -.3<v<.52 and cote-.25<h<cote+1.8):
            continue
        if abs(np.ptp(q[:,1])-.37)>.012 or np.ptp(q[:,0])<1.17:
            continue
        if np.cross(q[1]-q[0],q[2]-q[0])[2]<.1:
            continue
        j=int(v>.1)
        bord=q[np.argsort(q[:,1])[:2] if j else np.argsort(q[:,1])[2:]]
        if bord[:,0].max()>.001 and bord[:,0].min()<longueur-.001:
            rives[j].append(bord[np.argsort(bord[:,0])])

    def joindre(pans):
        pans.sort(key=lambda q:q[0,0])
        points=[pans[0][0]]
        for gauche,droite in zip(pans,pans[1:]):
            assert np.linalg.norm(gauche[1]-droite[0])<.002
            points.append((gauche[1]+droite[0])/2)
        return np.array(points+[pans[-1][1]])

    sud,nord=map(joindre,rives)
    assert len(sud)==travees+1 and abs(sud[0,0])<.002 and abs(sud[-1,0]-longueur)<.002
    assert nord[0,0]<sud[0,0] and nord[-1,0]>sud[-1,0]
    resultat=tablette(a,sud,nord,origine,t,n,'des Poulains • '+nom,['w41669307',source])
    assert resultat['denivele_max_m']<.10
    return resultat


def construire(a):
    # À l’ouest, s’arrêter avant la rupture de pente. À l’est, conserver les
    # trois travées où les niveaux divergent et le retour du mur M68.
    return {
        'ouest':raccord(a,'Ouest','w947914797',(-74.21017,-64.60125),(.835046,-.550180),9.212,21.06,7),
        'est':raccord(a,'Est','w947914798',(-55.39005,-78.33948),(.636100,-.771607),6.580,25.00,5)
    }
