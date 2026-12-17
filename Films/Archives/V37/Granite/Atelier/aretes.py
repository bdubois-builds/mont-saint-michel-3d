"""Localiser les arêtes atypiques des arcs-boutants avant et après la reprise de la pierre.
Les arêtes d'un maillage ne décrivent pas nécessairement une ouverture visible dans le modèle assemblé.
"""
import sys,json,bpy,bmesh,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from resultats import ecrire,ouvrir
def bilan(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    dg=bpy.context.evaluated_depsgraph_get()
    indices=ouvrir('contacts')
    dd={}
    for nom,r in indices.items():
        if not r['aretes_non_manifold']:continue
        o=s.objects[nom].evaluated_get(dg)
        b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
        edges=[e for e in b.edges if not e.is_manifold]
        def pts(a):return sorted([tuple(round(x,5) for x in v.co) for v in a.verts])
        cas=Counter(len(e.link_faces)for e in edges)
        assert len(edges)==r['aretes_non_manifold']
        hauteurs=[v.co.z for e in edges for v in e.verts]
        pins=[(k,z)for k,z in indices.items()if z.get('support')==nom]
        distmin=None
        for k,z in pins:
            pin=s.objects[k].evaluated_get(dg)
            obj=BVHTree.FromPolygons([pin.matrix_world@v.co for v in pin.data.vertices],[p.vertices[:]for p in pin.data.polygons])
            for e in edges:
                for j in range(6):
                    p=e.verts[0].co.lerp(e.verts[1].co,j/5)
                    a=obj.find_nearest(p)[-1]
                    if a!=None and (distmin==None or a<distmin):distmin=a
        dd[nom]=dict(aretes=len(edges),nombre_de_faces_par_arete=dict(sorted(cas.items())),altitudes=[round(min(hauteurs),3),round(max(hauteurs),3)],distance_min_echantillonnee_aux_pinacles=round(distmin,4),empreinte=hashlib.sha256(str(sorted([(pts(e),len(e.link_faces))for e in edges])).encode()).hexdigest())
        b.free()
    return dd
q=bilan(Path(sys.argv[1]).resolve())
t=bilan(Path(sys.argv[2]).resolve())
assert q==t and len(q)==9
ecrire('aretes',dict(V36_identique_a_V37=True,details=t))
for k,v in t.items():print(k,v['nombre_de_faces_par_arete'],v['altitudes'],v['distance_min_echantillonnee_aux_pinacles'])
