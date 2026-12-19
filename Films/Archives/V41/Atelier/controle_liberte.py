"""Contrôle séparé des deux niveaux de la Liberté, après Atelier/extraire.py.
Exécuter avec le Python bpy du chantier. Les arguments sont avant.npz, apres.npz et lidar.npz.
"""
from pathlib import Path
import numpy as np
import sys,json,bpy
from mathutils.bvhtree import BVHTree
from liberte import N,O,NOM

def modele(fichier):
    V=[];F=[];noms=[];n0=0
    with np.load(fichier) as data:
        for i,nom in enumerate(data['noms']):
            p=data[str(i)+'v'];t=data[str(i)+'f']
            J=(np.linalg.norm(p[:,:2]-O,axis=1)<10)[t].any(1)
            if not J.any():continue
            ix,tn=np.unique(t[J],return_inverse=True)
            F.append(tn.reshape(-1,3)+n0)
            V.append(p[ix]);n0+=len(ix);noms.extend([nom]*int(J.sum()))
    bvh=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(F).tolist(),all_triangles=True)
    def rayon(x,y):
        pt,n,i,d=bvh.ray_cast((float(x),float(y),60),(0,0,-1),100)
        assert pt is not None, (x,y)
        return pt.z,noms[i]
    return rayon

def controle(avant,apres,laser):
    with np.load(laser)as a:
        x,y,z=a['xyz'].T*.01;classification,retour,bande=a['feat'].T
    # Réduire les échos à la fenêtre locale. Le fond est de classe IGN 1.
    I=(retour==1)&(np.hypot(x-O[0],y-O[1])<7)
    x,y,z,bande=x[I],y[I],z[I],bande[I]
    u,v=((np.c_[x,y]-O)@N).T;d=np.hypot(u-.30,np.maximum(v+.32,0))
    K=(v>-2.73)&(d<2.6)&(z<8)
    T=(v>-.70)&(d>3.64)&(np.hypot(u,v)<5.4)
    assert K.sum()==142 and T.sum()==284
    stats={}
    def r(a):return round(float(a),4)
    for etat,fichier in [('avant',avant),('apres',apres)]:
        ray=modele(fichier)
        h,n=zip(*[ray(xi,yi) for xi,yi in zip(x[K],y[K])])
        h=np.array(h);e=h-z[K]
        stats[etat]=dict(profil_med_m=r(np.median(h)),mediane_signee_m=r(np.median(e)),
                         mediane_absolue_m=r(np.median(abs(e))),p90_absolu_m=r(np.percentile(abs(e),90)),
                         impacts_ajout=n.count(NOM))
        ht=np.array([ray(xi,yi)[0]for xi,yi in zip(x[T],y[T])])
        if etat=='avant':avant_ht=ht
        else:assert np.max(abs(ht-avant_ht))<.0001 and stats[etat]['p90_absolu_m']<.06
    stats['coursive']=dict(echos=int(T.sum()),laser_m=r(np.median(z[T])),maquette_m=r(np.median(ht)),delta_max_m=r(np.max(abs(ht-avant_ht))))
    stats['fond']={int(b):dict(echos=int((K&(bande==b)).sum()),laser_m=r(np.median(z[K&(bande==b)])))for b in np.unique(bande[K])}
    return stats
if __name__=='__main__':
    print(json.dumps(controle(*sys.argv[1:4]),indent=2,ensure_ascii=False))
