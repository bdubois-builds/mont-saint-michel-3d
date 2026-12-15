"""Vérifier sur les maillages enregistrés les statistiques des dépliages en mètres."""
from pathlib import Path
from collections import Counter
import sys
import numpy as np
import bpy
from assembler import rendre_compte,sha,REFERENCE
from controle import tableau
import logis,nord,ouest,beffroi,sud

def positions(o):
    p=tableau(o.data.vertices,'co',3,'f4').astype(float)
    t=np.array(o.matrix_world)
    return p@t[:3,:3].T+t[:3,3]

def triangles(o,indices):
    m=o.data
    t=m.loop_triangles
    m.calc_loop_triangles()
    ids=tableau(t,'polygon_index')
    mi=tableau(m.polygons,'material_index')[ids]
    garder=np.isin(mi,indices)
    coins=tableau(t,'loops',3)[garder]
    uv=tableau(m.uv_layers.active.data,'uv',2,'f4').astype(float)[coins]
    xyz=positions(o)[tableau(t,'vertices',3)[garder]]
    return xyz,uv,mi[garder],ids[garder]

def echelle(o):
    m=o.data
    xyz,uv,mi,faces=triangles(o,list(logis.NOMS))
    e=np.asarray([s.get('msm_motif_metres',[1])[0]for s in m.materials])[mi]
    def cote(z):return np.linalg.norm(z-np.roll(z,1,axis=1),axis=2)
    r=cote(uv)*e[:,None]/cote(xyz)
    q=m.uv_layers.active.data
    lots=m.attributes['MSM • logis sud'].data
    points=positions(o)
    joints=Counter()
    for f in m.polygons:
        if f.material_index!=2 or not lots[f.index].value or not -.9999<f.normal.z<-.01:continue
        g=m.polygons[f.index+1]
        if not -.9999<g.normal.z<-.01:continue
        raccord=[(i,(q[j].uv-q[k].uv).length) for i,j in zip(f.vertices,f.loop_indices)
                 for h,k in zip(g.vertices,g.loop_indices)if i==h]
        if not raccord:continue
        assert len(raccord)==2
        joints['continu' if max(d for i,d in raccord)<1e-5 else
               'cle' if min(points[i,2]for i,d in raccord)>79.285 else 'autre']+=1
    return dict(faces=len(set(faces)),minimum=float(r.min()),maximum=float(r.max()),
                au_dela_1_5_pct=len(set(faces[np.any(abs(r-1)>.015,axis=1)])),joints=dict(joints))

def etirement(o,indices):
    xyz,uv,mi,faces=triangles(o,indices)
    du=uv[:,1:]-uv[:,:1]
    dx=xyz[:,1:]-xyz[:,:1]
    sur=np.linalg.norm(np.cross(dx[:,0],dx[:,1]),axis=1)/2
    det=np.abs(np.linalg.det(du))
    assert min(sur)>0 and min(det)>0
    k=np.linalg.svd(np.linalg.solve(du,dx),compute_uv=False)
    rapport=k[:,0]/k[:,1]
    return dict(triangles=len(mi),maximum=float(rapport.max()),
                surface_etiree_facteur_1_5_pct=float(100*sur[rapport>1.5].sum()/sur.sum()))

def angles(o):
    m=o.data
    uv=m.uv_layers.active.data
    e=[]
    for i,j in ((8511,8512),(8511,8514),(8520,8521),(8520,8523)):
        p,q=m.polygons[i],m.polygons[j]
        periode=m.materials[p.material_index]['msm_motif_metres'][0]
        for s,a in zip(p.vertices,p.loop_indices):
            for t,b in zip(q.vertices,q.loop_indices):
                if (m.vertices[s].co-m.vertices[t].co).length<1e-5:
                    e.append(max(abs(n-round(n))*periode for n in (uv[a].uv-uv[b].uv)))
    return dict(extremites=len(e),ecart_phase_max_m=max(e))

def bandes(o):
    m=o.data
    u=m.uv_layers.active.data
    i=0
    n=0
    for piece in range(125):
        a,b=(5,7)if piece<69 else (4,6)
        indices={}
        for l in range(a-1):
            for j in range(b-1):
                f=m.polygons[i+1+l*b+j]
                n+=1
                for s,t in zip(f.vertices,f.loop_indices):
                    indices.setdefault(s,set()).add(tuple(u[t].uv))
        assert len(indices)==a*b and all(len(v)==1 for v in indices.values())
        i+=b*(a-1)+2
    assert i==len(m.polygons)
    return n

def lire(f,final):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noms=[ouest.FACADE,logis.OBJ,nord.REMPLAGE,beffroi.TRIPLETS,sud.ARC]
    with bpy.data.libraries.load(str(f))as(a,b):b.objects=noms[:]
    for ob in b.objects:bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    ou,lo,no,be,ga=b.objects
    assert [o.name for o in b.objects]==noms
    pierre=[i for i,m in enumerate(be.data.materials) if m.get(beffroi.CLE,m.name)in beffroi.PIERRES]
    return dict(ouest=angles(ou),logis=echelle(lo),nord=etirement(no,[0,2]),beffroi=etirement(be,pierre),
                gaultier_faces_continues=bandes(ga)if final else None)

if __name__=='__main__':
    import json
    src,dst=(Path(arg).resolve() for arg in sys.argv[1:])
    dossier=dst.parent/'mesures'
    assert sha(src)==REFERENCE
    assert sha(dst)==json.loads((dossier/'operations.json').read_text())['sha256']
    donnees=dict(avant=lire(src,False),apres=lire(dst,True))
    print(donnees)
    a=donnees['apres']
    assert a['ouest']['extremites']==8 and a['ouest']['ecart_phase_max_m']<.000006
    assert a['logis']['au_dela_1_5_pct']==0 and a['logis']['joints']=={'continu':132,'cle':6}
    assert a['nord']['maximum']<1.01 and a['nord']['triangles']==2080
    assert a['beffroi']['triangles']==206000 and a['beffroi']['maximum']<1.5
    assert a['gaultier_faces_continues']==2496
    rendre_compte(dossier/'metrique.json',donnees)
