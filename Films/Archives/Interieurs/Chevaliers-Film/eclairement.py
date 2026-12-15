"""Tracer la lumière solaire à travers le grand jour ouest et contrôler les caméras."""
import json, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from realiser import PLANS,pose,SOLEIL
bpy.ops.wm.open_mainfile(filepath=str(Path('Chevaliers-15s.blend').resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
inv=s.objects['Chevaliers • repère de la Merveille'].matrix_world.inverted()
pos=[None]
for i in range(1,361):
    s.frame_set(i)
    j,p,q,f=pose(i)
    m=inv@s.camera.matrix_world
    assert s.camera.name==PLANS[j][2] and (p-m.translation).length<.0001 and abs(q.dot(m.to_quaternion()))>.99999
    pos.append(dict(plan=j,eye=list(m.translation),rotation=list(m.to_quaternion()),lens=s.camera.data.lens))
Path('parcours.json').write_text(json.dumps(pos))
print('360 positions de caméra vérifiées',flush=True)
g=bpy.context.evaluated_depsgraph_get()
v=V(SOLEIL).normalized()
obstacles=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    M=inv@o.matrix_world
    x,y,z=list(zip(*[M@V(p) for p in o.bound_box]))
    if min(x)>-9 or min(y)>-6.3 or max(y)<-14.9 or min(z)>6.60+.382*(min(x)+28.324):continue
    bvh=BVHTree.FromObject(o,g)
    m=M.inverted()
    triple=(bvh.ray_cast,m,m.to_3x3()@v)
    if 'verrières' in o.name:
        if o.name.startswith('Ouest'):verre=triple
    else:obstacles.append(triple)
print(len(obstacles),'objets interceptés',flush=True)
carte=np.zeros((481,431),'f')
cast,m,u=verre
for j in range(481):
    for i in range(431):
        depart=V((-28.324,-10.665+.01*i,1.86+.01*j))-.56*v
        if cast(m@depart,u,1.)[0] is None:continue
        lim=20.
        for ray,A,b in obstacles:
            d=ray(A@depart,b,lim)[3]
            if d is not None:
                lim=d
                if lim<.63:break
        carte[j,i]=max(0.,lim-.56)
np.save('ombre.npy',carte)
print('Parcours libre',float(carte.mean()),float(carte.max()),float((carte>1.).mean()),flush=True)
assert carte.max()>10 and .35<(carte>1.).mean()<.85
