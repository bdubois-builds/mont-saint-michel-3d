import bpy as b,sys, os
import numpy as np
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(__file__))
import degre_nav as N
from collections import defaultdict
def test(scene,d=.32,report=True,ctx=False):
 graph=b.context.evaluated_depsgraph_get()
 checks=list(N.marches())+list(N.marches(N.PARVIS))
 for x in np.arange(-15.4,81.8,d):
  for y in np.arange(-25.,8.,d):
   p=float(x),float(y);k=N.key(*p)
   for a,bh,l,h,label in N.grid.get(k,[]):
    if not N.inside(p,a,bh):continue
    if any(N.block(p,*o) for o in N.obs.get(k,[])):break
    checks.append(N.world(p,N.height(p,a,bh,l,h)))
    break
 checks=[p for p in checks if not (N.local(*p[:2])[0]>0 and N.local(*p[:2])[1]>=N.U-.132 and p[2]>80)]
 xyz=np.array(checks);up=V((0,0,1.))
 above=defaultdict(list);fcount=0;ns=0
 floors=np.zeros(len(checks),dtype='i4')
 for o in scene.objects:
  if o.type!='MESH' or not len(o.data.polygons) or o.hide_render:continue
  w=o.matrix_world
  box=np.asarray(o.bound_box)@np.asarray(w.to_3x3()).T+np.asarray(w.translation)
  l,h=box.min(0),box.max(0)
  if np.any(l>(52.,21.,85.)) or np.any(h<(-44.,-32.,53.)):continue
  j=np.where(np.all((xyz>=l-(0,0,2.21))&(xyz<=h+(0,0,.32)),axis=1))[0]
  if not len(j):continue
  inv=w.inverted();v=inv.to_3x3()@up
  for i in j:
   p=xyz[i];r=inv@V(p)
   ok,hit,n,idx=o.ray_cast(r+v*.205,v,distance=v.length*1.825,depsgraph=graph)
   if ok:above[o.name].append((i,N.local(p[0],p[1]),(w@hit).z))
   for h0 in (.38,1.54):
    coll,hit,n,index=o.closest_point_on_mesh(r+v*h0,distance=v.length*.125,depsgraph=graph)
    if coll:
     above[o.name+' proximité'].append((i,N.local(p[0],p[1]),(w@hit).z));break
   if floors[i]==0:
    ok,hit,n,idx=o.ray_cast(r+v*.202,-v,distance=v.length*.414,depsgraph=graph)
    if ok:floors[i]=1
 if report:
  print('Surface',len(checks),'au sol',floors.sum(),'échecs',len(checks)-floors.sum(),flush=True)
  for i in np.where(floors==0)[0][::max(1,sum(floors==0)//8)]:
   p=xyz[i]; print('pas de sol',[round(x,2)for x in N.local(*p[:2])],round(p[2],3))
  for name,a in above.items():
   print(name,len(a),[tuple(round(k,2)for k in (*p,h))for i,p,h in a[::max(1,len(a)//8)]])
 assert not above and np.all(floors),'Obstacles ou sols manquants'
 return above,xyz,floors
if __name__=='__main__':
 s=b.data.scenes.get('Ateliers • Jour') or b.context.scene
 b.context.window.scene=s
 if 'L’ascension • Châtelet et Grand Degré' not in b.data.collections:
  import degre
  degre.construire(s)
 N.test()
 test(s,.08)
