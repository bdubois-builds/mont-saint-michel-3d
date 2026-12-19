"""Outils de reprise V58. Toutes les cotes de chantier sont en mètres monde."""
import bpy, bmesh, json, random, math, hashlib, sys
from pathlib import Path as P
import numpy as np
from math import sin, cos, pi, tau, exp, sqrt, floor, hypot, atan2
from mathutils import Vector as V
from collections import Counter
D=P(__file__).resolve().parent
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=bpy.context.scene
assert len(s.objects)==7015,'La version de base doit être la V57.'
O=list(s.objects);M=list(bpy.data.materials)
C=bpy.data.collections.new("V58 • Raccords, parements et jardins")
s.collection.children.link(C)
rapport={};actions=set()
def note(k,**kw):
 rapport.setdefault(k,{}).update(kw)
 print(k,kw,flush=True)
def own(o):
 assert not o.library
 if o.data.library or o.data.users>1:o.data=o.data.copy()
 actions.add(o.name)
 return o.data
def xyz(o):
 a=np.empty(len(o.data.vertices)*3,'f')
 o.data.vertices.foreach_get('co',a)
 A=np.array(o.matrix_world)
 return a.reshape(-1,3)@A[:3,:3].T+A[:3,3]
def put(o,a):
 me=own(o); A=np.array(o.matrix_world.inverted())
 b=(a@A[:3,:3].T+A[:3,3]).astype('f')
 assert np.isfinite(b).all()
 me.vertices.foreach_set('co',b.ravel());me.update()
def mask(o,sel,nom):
 sel=np.flatnonzero(sel)
 assert len(sel)>0
 own(o)
 g=o.vertex_groups.new(name='V58 • '+nom);g.add(sel.tolist(),1.,'REPLACE')
 m=o.modifiers.new(g.name,'MASK');m.vertex_group=g.name;m.invert_vertex_group=True
 return len(sel)
def attr(o,name,vals):
 me=own(o)
 assert len(vals)==len(me.vertices)
 a=me.attributes.get(name) or me.attributes.new(name,'FLOAT','POINT')
 a.data.foreach_set('value',np.asarray(vals,dtype='f').ravel())
def matcopy(o,index,nom):
 slot=o.material_slots[index];m=slot.material.copy();m.name="V58 • "+nom+' · '+slot.material.name[-20:]
 slot.link='OBJECT';slot.material=m;actions.add(o.name);return m
def edit(o,nom,indices=None):
 for j,slot in enumerate(o.material_slots):
  if slot.material and (indices is None or slot.material in [M[i] for i in indices]):
   yield j,Sh(matcopy(o,j,nom))
