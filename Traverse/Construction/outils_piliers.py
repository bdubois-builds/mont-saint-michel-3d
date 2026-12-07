"""Dallage, voûtes cintrées et préau. Unités en mètres dans le repère local du cloître."""
import bpy as b
from math import pi,cos,sin,tau
import random
from mathutils import Vector as V

P=[V(t) for t in ((-9.878,-7.695),(11.227,-6.001),(11.227,7.611),(-9.841,7.628))]
T=[(P[(i+1)%4]-p).normalized() for i,p in enumerate(P)]
N=[V((t.y,-t.x)) for t in T]
Q=[(n+N[i-1])/(1+n.dot(N[i-1])) for i,n in enumerate(N)]
R=random.Random(1228)
def rim(i,d):return P[i%4]+Q[i%4]*d
def border(i,d,a):return rim(i,d).lerp(rim(i+1,d),a)
def collection(name):
 c=b.data.collections.new(name)
 b.context.scene.collection.children.link(c)
 return c
class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.shade=[];self.s=[]
 def face(self,idx,material):
  self.f.append(idx);self.shade.append(material)
 def beam(self,rows,mat=0,tone=None):
  a=len(self.v);n=len(rows[0])
  for row in rows:self.v.extend([tuple(t) for t in row])
  self.s.extend([R.random() if tone is None else tone]*n*len(rows))
  self.face(tuple(range(a+n-1,a-1,-1)),mat)
  for j in range(len(rows)-1):
   for k in range(n):
    u=a+k;v=a+(k+1)%n
    self.face((u,v,v+n,u+n),mat)
   a+=n
  self.face(tuple(range(a,a+n)),mat)
 def slab(self,points,z0,z1,mat=0):
  self.beam([[(*p,z) for p in points] for z in (z0,z1)],mat)
 def obj(self,c,name,mats,bev=0,normals=True):
  m=b.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons.foreach_set("material_index",self.shade)
  if self.s:
   col=m.attributes.new('Patine','FLOAT','POINT')
   col.data.foreach_set("value",self.s)
  if normals:
   import bmesh
   bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
  o=b.data.objects.new(name,m);c.objects.link(o)
  if bev:
   mod=o.modifiers.new("Adoucir les arêtes","BEVEL");mod.width=bev;mod.segments=2
   mod.use_clamp_overlap=False
   mod.harden_normals=True
   o.modifiers.new("Plans de taille","WEIGHTED_NORMAL")
  return o

class Surface:
 def __init__(self,name,rgb):
  self.mat=b.data.materials.new(name);self.mat.diffuse_color=(*rgb,1)
  self.mat.use_nodes=True
  self.tree=self.mat.node_tree
  self.bs=self.tree.nodes.get('Principled BSDF')
  self.set(self.bs,'Base Color',(*rgb,1));self.set(self.bs,'Roughness',.66)
 def set(self,n,key,value):
  if isinstance(value,b.types.NodeSocket): self.tree.links.new(value,n.inputs[key])
  else:n.inputs[key].default_value=value
 def node(self,kind,inputs=(),**modes):
  n=self.tree.nodes.new('ShaderNode'+kind)
  for a,v in modes.items():setattr(n,a,v)
  for a,v in dict(inputs).items():self.set(n,a,v)
  return n
 def calc(self,op,a,y):return self.node('Math',{0:a,1:y},operation=op).outputs[0]
 def vop(self,op,a,y):return self.node('VectorMath',{0:a,1:y},operation=op).outputs[0]
 def noise(self,vec,scale,detail=3):
  return self.node('TexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':.65}).outputs[0]
 def ramp(self,input,stops):
  n=self.node('ValToRGB',{0:input})
  cr=n.color_ramp;cr.elements.remove(cr.elements[1])
  for k,(pos,col) in enumerate(stops):
   e=cr.elements.new(pos) if k else cr.elements[0]
   e.position=pos;e.color=(*col,1)
  return n.outputs[0]
 def bump(self,input,size,amount=.5,prior=None):
  n=self.node('Bump',{'Height':input,'Strength':amount,'Distance':size})
  if prior:self.set(n,'Normal',prior)
  return n.outputs['Normal']
 def setup(self):
  tone=self.node('Attribute',attribute_name='Patine').outputs['Fac']
  p=self.node('TexCoord').outputs['Object']
  return tone,self.vop('ADD',p,self.calc('MULTIPLY',tone,4.5))
 def finish(self,col,rough=None,norm=None):
  self.set(self.bs,"Base Color",col)
  if rough:self.set(self.bs,"Roughness",rough)
  if norm:self.set(self.bs,"Normal",norm)
  ranks={}
  def place(n,k):
   if ranks.get(n,-1)>=k:return
   ranks[n]=k
   for i in n.inputs:
    for l in i.links:place(l.from_node,k+1)
  place(self.tree.nodes.get('Material Output'),0)
  heights={}
  for n,k in ranks.items():
   n.location=(-320*k,-heights.get(k,0));heights[k]=heights.get(k,0)+530
  return self.mat

def granite():
 w=Surface("Dalles • feldspath, mica et quartz",(.29,.27,.24))
 tone,p=w.setup()
 a=w.noise(p,5)
 c=w.noise(p,275,2)
 # Cristaux anguleux de quartz et micas à échelle millimétrique.
 mineral=w.node('TexVoronoi',{'Scale':475,'Vector':p}).outputs['Color']
 grain=w.calc('ADD',w.calc('MULTIPLY',c,.57),w.calc('MULTIPLY',mineral,.43))
 rgb=w.ramp(grain,[(.24,(.021,.019,.017)),(.371,(.11,.103,.10)),(.49,(.285,.267,.248)),(.63,(.47,.457,.40)),(.74,(.68,.661,.635))])
 tint=w.ramp(tone,[(0,(.68,.72,.73)),(.38,(.866,.85,.82)),(.8,(1.0,.979,.925)),(1,(1.14,1.09,1.02))])
 col=w.vop('MULTIPLY',w.vop('MULTIPLY',rgb,tint),w.calc('ADD',.73,w.calc('MULTIPLY',a,.50)))
 pits=w.noise(p,58,3)
 rough=w.calc('SUBTRACT',w.calc('ADD',w.calc('MULTIPLY',pits,.45),.46),w.calc('MULTIPLY',tone,.16))
 norm=w.bump(grain,.00065,.44,w.bump(pits,.0031,.47,w.bump(a,.011,.52)))
 return w.finish(col,rough,norm)
