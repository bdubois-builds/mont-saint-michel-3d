"""Raccorder les flancs du berceau et les 65 cintres au nouveau toit sans baisser la clef."""
from profils import R,plan
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
CLE='V49 • Cintre sous les voliges'
BOIS=range(3544,3610)
def modele(o):
    a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a)
    m=np.asarray(o.matrix_world)
    t=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    return a.reshape(-1,3),m,t
def bois(sc,index):
    # Les cintres partagent leur maillage. On conserve ce partage et leur section.
    mem={};stats=[]
    for j in BOIS:
        o=sc.objects[index[j][0]]
        a,m,t=modele(o)
        x,y=R.local(*t[:,:2].T);z=t[:,2]
        retrait=.101*y*(1-np.exp(-(.99*np.maximum(0,z-85.06))**2))
        d=np.column_stack((retrait*R.s,-retrait*R.c,np.zeros(len(z))))@np.linalg.inv(m[:3,:3]).T
        assert abs(d[:,2]).max()<.0001 and abs(retrait).max()<.48
        src=o.data
        if src not in mem:
            assert not src.shape_keys
            o.data=src.copy()
            o.shape_key_add(name='Basis',from_mix=False)
            cle=o.shape_key_add(name=CLE,from_mix=False)
            cle.data.foreach_set('co',(a+d).astype('f').ravel());cle.value=1.
            mem[src]=(o.data,d)
        else:
            me,D=mem[src];assert np.allclose(D,d,atol=.00016)
            o.data=me
        stats.append(round(float(abs(retrait).max()),4))
    return dict(pieces=len(stats),profils=len(mem),recul_max_m=max(stats),seuil_ngf=85.06)
def verifier_bois(sc,index,camera):
    # Pour chaque plan, la limite de la volige est affine. Un minimum positif
    # sur tous les sommets implique que les triangles entiers restent derrière.
    ev=bpy.context.evaluated_depsgraph_get();vide=[];dist=[];N=0;dz=[];depl=[]
    for j in BOIS:
        o=sc.objects[index[j][0]]
        assert o.data.shape_keys.key_blocks[CLE].value==1.
        a,m,b=modele(o);_,_,p=modele(o.evaluated_get(ev))
        assert len(b)==len(p)
        if j==3544:
            # Extrados d'une coupe transversale, au droit des chants des 122 lames.
            x,y=R.local(*b[:,:2].T);v=R.local(*p[:,:2].T)[1]
            rad=((y+.01)/5.432)**2+((b[:,2]-84.735)/4.177)**2
            sel=(rad>.998)&(y<=0)
            prof=np.unique(np.round(np.c_[y[sel],v[sel],b[sel,2]],3),axis=0)
            np.savetxt('Mesures/cintre.csv',prof,delimiter=',',header='v_avant,v_apres,z',comments='',fmt='%.3f')
        N+=len(p)
        for v,c in [(b,depl),(p,vide)]:
            x,y=R.local(*v[:,:2].T);z=v[:,2]
            # Distance normale signée par rapport à la face interne du support.
            c.append(min(float(np.min((plan(q,x,y)-z)/np.hypot(1.,q[1])-.107))for q in R.plans))
        dz.append(float(np.max(abs(b[:,2]-p[:,2]))))
        assert np.max(abs(b[b[:,2]<=85.06]-p[b[:,2]<=85.06]))<.0001
        # Réduire le calcul des distances caméra aux positions dont la boîte permet un minimum.
        m0=BVHTree.FromObject(o,ev)
        pts=(camera[:,1:]-m[:3,3])@np.linalg.inv(m[:3,:3]).T
        dist.append(float(min(m0.find_nearest(q)[3] for q in pts)*np.linalg.svd(m[:3,:3],compute_uv=False).min()))
    assert min(vide)>.025 and max(dz)<.0001 and min(dist)>.5,(min(vide),max(dz),min(dist))
    return dict(sommets=N,profils=len(BOIS),avant_m=round(min(depl),5),apres_m=round(min(vide),5),
                variation_z=max(dz),distance_camera_minorant_m=round(min(dist),3))

