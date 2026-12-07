"""Obstacle sondé verticalement. Exécution dans le fichier Profondeurs.blend."""
from pathlib import Path
import sys,bpy as b,os,numpy as np,hashlib
from collections import deque
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
WD=Path(__file__).resolve().parent;sys.path.insert(0,str(WD))
from crypte_lien import ih,h,ZH,ZC,c
s=b.context.scene
def tree(floor):
 vv=[];pp=[]
 for ob in s.objects:
  if ob.type!='MESH' or bool(ob.get("sol"))!=floor:continue
  d=ob.data;n=len(vv);d.calc_loop_triangles()
  xyz=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',xyz)
  ang=np.array(ob.matrix_world)
  pos=xyz.reshape(-1,3)@ang[:3,:3].T+ang[:3,3]
  tris=np.empty(3*len(d.loop_triangles),np.int32)
  d.loop_triangles.foreach_get("vertices",tris)
  vv.extend(np.array(ih(*pos.T)).T.tolist())
  pp.extend((tris.reshape(-1,3)+n).tolist())
 return BVHTree.FromPolygons(vv,pp,all_triangles=True)
wall=tree(False);floor=tree(True)
# Un étage inférieur, un étage supérieur sur les deux volées superposées.
x0,y0,d=14.,-42.,.064
X=np.arange(x0,52,d);Y=np.arange(y0,10,d)
heights=np.full((2,len(Y),len(X)),32767,dtype=np.int16)
up,down=V((0,0,1)),V((0,0,-1))
for j,y in enumerate(Y):
 for i,x in enumerate(X):
  stair=17.75<x<32.1 and -8.55<y<-1.875
  ext=abs(x-19.11)<.846 and -1.95<y<1.19
  for k in ([0,1] if stair or ext else [0]):
   if k and ext:z=9.0
   else:
    if k and not (stair or ext):continue
    if not k and stair and y< -6.31 and x>=24.25:continue
    alt=9.22 if k else 2.56
    p,_,_,_=floor.ray_cast(V((x,y,alt)),down,10)
    if p is None:continue
    z=p.z
    if k and z<2.42:continue
    if z<-0.013:continue
   if wall.ray_cast(V((x,y,z+.055)),up,1.883)[0] is not None:continue
   if floor.ray_cast(V((x,y,z+.205)),up,1.736)[0] is not None:continue
   heights[k,j,i]=round(z*1000)
# Récupération des mêmes paliers partagés entre grilles
for layer in [0,1]:
 H=heights[layer]
 mask=H<32767
 mask2=mask.copy()
 for di in range(-4,5):
  for dj in range(-4,5):
   if di*di+dj*dj>12:continue
   shift=np.roll(heights,[dj,di],axis=(1,2))
   mask2&=((np.abs(shift.astype(np.int32)-H)<330).any(axis=0))
 H[~mask2]=32767
seed=1,round((-4.64-y0)/d),round((19.11-x0)/d)
assert heights[seed]<32767
good=np.zeros(heights.shape,dtype=bool);todo=deque([seed]);good[seed]=True
while todo:
 p=todo.popleft();t=int(heights[p]);k,j,i=p
 for l in [0,1]:
  for q in [(l,j,i+1),(l,j+1,i),(l,j,i-1),(l,j-1,i)]:
   if not good[q] and abs(t-int(heights[q]))<202:
    good[q]=True;todo.append(q)
print("Sonde",good.sum(),(heights<32767).sum())
heights[~good]=32767
np.savez_compressed(WD/"crypte.npz",height=heights,d=d,x=x0,y=y0,hash=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest())
