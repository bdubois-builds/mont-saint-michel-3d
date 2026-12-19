"""Recoupe locale de parements, portes et terrains ouverts sans opération booléenne volumique."""
import bmesh
import numpy as np
from mathutils import Vector

def boite(centre,x,y,dimensions):
    def dirxy(v):return Vector((v[0],v[1],0)).normalized()
    i=dirxy(x)*(dimensions[0]/2);j=dirxy(y)*(dimensions[1]/2)
    c=Vector(centre)
    return prisme([c-i-j,c+i-j,c+i+j,c-i+j],c.z-dimensions[2]/2,c.z+dimensions[2]/2)

def prisme(poly,bas,haut):
    assert haut>bas
    v=np.array([p[:2] for p in poly],dtype=np.float64)
    if np.allclose(v[0],v[-1]):v=v[:-1]
    plans=[(np.array([0,0,1.]),haut),(np.array([0,0,-1.]),-bas)]
    for a,b in zip(v,np.roll(v,-1,axis=0)):
        dx,dy=b-a
        n=np.array([dy,-dx])/np.linalg.norm(b-a)
        if (v.mean(axis=0)-a)@n>0:n=-n
        assert np.max((v-a)@n)<.0001,'Contour non convexe'
        plans.append((np.r_[n,0.],a@n))
    return (np.r_[v.min(0),bas],np.r_[v.max(0),haut],plans)

def partage(pts,N,d):
    ds=[p@N-d for p in pts]
    if min(ds)>=-1e-6:return pts,[]
    if max(ds)<=1e-6:return [],pts
    ext=[];inter=[]
    for i,(q,b) in enumerate(zip(pts,ds)):
        p,a=pts[i-1],ds[i-1]
        if (a>1e-6 and b<-1e-6)or(a<-1e-6 and b>1e-6):
            r=p+(q-p)*(a/(a-b))
            ext.append(r);inter.append(r)
        if b>=-1e-6:ext.append(q)
        if b<=1e-6:inter.append(q)
    return ext,inter

def soustraire(ps,planes):
    dehors=[];partie=ps
    for n,d in planes:
        ext,partie=partage(partie,n,d)
        if len(partie)<3:return [ps]
        if len(ext)>2:dehors.append(ext)
    return dehors

def tailler(o,volumes):
    m=o.data
    if not volumes or not m.polygons:return 0
    M=np.array(o.matrix_world)
    co=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',co)
    xyz=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    idx=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',idx)
    starts=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_start',starts)
    mini=np.minimum.reduceat(xyz[idx],starts,axis=0)
    maxi=np.maximum.reduceat(xyz[idx],starts,axis=0)
    candidats={}
    for mi,ma,plans in volumes:
        for i in np.flatnonzero((mini<ma).all(1)&(maxi>mi).all(1)):
            candidats.setdefault(int(i),[]).append(plans)
    if not candidats:return 0
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
    faces=[(bm.faces[i],plans)for i,plans in candidats.items()]
    inv=np.linalg.inv(M)
    changements=0
    # Ne raccorder les coupes qu'au sein d'une même face pour conserver les îlots UV.
    for f,plans in faces:
        poly=[xyz[v.index] for v in f.verts]
        restes=[poly]
        for clip in plans:
            restes=[r for ps in restes for r in soustraire(ps,clip)]
        if len(restes)==1 and restes[0] is poly:continue
        memo={tuple(p.round(6)):v for v,p in zip(f.verts,poly)}
        for ps in restes:
            verts=[]
            for p in ps:
                cle=tuple(p.round(6))
                if cle not in memo:
                    memo[cle]=bm.verts.new(inv[:3,:3]@p+inv[:3,3])
                if memo[cle] not in verts:verts.append(memo[cle])
            if len(verts)<3 or bm.faces.get(verts):continue
            nf=bm.faces.new(verts,f)
            nf.normal_update()
            if nf.calc_area()<1e-11:
                bm.faces.remove(nf);continue
            nf.copy_from_face_interp(f,True)
            nf.material_index=f.material_index
        bm.faces.remove(f)
        changements+=1
    if changements:
        bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
        bm.normal_update();bm.to_mesh(m);m.update()
    bm.free()
    return changements