class Sh:
 def __init__(self,m):
  self.m=m;m.use_nodes=True;self.t=m.node_tree
  self.bs=next(n for n in self.t.nodes if n.type=='BSDF_PRINCIPLED')
  self.pos=self.n('NewGeometry').outputs['Position']
 def n(self,k):
  a=self.t.nodes.new('ShaderNode'+k)
  i=len(self.t.nodes);a.location=(-1500+i%7*213,-1370-i//7*254)
  return a
 def set(self,p,u):
  if isinstance(u,bpy.types.NodeSocket):self.t.links.new(u,p)
  else:
   for l in list(p.links):self.t.links.remove(l)
   if p.type=='VECTOR' and isinstance(u,tuple) and len(u)==4:u=u[:3]
   p.default_value= (u,u,u,1.) if p.type=='RGBA' and isinstance(u,(int,float)) else u
 def val(self,n):
  p=self.bs.inputs[n]
  if p.is_linked:return p.links[0].from_socket
  return p.default_value if p.type=='VALUE' else tuple(p.default_value)
 def mul(self,p,q):return self.math('MULTIPLY',p,q)
 def add(self,p,q):return self.math('ADD',p,q)
 def math(self,k,p,q):
  a=self.n('Math');a.operation=k;self.set(a.inputs[0],p);self.set(a.inputs[1],q);return a.outputs[0]
 def vec(self,w,op='MULTIPLY',v=None):
  a=self.n('VectorMath');a.operation=op;self.set(a.inputs[0],v if v is not None else self.pos);self.set(a.inputs[1],w);return a.outputs[0]
 def map(self,q,x,y,a,b):
  n=self.n('MapRange');n.clamp=True
  for i,t in enumerate((q,x,y,a,b)):self.set(n.inputs[i],t)
  return n.outputs[0]
 def z(self):
  n=self.n('SeparateXYZ');self.set(n.inputs[0],self.pos);return n.outputs[2]
 def noise(self,scale,w=None,detail=4):
  n=self.n('TexNoise');self.set(n.inputs[0],self.pos if w is None else self.vec(w))
  n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.624
  return n.outputs['Fac']
 def mix(self,t,a,b,k='MIX'):
  n=self.n('MixRGB');n.blend_type=k
  for i,c in enumerate((t,a,b)):self.set(n.inputs[i],c)
  return n.outputs[0]
 def field(self,key):
  n=self.n('Attribute');n.attribute_name=key;return n.outputs['Fac']
 def base(self):return self.val('Base Color')
 def col(self,c):self.set(self.bs.inputs['Base Color'],c)
 def tint(self,c,t=1.):self.col(self.mix(t,self.base(),c,'MULTIPLY'))
 def rug(self,r):self.set(self.bs.inputs['Roughness'],r)
 def bump(self,q,h=.002,strength=.34):
  n=self.n('Bump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=h;self.set(n.inputs['Height'],q)
  if self.bs.inputs['Normal'].is_linked:self.set(n.inputs['Normal'],self.val('Normal'))
  self.set(self.bs.inputs['Normal'],n.outputs[0])
def mat(n,c,r=.75,amp=.16,scale=7,h=.001,metal=0.,dir=None):
 m=bpy.data.materials.new('V58 • '+n);m.diffuse_color=(*c,1.)
 b=Sh(m);b.rug(r);b.bs.inputs['Metallic'].default_value=metal
 q=b.noise(scale,dir)
 b.col(b.mix(b.map(q,.24,.75,0.,1.),tuple(v*(1-amp)for v in c)+(1.,),tuple(v*(1+amp) for v in c)+(1.,)))
 if h:b.bump(b.noise(99),h)
 return m
class Lot:
 def __init__(self,nom):
  self.nom='V58 • '+nom;self.pts=[];self.faces=[];self.ids=[];self.lib={}
 def verts(self,p):
  i=len(self.pts);self.pts.extend(map(tuple,p));return i
 def f(self,ix,m):
  self.faces.append(tuple(ix));self.ids.append(self.lib.setdefault(m,len(self.lib)))
 def face(self,pts,m):
  j=self.verts(pts);self.f(range(j,j+len(pts)),m)
 def tube(self,rings,m,caps=True):
  n=len(rings[0]);l=self.verts([p for r in rings for p in r]);e=l+n*(len(rings)-1)
  for i in range(l,e,n):
   for j in range(n):
    x=i+j;y=i+(j+1)%n
    self.f([x,y,y+n,x+n],m)
  if caps:self.f(reversed(range(l,l+n)),m);self.f(range(e,e+n),m)
 def beam(self,p,q,w,h,m,up=Z):
  p,q=V(p),V(q);a=(q-p).normalized();b=up.cross(a)
  if b.length<.001:b=Y.copy()
  b.normalize();c=a.cross(b)*(.5*h);b*=w*.5
  self.tube([[v-b-c,v+b-c,v+b+c,v-b+c] for v in (p,q)],m)
 def make(self,bevel=0):
  me=bpy.data.meshes.new(self.nom);me.from_pydata(self.pts,[],self.faces)
  for m in self.lib:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.array(self.ids,'i'));me.update()
  assert len(me.polygons)>0 and not me.validate(),self.nom
  o=bpy.data.objects.new(self.nom,me);C.objects.link(o)
  if bevel:chanfrein(o,bevel)
  actions.add(o.name)
  return o
def chanfrein(o,d):
 b=o.modifiers.new('Arris • usure des arêtes','BEVEL');b.width=d;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.6
def clamp(x):return min(1.,max(0.,x))

