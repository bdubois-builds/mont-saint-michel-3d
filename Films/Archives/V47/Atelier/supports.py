"""Relevé des maçonneries et appuis existants. Aucun objet ajouté au fichier."""
import bpy,sys,json,numpy as np
from atlas import array
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
a=json.load(open('v46.json'))
sel=[8,17,18,19,45,46,68,70,330,337,1261,1262,1263,1267,1269,3735,3736,3962,4301]
liste=[a[j][0] for j in sel]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=liste
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();Z={}
for j,o in zip(sel,out.objects):
    if o is None:continue
    mat=np.array(o.matrix_world);m=o.evaluated_get(dg).data
    v=array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3]
    t=array(m.loop_triangles,'vertices',3)
    x,y,z=v.T
    idx=((x>-77)&(x< -3)&(y> -62)&(y< -15)|(x>23)&(x<56)&(y> -35)&(y<24))&(z<90)
    T=t[idx[t].any(1)]
    A,B=np.unique(T,return_inverse=True)
    Z[str(j)+'v']=v[A].astype('f')
    Z[str(j)+'t']=B.reshape(-1,3).astype('i')
    print(j,o.name,len(T))
np.savez_compressed('assises.npz',**Z)

