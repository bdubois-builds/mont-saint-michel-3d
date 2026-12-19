"""Enveloppe de sécurité de la caméra dans le lot isolé et contrôle des surfaces."""
import bpy,json,numpy as np,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from ensemble import COL,NOMS
from vues import vues
f=Path('Facades-V48.blend').resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
scene=bpy.context.scene
assert not bpy.data.libraries
lot=scene.collection.children[COL];assert len(lot.objects)==len(NOMS)
images=[i for i in bpy.data.images if i.source=='FILE']
assert all(i.packed_file for i in images)
ev=bpy.context.evaluated_depsgraph_get()
camera=np.loadtxt('Mesures/camera-master.csv',delimiter=',',skiprows=1);assert len(camera)==2304
d=np.full(len(camera),np.inf);z={};mat=set()
for o in lot.objects:
    a=o.evaluated_get(ev);m=a.data
    assert m.uv_layers.active and not o.hide_render
    assert all(i and i.use_nodes for i in m.materials)
    mat.update(i.name for i in m.materials)
    uv=np.empty(2*len(m.loops),'f')
    m.uv_layers.active.data.foreach_get('uv',uv);assert np.isfinite(uv).all()
    # Les sommets du lot sont exprimés dans le repère monde.
    assert np.max(np.abs(np.array(a.matrix_world)-np.eye(4)))<1.e-6
    bvh=BVHTree.FromObject(o,ev)
    dist=np.array([bvh.find_nearest(p)[3]for p in camera[:,1:]])
    z[o.name]=dict(triangles=len(m.loop_triangles),distance=round(float(dist.min()),4),image=int(dist.argmin()+1))
    d=np.minimum(d,dist)
assert d.min()>.5 and len(images)>0
r=dict(images_integrees=len(images),materiaux=sorted(mat),cameras=len([i for i in scene.objects if i.type=='CAMERA']),objets=z,
    image_proche=int(1+d.argmin()),distance_minimale_m=round(float(d.min()),4),positions=len(camera))
Path('Mesures/controle.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
Path('Mesures/cadrages.json').write_text(json.dumps({k:vues[k] for k in ('Logis','Corniche','Galerie','GalerieHaute','Poulain','Traîneau','Toiture')},ensure_ascii=False,indent=2)+'\n')
print('V48',r['images_integrees'],len(mat),r['cameras'],r['image_proche'],r['distance_minimale_m'])

