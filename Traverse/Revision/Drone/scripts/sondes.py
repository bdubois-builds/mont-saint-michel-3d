"""Sondes contre les maillages évalués des relevés derrière les baies romanes."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from espace import nef
from repere import CT,ST
BASE=np.array([[CT,-ST,0.],[ST,CT,0.],[0.,0.,1.]])
CENTRE=np.asarray(nef(0.,0.,0.))
SCANS=('Abbatiale','Tribunes et bâtiments monastiques','Merveille','Châtelet et logis','Flèche et clocher')
BAIES=('Bas-côté • fenêtres','Tripartition •','Bras sud •','Bras nord •','Portail de la façade occidentale')
def coords(o):
    a=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',a)
    m=np.asarray(o.matrix_world)
    return (a.reshape(-1,3)@m[:3,:3].T+m[:3,3]-CENTRE)@BASE
def stores(p,axe,pas):
    """Grille intérieure au polygone original. Le trait du plomb n'est pas un obstacle du scan."""
    x,z=p[:,1-axe],p[:,2]
    u,h=np.meshgrid(np.arange(x.min()+pas*.5,x.max(),pas),np.arange(z.min()+pas*.5,z.max(),pas))
    dedans=np.zeros(u.shape,bool)
    for i in range(len(x)):
        if abs(z[i]-z[i-1])<1.e-8:continue
        dedans^=((h>=z[i-1])!=(h>=z[i])) & (u<x[i-1]+(x[i]-x[i-1])*(h-z[i-1])/(z[i]-z[i-1]))
    a=np.empty((int(dedans.sum()),3))
    a[:,axe]=p[:,axe].mean()
    a[:,1-axe],a[:,2]=u[dedans],h[dedans]
    return a
def ouvertures(pas=.06):
    for o in bpy.context.scene.objects:
        if not o.name.startswith(BAIES) or o.type!='MESH':continue
        p=coords(o)
        ids={i for i,m in enumerate(o.data.materials) if m and m.name.startswith('Verre soufflé • grisaille')}
        for f in o.data.polygons:
            if f.material_index not in ids or f.area<.05:continue
            v=p[list(f.vertices)]
            axe=int(np.argmin(np.ptp(v[:,:2],axis=0)))
            if np.ptp(v[:,axe])>.001:continue
            t=stores(v,axe,pas)
            yield o.name+'/'+str(f.index),v,axe,int(np.sign(v[:,axe].mean())),t
def examiner(pas=.06):
    objets=bpy.context.scene.objects
    baies=list(ouvertures(pas))
    bilan={'pas_m':pas,'ouvertures':len(baies),'points':sum(len(k[-1]) for k in baies),'traversees':{}}
    for nom in SCANS:
        o=objets[nom].evaluated_get(bpy.context.evaluated_depsgraph_get())
        if not o or o.hide_render:continue
        p=coords(o)
        # Réduire les données à la bande de l'église avant la triangulation.
        o.data.calc_loop_triangles()
        tri=np.empty((len(o.data.loop_triangles),3),np.int32)
        o.data.loop_triangles.foreach_get('vertices',tri.ravel())
        sel=(p[:,0]<-1)&(p[:,0]>-40)&(np.abs(p[:,1])<23.)&(p[:,2]>.05)&(p[:,2]<18)
        tri=tri[np.any(sel[tri],axis=1)]
        if not len(tri):continue
        bvh=BVHTree.FromPolygons(p,tri,all_triangles=True)
        for id_,v,axe,sens,t in baies:
            vers=np.zeros(3)
            vers[axe]=sens
            delta=Vector(vers)
            impacts=[]
            for xyz in (t-vers*1.22):
                hit,_,face,d=bvh.ray_cast(Vector(xyz),delta,1.223)
                if hit is not None:impacts.append((1.22-d,face))
            if impacts:
                ids=np.unique(tri[[r[1] for r in impacts]])
                ecart=(v[:,axe].mean()-p[ids,axe])*sens
                bilan['traversees'].setdefault(nom,{})[id_]=dict(contacts=len(impacts),sondes=len(t),
                    sommets=len(ids),max_m=round(max(x[0] for x in impacts),4),extremes_m=[round(float(x),4) for x in [ecart.min(),ecart.max()]])
        del bvh
    return bilan
