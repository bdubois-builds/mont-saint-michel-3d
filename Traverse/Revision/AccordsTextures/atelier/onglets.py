"""Dépliage des seize coupes d’onglet du beffroi par rotations locales et résolution globale."""
import numpy as np

def aplatir(xyz,uv,index):
    # Sur chaque triangle, construire un repère en mètres, de même orientation que la carte.
    x=xyz[index]
    q=uv[index]
    dx=x[:,1:]-x[:,:1]
    a=dx[:,0];b=dx[:,1]
    h=np.linalg.norm(a,axis=1)
    u=(a*b).sum(axis=-1)/h
    v=np.linalg.norm(np.cross(a,b),axis=1)/h
    v*=np.sign(np.linalg.det(q[:,1:]-q[:,:1]))
    base=np.asarray([[h,0*h],[u,v]]).transpose((2,0,1))
    # Résoudre pour les deux dérivées et partager le même point aux arêtes voisines.
    n=len(xyz)
    op=np.linalg.solve(base,np.eye(n)[index[:,1:]]-np.eye(n)[index[:,:1]])
    poids=np.abs(h*v)**.28
    # Un point d'ancrage disparaît de l'inconnue, la translation est libre.
    systeme=(op[:,:,1:]*poids[:,None,None]).reshape((-1,n-1))
    inv=np.linalg.pinv(systeme)
    fini=uv.copy()
    for i in range(64):
        g=op@fini
        l,sv,r=np.linalg.svd(g)
        l[:,:,1]*=np.sign(np.linalg.det(l@r))[:,None]
        cible=l@r
        ancien=fini.copy()
        fini[1:]=inv@(cible*poids[:,None,None]).reshape((-1,2))
        fini[0]=0
        if np.max(abs(fini-ancien))<1e-9:break
    g=op@fini
    s=np.linalg.svd(g,compute_uv=False)
    assert min(np.linalg.det(g))>0
    # Conserver la zone de la carte de granite où le bloc était échantillonné.
    fini-=fini.mean(axis=0)
    l,_,r=np.linalg.svd(fini.T@(uv-uv.mean(0)))
    assert np.linalg.det(l@r)>0
    return fini@(l@r)+uv.mean(axis=0),s

def appliquer(m):
    from controle import tableau
    m.calc_loop_triangles()
    points=tableau(m.vertices,'co',3,'f4').astype(float)
    tex=tableau(m.uv_layers.active.data,'uv',2,'f4')
    ids=tableau(m.loop_triangles,'polygon_index')
    tris=tableau(m.loop_triangles,'loops',3)
    nb=tableau(m.polygons,'loop_total')
    # Deux sections terminales à huit points délimitent six rangées de huit pans.
    bornes=np.flatnonzero(nb!=4)
    starts=bornes[:-1][np.diff(bornes)==49]
    starts=starts[nb[starts]==8]+1

    assert len(starts)==16
    rapports=[]
    for debut in starts:
        premier=min(m.polygons[debut-1].vertices)
        unite=np.empty((63,3))
        initial=np.empty((63,2))
        correspondance={}
        for k in range(48):
            f=m.polygons[debut+k]
            for c,v in zip(f.loop_indices,f.vertices):
                rang,j=divmod(v-premier,8)
                if j==0 and k%8==7:j=8
                ix=9*rang+j
                unite[ix]=points[v]
                initial[ix]=tex[c]
                correspondance[c]=ix
        assert len(set(correspondance.values()))==63
        liste=tris[(ids>=debut)&(ids<debut+48)]
        idx=np.array([[correspondance[j] for j in t]for t in liste])
        res,sv=aplatir(unite,initial,idx)
        rapports.append(sv)
        for c,i in correspondance.items():tex[c]=res[i]
    sv=np.concatenate(rapports)
    assert sv.min()>.92 and sv.max()<1.08 and max(sv[:,0]/sv[:,1])<1.10
    m.uv_layers.active.data.foreach_set('uv',tex.ravel());m.update()

    return dict(pierres=len(starts),faces=48*len(starts),triangles=len(sv),
                echelle_min=float(sv.min()),echelle_max=float(sv.max()),
                anisotropie_max=float(max(sv[:,0]/sv[:,1])))
