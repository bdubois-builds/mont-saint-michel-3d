"""Relever l'encombrement des mailles dans le repère HT du master."""
import bpy,sys,numpy as np,math,os,collections,json,csv
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def fixe(o):
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def ouvrir(src):
    bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),load_ui=False,use_scripts=False)
    def scene(n):return next(s for s in bpy.data.scenes if s.name.startswith(n+' •'))
    master,visite=scene('00'),scene('27')
    H=fixe(visite.objects['HT • Repère des Hôtes'])
    print('HT',H,flush=True)
    return master,visite,H.inverted()
def geometrie(o,T,tri=False):
    me=o.data
    M=np.array(T@fixe(o))
    vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
    v=vs.reshape((-1,3))@M[:3,:3].T+M[:3,3]
    if not tri:return v
    t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
    return v,t.reshape(-1,3)
def boite(o,T):
    bb=np.array(o.bound_box)
    if np.all(bb==-1):return geometrie(o,T)
    M=np.array(T@fixe(o))
    return bb@M[:3,:3].T+M[:3,3]
if __name__=='__main__':
    master,visite,T=ouvrir(sys.argv[1])
    print(len(master.objects),len(visite.objects))
    with (root/'Emprises.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['Objet','Collections','Master','Visite','Masqué','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','Sommets'])
        m=set(master.objects);v=set(visite.objects)
        for o in sorted(m|v,key=lambda x:x.name):
            if o.type!='MESH' or not len(o.data.vertices):continue
            A=boite(o,T)
            w.writerow([o.name,'|'.join(c.name for c in o.users_collection),int(o in m),int(o in v),int(o.hide_render),*np.round([*A.min(0),*A.max(0)],3),len(o.data.vertices)])
    print('fin',flush=True)
