"""Courbes du sol géométrique du Mont pour l’atlas. Sans correction du fichier source."""
import json
from pathlib import Path
import numpy as np
import shapely as sh

def contours(xyz, tri, z):
    # Intersections des triangles avec le plan. Les extrémités sont recalées au millimètre.
    cote=xyz[:,2]-z
    d=cote[tri]
    t=tri[(d.min(axis=1)<0)&(d.max(axis=1)>=0)]
    if not t.size:
        return []
    a=t.ravel()
    b=np.roll(t,1,axis=1).ravel()
    choix=(cote[a]<0)!=(cote[b]<0)
    a,b=a[choix],b[choix]
    v=cote[a]/(cote[a]-cote[b])
    pts=xyz[a,:2]+(xyz[b,:2]-xyz[a,:2])*v[:,None]
    lignes=sh.linestrings(np.round(pts,3).reshape((-1,2,2)))
    q=sh.line_merge(sh.multilinestrings(lignes[sh.length(lignes)>0]))
    return [np.round(np.array(sh.simplify(l,.11).coords),2).tolist()
            for l in sh.get_parts(q) if l.length>1.8]

def relief(s):
    ob=s.objects['Versants et grève du Mont']
    mesh=ob.data
    xyz=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',xyz)
    m=np.array(ob.matrix_world)
    xyz=xyz.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    tri=np.empty(len(mesh.loop_triangles)*3,np.int32)
    mesh.loop_triangles.foreach_get('vertices',tri)
    tri=tri.reshape(-1,3)
    info={'source':ob.name,'courbes':{z:contours(xyz,tri,z) for z in [4.5,*range(5,71,5)]}}
    f=Path('Controle/relief.json')
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print('Courbes du Mont',f.stat().st_size,flush=True)
    return info

if __name__=='__main__':
    import sys,bpy
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    relief(bpy.context.scene)
