"""Subdivision des relevés par plans, suivie d’un masque de faces désactivable."""
import bmesh
from degager import *
from repere import T
def couper(o,plans):
    me=o.data
    assert not me.library and me.users==1
    M=np.asarray(o.matrix_world);N=np.linalg.inv(M)
    bm=bmesh.new();bm.from_mesh(me)
    for k,b in plans:
        p=np.zeros(3);p[k]=b
        orig=N[:3,:3]@monde(p)+N[:3,3]
        norm=M[:3,:3].T@T[:,k];norm/=np.linalg.norm(norm)
        geo=list(bm.verts)+list(bm.edges)+list(bm.faces)
        bmesh.ops.bisect_plane(bm,geom=geo,dist=.000006,plane_co=orig,plane_no=norm)
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
def parties(o,inf,sup):
    couper(o,[(k,p[k]) for k in range(3) for p in (inf,sup)])
    q=local(pts(o));return (q>inf).all(1)&(q<sup).all(1)

def pignon(o):
    from nef_est import origine,N,U
    M=np.asarray(o.matrix_world);N0=np.linalg.inv(M);bm=bmesh.new();bm.from_mesh(o.data)
    e=np.array([0,0,1])
    x=np.r_[U,0];d=np.r_[N,0]
    for normal,h in [(e,87.58),(d,-.307),(x,-5.36),(x,5.327)]:
        orig=N0[:3,:3]@monde(np.r_[origine,0]+normal*h)+N0[:3,3]
        norm=M[:3,:3].T@T@normal;norm/=np.linalg.norm(norm)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000006,plane_co=orig,plane_no=norm)
    bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
