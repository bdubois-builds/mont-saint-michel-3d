"""Rayons en mètres dans un extrait du maillage évalué, index des objets préservé."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

class Secteur:
    def __init__(self,s,bas,haut):
        dg=bpy.context.evaluated_depsgraph_get()
        mini=np.array(bas);maxi=np.array(haut)
        vs=[];fs=[];self.objs=[];self.starts=[]
        for o in s.objects:
            if o.type not in ('MESH','CURVE','SURFACE','FONT') or o.hide_render or not o.visible_get():continue
            e=o.evaluated_get(dg)
            M=np.array(e.matrix_world)
            b=np.array(e.bound_box)@M[:3,:3].T+M[:3,3]
            if (b.max(0)<mini).any() or (b.min(0)>maxi).any():continue
            mesh=e.data if o.type=='MESH' else e.to_mesh()
            try:
                n=len(mesh.vertices)
                if not n or not len(mesh.polygons):continue
                # Réduction par boîte englobante puis par triangle, y compris les pans traversants.
                pts=np.empty(3*n,np.float32);mesh.vertices.foreach_get('co',pts)
                xyz=pts.reshape(-1,3)@M[:3,:3].T+M[:3,3]
                sel=np.arange(n,dtype=np.int32)
                faces=np.empty(3*len(mesh.loop_triangles),np.int32)
                mesh.loop_triangles.foreach_get('vertices',faces)
                tris=faces.reshape(-1,3)
                ok=np.ones(len(tris),bool)
                for j in range(3):
                    val=xyz[:,j][tris]
                    ok&=(val.max(1)>=mini[j]) & (val.min(1)<=maxi[j])
                if not ok.any():continue
                self.starts.append(len(fs));self.objs.append(o.name)
                sel,ind=np.unique(tris[ok].ravel(),return_inverse=True)
                fs.extend((ind.reshape(-1,3)+len(vs)).tolist())
                vs.extend(xyz[sel].tolist())
            finally:
                if o.type!='MESH':e.to_mesh_clear()
        self.b=BVHTree.FromPolygons(vs,fs,all_triangles=True)
        print('Secteur',len(self.objs),'objets,',len(fs),'triangles',flush=True)

    def rayon(self,p,d,l=100):
        import bisect
        q,n,i,t=self.b.ray_cast(Vector(p),Vector(d),l)
        if i is None:return None,None,None
        return q,self.objs[bisect.bisect_right(self.starts,i)-1],t

