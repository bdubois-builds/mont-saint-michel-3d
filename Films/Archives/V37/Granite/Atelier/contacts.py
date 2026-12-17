"""Contrôler sur le master livré les surfaces des pinacles, leur contact et l'échelle de la texture."""
from pathlib import Path
import sys,bpy,bmesh,json,numpy as np
from mathutils.bvhtree import BVHTree
from granite import IDENT
f=Path(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(398)
dg=bpy.context.evaluated_depsgraph_get()
def bvh(o):
    me=o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[f.vertices[:] for f in me.polygons])
def controle(source):
    o=source.evaluated_get(dg)
    me=o.data
    assert o.matrix_world.is_identity
    assert o.material_slots[0].material.name==IDENT
    me.calc_loop_triangles()
    bm=bmesh.new();bm.from_mesh(me)
    bords=sum(not e.is_manifold for e in bm.edges)
    sens=sum(not e.is_contiguous for e in bm.edges if e.is_manifold)
    bm.free()
    co=np.array([p.co[:]for p in me.vertices])
    tex=next(t for t in me.uv_layers if t.active_render)
    uv=np.array([p.uv[:]for p in tex.data])
    ii=np.array([f.vertices[:]for f in me.loop_triangles])
    jj=np.array([f.loops[:]for f in me.loop_triangles])
    a=co[ii[:,1:]]-co[ii[:,:1]]
    u=uv[jj[:,1:]]-uv[jj[:,:1]]
    area=np.linalg.norm(np.cross(a[:,0],a[:,1]),axis=1)
    rate=abs(np.linalg.det(u))/np.maximum(area,1e-12)
    ok=area>.01
    return dict(altitudes=np.round([co[:,2].min(),co[:,2].max()],5).tolist(),aretes_non_manifold=bords,aretes_sens_incoherent=sens,triangles_mesures=int(ok.sum()),rapport_uv_sur_m2=np.round(np.percentile(rate[ok],[10,50,90]),5).tolist()if ok.any()else None)
pins=sorted((o for o in s.objects if o.name.startswith('Pinacle • ')),key=lambda o:o.name)
appuis={o['Siège']:s.objects[o['Siège']]for o in pins}
arbres={k:bvh(o.evaluated_get(dg))for k,o in appuis.items()}
resultat={k:controle(o) for k,o in appuis.items()}
for o in pins:
    a=o['Siège']
    m=bvh(o.evaluated_get(dg))
    nb=len(m.overlap(arbres[a]))
    resultat[o.name]=dict(**controle(o),support=a,intersections_triangles=nb)
    print(o.name,nb,flush=True)
del arbres
p=Path(__file__).resolve().parents[1]/'Mesures/contacts.json'
p.write_text(json.dumps(resultat,ensure_ascii=False,indent=1)+'\n')
print('Total',len(pins),'sans recoupement',sum(resultat[o.name]['intersections_triangles']==0 for o in pins))

