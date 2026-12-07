import bpy,sys,numpy as np
sys.path.insert(0,'.')
from jonctions import relatif,mondiaux
from mathutils.bvhtree import BVHTree
from espace import *
def index(prefix):
 v=[];t=[]
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or not ob.name.startswith(prefix):continue
  m=ob.data
  m.calc_loop_triangles()
  tris=np.empty(3*len(m.loop_triangles),np.int32);m.loop_triangles.foreach_get("vertices",tris)
  p=relatif(mondiaux(ob))
  ts=tris.reshape(-1,3)
  inside=(p[:,0]<-35.)&(p[:,0]>-72.6)&(p[:,2]>-2.1)&(p[:,2]<2.551)
  ts=ts[inside[ts].any(1)]
  t.extend((ts+len(v)).tolist());v.extend(p.tolist())
 return BVHTree.FromPolygons(v,t,all_triangles=True)
t=index(('Parvis de l’Ouest','Terrasse • dallage'))
obs=index(('Parapets de la terrasse','Terrasse • bâtiments','Façade occidentale','Merveille ouest','Tribunes et bâtiments','Échauguette'))
pas=.08
a=np.full((426,466),32767,np.int16)
for j,i in np.ndindex(a.shape):
 x=-72+i*pas;y=-13.2+j*pas
 v=t.ray_cast((x,y,.3),(0,0,-1),2.)[0]
 if v is None: continue
 if obs.ray_cast((x,y,v.z+.08),(0,0,1),1.90)[0] is not None:continue
 a[j,i]=round(v.z*1000)
bad=a==32767
for i in range(-4,5):
 for j in range(-4,5):
  if i*i+j*j<=14:a[np.roll(bad,(i,j),(0,1))]=32767
np.savez_compressed('parvis.npz',a=a)
print('Terrasse',np.sum(a!=32767),[(x/10,a[154,round((72+x/10)/pas)])for x in range(-620,-358,5)])
