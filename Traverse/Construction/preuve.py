import numpy as np,sys,ctypes as ct,bpy as b,os
sys.path.insert(0,'.')
from espace import *
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
lib=ct.CDLL(os.path.abspath("passages.so"))
p=ct.c_void_p;i=ct.c_int
lib.park.argtypes=[i,p];lib.scan.argtypes=[i,i,p,p,p,p,p]
data=np.load('trajet.npz')
points=data['xyz'];labels=data['nom'].tolist()
import sequence
# Test des centres des images et du chemin réel de la caméra, entre les images.
cs=[]
for j in range(4*(sequence.FRAMES-1)+1):
 pos,*_=sequence.pose(j/(4*sequence.FPS))
 cs.append((pos[0],pos[1],pos[2]-1.63))
points=np.vstack((points,np.array(cs)))
labels+=['Caméra']*len(cs)
if os.getenv("ETENDRE"):
 import zones,lueurs
 lueurs.ajouter(s);b.context.view_layer.update()
 points=zones.etendre(points,labels)
names=[]
height=np.full(len(points),-99.)
found=np.full(len(points),-1,'i')
obstacle=np.full_like(found,-1)
lib.park(len(points),points.ctypes.data)
def visit(c,hidden):
 if hidden or c.hide_render:return
 for o in c.objects:
  if not o.hide_render and o.type=='MESH' and not o.name.startswith('Atmosphère'):yield o
 for child in c.children:yield from visit(child,False)
for o in set(visit(s.collection,False)):
 eo=o.evaluated_get(dg)
 mat=np.asarray(eo.matrix_world)
 bbox=np.asarray(eo.bound_box)@mat[:3,:3].T+mat[:3,3]
 if np.any(bbox.min(0)>[156,155,83]) or np.any(bbox.max(0)<[-135,-367,5.6]):continue
 m=eo.data
 if not m.vertices:continue
 v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get("co",v)
 w=np.ascontiguousarray(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3],dtype='d')
 m.calc_loop_triangles()
 arr=np.empty(3*len(m.loop_triangles),'i');m.loop_triangles.foreach_get("vertices",arr)
 names.append(o.name)
 lib.scan(len(names)-1,len(arr)//3,*[v.ctypes.data for v in (arr,w,height,found,obstacle)])
print("Maillages examinés",len(names),"positions",len(points),"dont caméra",len(cs))
names.append('absence')
for var,sel in [(obstacle,obstacle>=0),(found,height<-.245)]:
 ids=np.flatnonzero(sel)
 print('OBSTACLES' if var is obstacle else 'SOLS ABSENTS',len(ids))
 seen={}
 for j in ids:
  key=names[var[j]],labels[j]
  seen.setdefault(key,[]).append(j)
 for key,js in seen.items():
  print(key,len(js),[(np.round(points[j],3).tolist(),tuple(round(t,3)for t in eglise(*points[j,:2])),round(height[j],3))for j in js[:1]+js[len(js)//2:len(js)//2+1]])
print('Écarts au sol en m · médiane, 95e et max',np.percentile(abs(height),[50,95,100]))
if os.getenv("ETENDRE"):
 s1=(height<-.245)|(obstacle>=0);np.savez_compressed("impasses.npz",p=points[s1],k=np.array(labels)[s1],obj=np.array(names)[obstacle[s1]])
np.savez_compressed("ecarts.npz",h=height,w=found,b=obstacle,o=names)
assert (obstacle==-1).all() and height.min()>=-.245
