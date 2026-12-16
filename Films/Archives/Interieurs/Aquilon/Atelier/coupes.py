"""Extrait les intersections des maillages avant biseaux. Exécuter avec bpy."""
from pathlib import Path
import bpy,sys,json
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/"Atelier"))

bpy.ops.wm.open_mainfile(filepath=str(P/'Aquilon-et-Promenoir.blend'),use_scripts=False,load_ui=False)
scene=bpy.context.scene
inv=scene.objects['AQ • Repère du dallage'].matrix_world.inverted()
res={key:{} for key in ["sol","plan","coupe","travers","seuil"]}
for ob in scene.objects:
    if ob.type!="MESH":continue
    m=ob.data
    mat=np.asarray(inv@ob.matrix_world,dtype='d')
    pts=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',pts)
    pts=pts.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    ind=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',ind)
    tri=pts[ind.reshape(-1,3)]
    for key,axis,h in [("sol",2,.177),("plan",2,1.577),("coupe",1,.062),("travers",0,7.152),("seuil",1,-1.96)]:
        val=tri[:,:,axis]-h
        flag=(val.min(1)<0)&(val.max(1)>=0)
        if not np.any(flag):continue
        a=tri[flag];b=np.roll(a,-1,axis=1)
        s=a[:,:,axis]-h;t=b[:,:,axis]-h
        choice=(s<0)!=(t<0)
        norm=(s[choice]/(s[choice]-t[choice]))[:,None]
        xy=np.delete(a[choice]+norm*(b[choice]-a[choice]),axis,axis=1)
        res[key][ob.name]=np.around(xy.reshape(-1,4),4).tolist()
Path(sys.argv[1]).write_text(json.dumps(res))
print([(k,sum(len(q) for q in v.values())) for k,v in res.items()])
sc=bpy.data.scenes['18 • Aquilon • Traversée 32 s']
cam=sc.camera
courbes=[f for f in cam.animation_data.action.fcurves if f.data_path=='location']
assert len(courbes)==3
Path(sys.argv[1]).with_name('camera.json').write_text(json.dumps([[c.evaluate(t) for c in courbes] for t in range(1,sc.frame_end+1)]))
