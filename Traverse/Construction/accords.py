"""Accord des salles dont les épaisseurs de mur se superposaient."""
import bpy as b, numpy as np
import lueurs
from jonctions import *
def joindre(s):
 if s.get('Accords'):return
 lueurs.ajouter(s)
 anchor=b.data.objects["Axes • église abbatiale"].matrix_world
 inv=anchor.inverted()
 for ob in list(D.collections['Église haute'].all_objects):
  if ob.type!='MESH' or ob.name.startswith("Atmosphère"):continue
  T=inv@ob.matrix_world
  corners=np.array([list(T@Vector(v))for v in ob.bound_box])
  if corners[:,1].max()<13.9 or corners[:,2].min()>7.16:continue
  p=coords(ob)
  t=np.array(T)
  x,y,z=(p@t[:3,:3].T+t[:3,3]).T
  d=np.clip((y-13.94)/(18.82-13.94),0,1)*np.clip((7.16-z)/.63,0,1)*np.clip((1.56-x)*.55,0,1)
  if not d.any():continue
  d*=1.65
  vector=np.array(T.inverted().to_3x3())[:,1]
  p-=d[:,None]*vector
  if ob.data.users>1:ob.data=ob.data.copy()
  ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
  print('Mur commun',ob.name,round(d.max(),3))
 k.MATS=list(D.objects['Portail de la façade occidentale'].data.materials)
 m=k.Work()
 for i in range(3):
  x=-12.88+i*.43;z=.1765*(i+1)
  m.box(x+.008,x+.439,-9.601,9.601,-.02,z-.013,1)
 finish(m,D.collections['Portails et passage du cloître'],'Mortier • marche du transept',bevel=0)
 s['Accords']=True
