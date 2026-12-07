"""Reprises géométriques locales. À appeler sur la scène d’origine du bourg."""
import numpy as np

def construire(scene):
 import bpy
 if scene.get('Reprises village'):return
 bpy.context.window.scene=scene
 dg=bpy.context.evaluated_depsgraph_get()
 for obj in scene.objects:
  name=obj.name
  if obj.type!='MESH':continue
  fen='Baies   ·   Maison.020' in name or 'Baies   ·   Maison.025' in name
  pav=name.startswith(('Marches • pierres','Moellons • Murets','Moellons • Pavés','Murets,','Pavés des venelles','Pavés et marches','Sur les rives','Versants et grève','Pierres de rive'))
  if not fen and not pav:continue
  mat=np.array(obj.evaluated_get(dg).matrix_world)
  me=obj.data;n=len(me.vertices)
  if not n:continue
  v=np.empty((n,3),'f');me.vertices.foreach_get('co',v.ravel())
  co=np.asarray(np.einsum('ik,jk->ij',v,mat[:3,:3])+mat[:3,3])
  x,y,z=co.T
  def fl(t):
   a=np.clip(t,0,1);return a*a*(3-2*a)
  if fen:
   # En fond de venelle, les encadrements suivent un relief plus mince
   # que les baies larges de la Grande Rue. Les deux façades restent en place.
   dx,dy=x-93.562,y+56.811
   t=dx*.872-dy*.48948;d=dx*.48948+dy*.872
   val=.58*np.sign(d)*np.clip(.37-abs(d),0,.16)*fl((12-t)/.6)*fl(t/.5)
   val*=fl((20.-z)/2.)
   x+=.48948*val;y+=.872*val
  else:
   # Redistribuer 10 cm de hauteur de la dernière marche sur le replat.
   dx,dy=x-58.963,y-63.694
   t=dx*.977+dy*.213;d=-dx*.213+dy*.977
   val=.102*fl((z-38.010)/.194)*fl((39.10-z)/.61)*fl((t+2.23)/2.15)*fl((.95-t)/.71)*fl((2.56-abs(d))/.67)
   z-=val
  hit=np.flatnonzero(abs(val)>1.e-6)
  if not len(hit):continue
  if me.users>1:obj.data=me=me.copy()
  v[hit]=np.einsum('ik,jk->ij',co[hit]-mat[:3,3],np.linalg.inv(mat[:3,:3]))
  assert np.isfinite(v[hit]).all()
  me.vertices.foreach_set('co',v.ravel());me.update()
  print('Reprise',name,len(hit),round(float(abs(val).max()),3))
 scene['Reprises village']=True
