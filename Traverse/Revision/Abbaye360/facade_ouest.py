"""Réduire la profondeur de deux remplissages bleutés traversant les verres de la nef."""
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from baies import coords, BASE, CENTRE, stores
NOM='Façade occidentale • parement et arcatures'
INT='Portail de la façade occidentale'
VERRE='Parvis • grisaille bleutée'

def panneaux():
    o=bpy.context.scene.objects[INT]
    p=coords(o)
    for f in o.data.polygons:
        if o.material_slots[f.material_index].name.startswith('Verre soufflé • grisaille'):
            yield p[list(f.vertices)]

def mesurer(o):
    m=o.data
    p=coords(o)
    gl=m.materials.find(VERRE)
    mailles=[list(f.vertices) for f in m.polygons if f.material_index==gl]
    bvh=BVHTree.FromPolygons(p,mailles)
    mesures=[]
    for a in panneaux():
        t=stores(a,0,.04)
        nb=sum(bvh.ray_cast(Vector(v)+Vector((1.22,0,0)),(-1,0,0),1.223)[0] is not None for v in t)
        mesures.append({'points':len(t),'contacts':nb})
    return mesures

def appliquer():
    o=bpy.context.scene.objects[NOM]
    if o.get('msm_grisaille_revers_360'):return {}
    ancien=mesurer(o)
    m=o.data
    p=coords(o)
    gl=m.materials.find(VERRE)
    plans=[]
    for f in m.polygons:
        if f.material_index!=gl or f.area<1.:continue
        ids=list(f.vertices)
        if np.all(p[ids,0]>-35.8):
            plans.append(ids)
    if len(plans)!=2:raise ValueError('Panneaux de la façade ouest non identifiés')
    # Chaque face intérieure est reliée à son homologue extérieur par
    # une arête en profondeur. Laisser 12 mm entre les deux surfaces.
    vois={}
    for e in m.edges:
        a,b=e.vertices
        if p[a,0]<p[b,0]:a,b=b,a
        if p[a,0]-p[b,0]>.2:vois[a]=b
    reculs=[]
    for ids in plans:
        for i in ids:
            a=p[i]
            b=p[vois[i]]
            long=np.linalg.norm(a-b)
            assert .204<long<.252 and abs(a[2]-b[2])<.001
            q=b+(a-b)*(.012/long)
            o.data.vertices[i].co=o.matrix_world.inverted()@Vector(q@BASE.T+CENTRE)
            reculs.append(long-.012)
    o.data.update()
    nouveau=mesurer(o)
    if len(nouveau)!=2 or any(z['contacts'] for z in nouveau):
        raise ValueError('Un parement subsiste devant le vitrage de la nef')
    o['msm_grisaille_revers_360']=True
    return {'avant':ancien,'apres':nouveau,'sommets':len(reculs),'epaisseur_m':.012}
