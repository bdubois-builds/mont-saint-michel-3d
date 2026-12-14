"""Incidence des étirements UV du beffroi dans trois vues. Rayons géométriques, surfaces isolées."""
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
import json,sys,numpy as np
from assembler import rendre_compte,sha,REFERENCE
from metrique import positions
from controle import tableau
import beffroi

def preparer(objets):
    toutes=[]
    indices=[]
    debut=0
    for o in objets:
        me=o.data
        me.calc_loop_triangles()
        xyz=positions(o)
        tris=tableau(me.loop_triangles,'vertices',3)
        if o.name==beffroi.TRIPLETS:
            assert not debut
            uv=tableau(me.uv_layers.active.data,'uv',2,'f4').astype(float)
            ut=tableau(me.loop_triangles,'loops',3)
            mi=tableau(me.loop_triangles,'material_index')
            masque=np.isin(mi,[j for j,m in enumerate(me.materials)if m.get(beffroi.CLE,m.name) in beffroi.PIERRES])
            assert masque.sum()==206000
            p=xyz[tris[masque]]
            q=uv[ut[masque]]
            v=np.linalg.svd(np.linalg.solve(q[:,1:]-q[:,:1],p[:,1:]-p[:,:1]),compute_uv=False)
            r=np.zeros(len(tris))
            r[masque]=v[:,0]/v[:,1]
            pl=xyz[tris[r>1.5]]
            print(o.name,len(pl),flush=True)
        toutes.append(xyz)
        indices.append(tris+debut)
        debut+=len(xyz)
    bvh=BVHTree.FromPolygons(np.concatenate(toutes),np.concatenate(indices),all_triangles=True)
    return bvh,r

def incidence(bvh,r,c):
    w,h=c['taille']
    assert c['projection']=='PERSP' and max(map(abs,c['decalage']))<1e-6
    origine=Vector(c['position'])
    rot=Quaternion(c['rotation'])
    pas=36/c['focale']/w
    e=rot@Vector((pas,0,0))
    debut=rot@Vector(((.5-w/2)*pas,(h/2-.5)*pas,-1.))
    bas=rot@Vector((0,-pas,0))
    valeurs=[]
    for y in range(h):
        a=debut+bas*y
        for x in range(w):
            _,_,k,_=bvh.ray_cast(origine,a+e*x,100.)
            if k is not None and k<len(r)and r[k]:
                valeurs.append((x,y,r[k]))
    p=np.array(valeurs)
    q=p[p[:,2]>1.5]
    return dict(taille=[w,h],pixels_granite_profils=len(p),pixels_rapport_sup_1_5=len(q),
                pixels_rapport_sup_3=int((p[:,2]>3.).sum()),rapport_max=float(p[:,2].max()),
                pixels=q[:,:2].astype(int).tolist())

def verifier(f):
    ancienne=f.name=='Traverse-Exterieurs.blend'
    racine=Path(__file__).resolve().parents[1] if ancienne else f.parent
    identifiant=sha(f)
    assert identifiant==(REFERENCE if ancienne else json.loads((racine/'mesures/operations.json').read_text())['sha256'])
    noms=[beffroi.TRIPLETS,beffroi.INTERIEUR]+[beffroi.TOUR+k for k in ['Nord','Est','Ouest','Sud','registre inférieur']]
    with bpy.data.libraries.load(str(f))as(a,b):b.objects=noms[:]
    for ob in b.objects:bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    bvh,r=preparer(b.objects)
    totaux=dict(blend=identifiant,objets=noms,triangles_signales=int((r>1.5).sum()),vues={})
    for n in ('19','20','21'):
        p=next((racine/'avant').glob(n+'-*.json'))
        c=json.loads(p.read_text())
        a=totaux['vues'][p.stem]=incidence(bvh,r,c)
        print(n,str(a)[:185],flush=True)
    dest='visibilite-avant.json' if ancienne else 'visibilite.json'
    assert totaux['triangles_signales']==(1500 if ancienne else 0)
    rendre_compte(racine/'mesures'/dest,totaux)
if __name__=='__main__':verifier(Path(sys.argv[1]).resolve())
