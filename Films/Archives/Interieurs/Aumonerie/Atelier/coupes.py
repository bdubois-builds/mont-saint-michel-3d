"""Extrait les intersections des maillages avant biseaux. Exécuter avec bpy."""
from pathlib import Path
import bpy,sys,json
import numpy as np
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P/'Aumonerie.blend'),use_scripts=False,load_ui=False)
scene=bpy.context.scene
inv=scene.objects['AU • Repère de l’Aumônerie'].matrix_world.inverted()
res={key:{} for key in ["sol","plan","coupe","travers","seuil"]}
for ob in scene.objects:
    if ob.type!='MESH':continue
    m=ob.data
    mat=np.asarray(inv@ob.matrix_world,dtype='d')
    pts=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',pts)
    pts=pts.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    ind=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',ind)
    tri=pts[ind.reshape(-1,3)]
    for key,axis,h in [("sol",2,.189),("plan",2,1.743),("coupe",1,.043),("travers",0,19.88),("seuil",1,1.591)]:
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
