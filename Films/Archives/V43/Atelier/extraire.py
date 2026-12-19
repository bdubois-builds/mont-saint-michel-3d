from inventaire import *
import json,re

def array(r,k,n=1,dtype='i'):
    a=np.empty(len(r)*n,dtype);r.foreach_get(k,a)
    return a if n==1 else a.reshape(-1,n)
def extraire(sc,nom):
    rects=[(32,62,15,56,30,95)]
    def ok(p,q):
        return any(all(p[j]<b[j*2+1] and q[j]>b[j*2]for j in range(3))for b in rects)
    dg=bpy.context.evaluated_depsgraph_get();Z={};noms=[]
    with open(nom+'.tsv','w')as f:
        for o in objets(sc):
            if o.type!='MESH':continue
            mat=np.array(o.matrix_world);a=np.array(o.bound_box)@mat[:3,:3].T+mat[:3,3]
            if not ok(a.min(0),a.max(0)):continue
            m=o.evaluated_get(dg).data
            if len(m.polygons)==0:continue
            v=array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3]
            x,y,z=v.T
            mi=array(m.loop_triangles,'vertices',3)
            sel=np.ones(len(mi),bool)
            for xyz,start,end in ((x,32,62),(y,15,56),(z,30,95)):
                sel&=(xyz[mi].max(1)>start)&(xyz[mi].min(1)<end)
            if not sel.any():continue
            idx,j=np.unique(mi[sel].ravel(),return_inverse=True)
            n=str(len(noms));noms.append(o.name)
            Z[n+'v']=v[idx].astype('f');Z[n+'f']=j.reshape(-1,3).astype('i')
            Z[n+'i']=array(m.loop_triangles,'polygon_index')[sel]
            Z[n+'m']=array(m.polygons,'material_index')[Z[n+'i']].astype('i')
            print(n,o.name,len(j)//3,len(o.data.vertices),len(m.vertices),len(o.data.polygons),len(m.polygons),*np.round(v[idx].min(0),2),*np.round(v[idx].max(0),2),','.join(t.name for t in o.modifiers),sep='\t',file=f)
    Z['noms']=np.array(noms);np.savez_compressed(nom+'.npz',**Z);print(len(noms),'objets',nom)
if __name__=='__main__':extraire(charger(sys.argv[1]),sys.argv[2])
