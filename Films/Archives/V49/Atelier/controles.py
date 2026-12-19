"""Contrôles de visibilité, hauteur libre et jonctions sur les surfaces évaluées."""
from ensemble import *
from inventaire import objets
from atlas import array
from mathutils.bvhtree import BVHTree
import csv
def sous_ensemble(sc,bas,haut,sans=()):
    dg=bpy.context.evaluated_depsgraph_get()
    V=[];T=[];noms=[];ids=[]
    for o in objets(sc):
        if o.name.startswith(sans) or o.type!='MESH' or o.name=='Atmosphère de l’abbatiale':continue
        a=o.evaluated_get(dg);m=a.data;M=np.asarray(a.matrix_world)
        bb=np.array(a.bound_box)@M[:3,:3].T+M[:3,3]
        if (bb.max(0)<bas).any()or(bb.min(0)>haut).any():continue
        p=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
        f=array(m.loop_triangles,'vertices',3)
        if not len(f):continue
        ok=((p[f].max(1)>bas)&(p[f].min(1)<haut)).all(1)
        if not ok.any():continue
        j,inv=np.unique(f[ok].ravel(),return_inverse=True)
        T.extend((inv.reshape(-1,3)+len(V)).tolist());V.extend(p[j].tolist());ids.extend([len(noms)]*ok.sum());noms.append(o.name)
    tree=BVHTree.FromPolygons(V,T,all_triangles=True)
    def lancer(p,dir,limite,distance=False):
        q,_,k,t=tree.ray_cast(p,dir,limite)
        if q is None:return 'vide',0.
        return noms[ids[k]],t if distance else q.z
    return lancer
