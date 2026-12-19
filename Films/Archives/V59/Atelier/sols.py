"""Échantillonner les obstacles autour des 327 stations signalées et du moulin."""
from commun import *
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from voies import voies
import zlib,base64
sfile=P(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(sfile),load_ui=False,use_scripts=False)
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
a=lire('Controle/parcours.json')
traces, xyz, tang, largeurs, route, longueurs = voies()
x0,y0=-123.,-58.
pas=.05
Y,X=np.mgrid[0:380,0:400]
G=np.column_stack((x0+pas*X.flatten(),y0+pas*Y.flatten(),np.full(X.size,18.55)))
sel=np.array([traces[i]['id']=='w41667881' for i in route])
st=xyz[sel]
dist,ix=cKDTree(st[:,:2]).query(G[:,:2])
A=G.copy()
A[:,2]=st[ix,2];A=A[dist<1.68];index=np.flatnonzero(dist<1.68)
q=[];ranges=[]
for i in sorted(map(int,a['detail'])):
 v=xyz[i];u=tang[i];n=np.array([-u[1],u[0],0]);w=np.array([u[0],u[1],0])
 mini=len(q)
 for d in np.arange(-1.2,1.21,.03):
  if abs(d)<largeurs[i]*.49 or sel[i]:q.append(v+n*d)
 for d in [.01,.02,.035,.05]:
  for j in range(8):q.append(v+(cos(j*.78539816)*w+sin(j*.78539816)*n)*d)
 ranges.append((i,mini,len(q)))
p=np.vstack([q,G,A])
print('Sondes',len(p),flush=True)
noms=[];pos=p[:,:2]
kt=cKDTree(pos)
dz=np.full(len(p),-2.0);nz=np.zeros(len(p));ident=np.full(len(p),-1)
for o in s.objects:
 if not o.visible_get() or o.type!='MESH' or o.hide_render:continue
 b=o.evaluated_get(dg)
 M=b.matrix_world.copy()
 boite=np.array([M@Vector(k)for k in b.bound_box])
 lo=boite.min(axis=0)-[.0001,.0001,1.80];hi=boite.max(axis=0)+[.0001,.0001,.74]
 H=kt.query_ball_point(((lo+hi)/2)[:2],np.linalg.norm((hi-lo)[:2])*.501)
 if not H:continue
 H=np.asarray(H)
 H=H[np.all((lo<p[H])&(p[H]<hi),axis=1)]
 if not len(H):continue
 u=M.inverted_safe()
 z=u.to_3x3()@Vector((0,0,-1))
 T=u.to_3x3().transposed()
 bv=BVHTree.FromObject(o,dg)
 k=len(noms);noms.append(o.name)
 for i in H:
  src=Vector(p[i]);src.z+=1.80
  h,t,_,_=bv.ray_cast(u@src,z,2.54*z.length)
  if h is None:continue
  d=(M@h).z-p[i,2]
  if d>dz[i]:dz[i]=d;nz[i]=abs((T@t).normalized().z);ident[i]=k
 del bv
print('Objets',len(noms),flush=True)
tab=np.column_stack([np.rint(dz*10000),np.rint(nz*1000),ident]).astype('<i2')
def encoder(x):return base64.b64encode(zlib.compress(x.tobytes())).decode()
ecrire('Controle/sols.json',dict(origine=[x0,y0],pas=pas,dimensions=[380,400],noms=noms,sondes=ranges,points=encoder(p[:len(q)].astype('<f4')),donnees=encoder(tab),indices=encoder(index.astype('<i4')),z=encoder(A[:,2].astype('<f4'))))
print('FIN',flush=True)
