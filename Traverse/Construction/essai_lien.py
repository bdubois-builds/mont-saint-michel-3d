import bpy as b,os,sys,numpy as np
from mathutils import Vector as V
from pathlib import Path
WD=Path(__file__).resolve().parent;sys.path.insert(0,str(WD))
from crypte_lien import *
from crypte_nav import CHEMIN,sol
s=b.context.scene
ouvrir(s)
with b.data.libraries.load(str(WD/'Profondeurs.blend'),link=False) as (src,dst):
 dst.collections=['Les fondations • géométrie et lumières']
s.collection.children.link(dst.collections[0])
b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
issues={}
def check(p,kind,ob,v):
 name=kind+ob
 if name not in issues:issues[name]=(v,[round(t,3)for t in ih(*p)])
for p,q in zip(CHEMIN,CHEMIN[1:]):
 z=p[2]
 for x,y,_ in np.linspace(p,q,round((V(q)-V(p)).length/.051)+2):
  r=sol(x,y,z); assert r
  z=r[0]
  hit,pt,_,idx,ob,_=s.ray_cast(dg,V((x,y,z+.22)),(0,0,-1),distance=.59)
  if not hit or abs(z-pt.z)>.199:check((x,y,z),'Sol ',ob.name if ob else '',abs(z-pt.z))
  hit,pt,_,idx,ob,_=s.ray_cast(dg,V((x,y,z+.22)),(0,0,1),distance=1.71)
  if hit:check((x,y,z),'Plafond ',ob.name,pt.z-z)
print("Rapport des fondations",issues,flush=True)
assert not issues
