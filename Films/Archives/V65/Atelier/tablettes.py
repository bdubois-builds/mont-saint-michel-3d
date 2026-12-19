"""Contrôle des trois bandes ajoutées, indépendamment du détecteur de murs anciens."""
from commun import *
from degre import MURET
from scene import CIBLE
from shapely.geometry import Polygon
from shapely.ops import unary_union
from mathutils.bvhtree import BVHTree

def dessus(o):
    m=o.data
    M=np.asarray(o.matrix_world)
    p=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',p)
    p=p.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    for f in m.polygons:
        if f.normal.z>.55:
            yield f,p[list(f.vertices)]

def verifier(o,murs,b):
    pierres=[Polygon(q[:,:2]) for f,q in dessus(o)]
    surface=unary_union(pierres)
    assert surface.is_valid and surface.geom_type=='Polygon'
    assert not surface.interiors
    double=sum(r.area for r in pierres)-surface.area
    assert abs(double)<1e-6
    # À 2 mm de part et d’autre des bords longs, vérifier qu’il y a
    # matière. Inclure aussi les réserves de mortier entre les dalles.
    tranches=[]
    for f,q in dessus(o):
        assert q.shape==(3,3)
        if len(tranches)%2==0:
            tranches.append(q)
        else:
            a=tranches[-1]
            assert np.allclose(a[0],q[0]) and np.allclose(a[2],q[1])
            tranches[-1]=np.vstack([a,q[2]])
            tranches.append(None)
    ok=0
    visibles=[]
    joints=[]
    for q in tranches[::2]:
        n=max(1,int(np.ceil(np.linalg.norm((q[1]-q[0])[:2])/.05)))
        for t in (np.arange(n)+.5)/n:
            a=q[0]+t*(q[1]-q[0])
            d=q[3]+t*(q[2]-q[3])
            u=(d-a)[:2]
            u=u/np.linalg.norm(u)
            p=[a[:2]-.002*u,a[:2]+.002*u,(a[:2]+d[:2])/2,d[:2]-.002*u,d[:2]+.002*u]
            h=[]
            for i,xy in enumerate(p):
                v=Vector((*xy,max(a[2],d[2])+.2))
                arbre=murs if i in (0,4) else b
                hit,_,_,_=arbre.ray_cast(v,Vector((0,0,-1)),1.05)
                h.append(None if hit is None else hit.z)
            if None in h:
                visibles.append([*a,h])
                continue
            ok+=1
            joints.extend([abs(h[1]-h[0]),abs(h[4]-h[3])])
    return dict(surface_m2=round(surface.area,5),recouvrement_interne_m2=round(abs(double),8),
                trous_interieurs=len(surface.interiors),coupes_completes=ok,sondes=5*(ok+len(visibles)),
                coupes_incompletes=len(visibles),exemples=visibles[:3],
                difference_max_aux_bords_m=round(max(joints),5))

def structure(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(f.vertices)for f in o.data.polygons])

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(CIBLE.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    actif(s)
    s.frame_set(1)
    murs=structure(s.objects[MURET].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    resultats={}
    for o in s.objects:
        if not o.name.startswith('V65 • Tablette '):continue
        r=verifier(o,murs,structure(o))
        print(o.name,r,flush=True)
        resultats[o.name]=r
    assert len(resultats)==3
    ecrire('Controle/tablettes.json',dict(scene=sha(CIBLE),ouvrages=resultats))
    assert not any(t['coupes_incompletes']for t in resultats.values())
    print('FIN',flush=True)
