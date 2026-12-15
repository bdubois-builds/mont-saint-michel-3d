"""Reprojeter entre deux prises les points de la scène vus par la caméra.
La grille ne traverse ni les coupes de montage ni les objets occultants.
"""
import bpy,sys
from pathlib import Path
from mathutils import Vector as V
import numpy as np
base=Path(__file__).resolve().parent
sortie=Path(sys.argv[-1]) if sys.argv[-1].endswith('.npz') else Path('reperes.npz')
bpy.ops.wm.open_mainfile(filepath=str(base/'Roue-15s.blend'),use_scripts=False,load_ui=True)
s=bpy.context.scene
coord=[]
for a,b in ((1,144),(145,240),(241,360)):
    prec=[]
    for i in range(a,b+1):
        s.frame_set(i)
        dg=bpy.context.evaluated_depsgraph_get()
        c=s.camera;M=c.matrix_world.copy();inv=M.inverted();p=M.translation
        f=c.data.lens/c.data.sensor_width
        assert c.data.sensor_fit=='AUTO'
        for u,v,pt,o in prec:
            q=inv@pt
            if q.z>=0:continue
            nx=.5-q.x*f/q.z;ny=.5+q.y*f/q.z*2560/1072
            if nx<.02 or nx>.98 or ny<.04 or ny>.96:continue
            ok,hit,n,_,ob,_=s.ray_cast(dg,p,pt-p)
            if not ok or ob!=o or (pt-hit).length>.004:continue
            coord.append((i,u,v,nx,ny))
        prec=[]
        if i==b:continue
        for j in range(22):
            for k in range(10):
                u=(j+1)/23;v=(k+1)/11
                direction=M.to_3x3()@V((u-.5,(.5-v)*1072/2560,-f))
                ok,point,normal,_,o,_=s.ray_cast(dg,p,direction)
                if ok and abs(normal.dot(direction.normalized()))>.25:prec.append((u,v,point,o))
    print(a,b,len(coord),flush=True)
np.savez_compressed(sortie,coord=np.array(coord,dtype=np.float32))
