from inventaire import *
import json,re

def array(r,k,n=1,dtype='i'):
    a=np.empty(len(r)*n,dtype);r.foreach_get(k,a)
    return a if n==1 else a.reshape(-1,n)
def extraire(sc,nom):
    rects=[(119,149,-47,-12,4,30),(100,126,-104,-80,5,28),(118,150,22,51,6,40),(35,50,37,57,38,65),(77,92,15,34,27,51)]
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
            x,y,z=v.T;k=np.zeros(len(v),bool)
            for x1,x2,y1,y2,z1,z2 in rects:k|=(x>x1)&(x<x2)&(y>y1)&(y<y2)&(z>z1)&(z<z2)
            mi=array(m.loop_triangles,'vertices',3)
            sel=k[mi].any(1)
            if not sel.any():continue
            idx,j=np.unique(mi[sel].ravel(),return_inverse=True)
            n=str(len(noms));noms.append(o.name)
            Z[n+'v']=v[idx].astype('f');Z[n+'f']=j.reshape(-1,3).astype('i')
            Z[n+'i']=array(m.loop_triangles,'polygon_index')[sel]
            Z[n+'m']=array(m.polygons,'material_index')[Z[n+'i']].astype('i')
            print(n,o.name,len(j)//3,len(o.data.vertices),len(m.vertices),len(o.data.polygons),len(m.polygons),*np.round(v[idx].min(0),2),*np.round(v[idx].max(0),2),','.join(t.name for t in o.modifiers),sep='\t',file=f)
    Z['noms']=np.array(noms);np.savez_compressed(nom+'.npz',**Z);print(len(noms),'objets',nom)
if __name__=='__main__':extraire(charger(sys.argv[1]),sys.argv[2])
