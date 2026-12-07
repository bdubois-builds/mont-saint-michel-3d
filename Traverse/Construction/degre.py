"""Maçonnerie et charpente du Grand Degré, depuis le Châtelet jusqu'à la nef.
Appeler construire(scene) en présence du bourg seul, avant l'importation des autres scènes.
"""
import bpy,bmesh,math,random
from mathutils import Vector as Vec
from math import pi,ceil,cos,sin,sqrt
from degre_nav import *
import numpy as np
rn=random.Random(1212)
CUT,WALL,TREAD,WET,MORTAR,OAK,IRON,GLASS,FIRE,VOUTE,SLATE,LICHEN,LEAD,AMBER=range(14)
def mat(label,c,rock=False,metal=0,glow=0):
 m=bpy.data.materials.new('Degré • '+label);m.use_nodes=True;m.diffuse_color=(*c,1)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def set_(n,inp,k):
  if isinstance(k,bpy.types.NodeSocket):nt.links.new(k,n.inputs[inp])
  else:n.inputs[inp].default_value=k
 def node(name,*items,mode=None):
  n=nt.nodes.new('ShaderNode'+name)
  if mode:n.operation=mode
  for i,k in enumerate(items):set_(n,i,k)
  return n
 def calc(op,x,y):return node('Math',x,y,mode=op).outputs[0]
 def prod(x,y):return calc('MULTIPLY',x,y)
 def somme(x,y):return calc('ADD',x,y)
 def col(rgb):return (*rgb,1.)
 def scale(rgb,k):return tuple(x*k for x in rgb)
 def mix(k,u,v):
  return node('MixRGB',k,u,v).outputs[0]
 set_(bs,'Base Color',col(c));set_(bs,'Metallic',metal);set_(bs,'Roughness',.37 if metal else .61)
 if glow:
  set_(bs,'Emission Strength',glow);set_(bs,'Emission Color',col(c))
 if not rock:return m
 pos=node('TexCoord').outputs['Object']
 att=node('Attribute');att.attribute_name='Carrière';k=att.outputs['Fac']
 def noise(scale,d=3,vec=pos):
  n=node('TexNoise');set_(n,0,vec);set_(n,'Scale',scale);set_(n,'Detail',d);set_(n,'Roughness',.67)
  return n.outputs[0]
 sv=node('VectorMath',pos,(4.,4.,.38) if rock=='bois' else (1.08,1.08,.22),mode='MULTIPLY').outputs[0]
 stripes=noise(2.8,4,sv);cloud=noise(.87);grain=noise(115.,2)
 k=somme(somme(prod(k,.245),prod(stripes,.52)),prod(cloud,.235))
 base=mix(k,col(scale(c,.12)),col(scale(c,1.82)))
 layer=somme(prod(cloud,.81),prod(noise(6.),.19))
 dep=calc('MAXIMUM',0.,somme(.51,prod(layer,-1.)))
 base=mix(prod(dep,4.29),base,col(scale(c,.30)))
 if rock!='bois':
  # Inclusions de quartz, petits éclats et poches de lichen.
  pit=calc('LESS_THAN',grain,.36);spark=calc('GREATER_THAN',grain,.66)
  base=mix(prod(.43,pit),base,col(scale(c,.065)))
  base=mix(prod(.37,spark),base,col((.55,.535,.477)))
  moss=somme(somme(prod(noise(36.,3),.29),prod(noise(3.94,4),.42)),prod(cloud,.29))
  base=mix(prod(.66,calc('GREATER_THAN',moss,.556 if rock=='mer' else .638)),base,col((.57,.533,.264) if rock=='mer' else (.57,.55,.452)))
 # Érosion plus marquée sur les moellons.
 fine=noise(14.,4,sv if rock=='bois' else pos)
 bump=node('Bump');set_(bump,'Strength',.68);set_(bump,'Distance',.027 if rock in ('mer','mur') else .010)
 set_(bump,'Height',somme(fine,prod(.22,grain)));set_(bs,'Normal',bump.outputs[0])
 set_(bs,'Base Color',base);set_(bs,'Roughness',somme(.38 if rock=='sol' else .59,prod(cloud,.33)))
 return m

def palette():
 return [mat('Taille et granit blond',(.306,.272,.236),1),
 mat('Mœllon gris et rouille',(.254,.217,.170),'mur'),
 mat('Nez des marches et pavés',(.254,.24,.226),'sol'),
 mat('Granit humide',(.187,.176,.131),'mur'),
 mat('Chaux dans les joints',(.243,.223,.188),'mur'),
 mat('Chêne sombre',(.097,.050,.021),'bois'),
 mat('Ferronnerie',(.037,.026,.017),0,.72),
 mat('Verre fumé',(.045,.074,.09),0,.68),
 mat('Lumière du jour',(.92,.93,1.),0,0,3.6),
 mat('Voûtains',(.44,.401,.338),'mur'),
 mat('Essentes argentées',(.152,.138,.119),'bois'),
 mat('Lichens maritimes',(.163,.163,.102),'mer'),
 mat('Gouttières oxydées',(.133,.064,.036),0,.72),
 mat('Verre ambré des appliques',(.92,.52,.18),0,0,6.)]
class Mesh:
 def __init__(self,label,bev=.005):
  self.v=[];self.f=[];self.k=[];self.t=[];self.label=label;self.bev=bev
 def beam(self,rows,m,t=None):
  a=len(self.v);n=len(rows[0]);N=len(rows)
  self.v.extend(tuple(p) for row in rows for p in row)
  self.t.extend([rn.random() if t is None else t]*n*N)
  self.f.append(tuple(range(a+n-1,a-1,-1)))
  for i in range(N-1):
   for j in range(n):
    j1=(j+1)%n
    self.f.append((a+j,a+j1,a+j1+n,a+j+n))
   a+=n
  self.f.append(tuple(range(a,a+n)))
  self.k.extend([m]*(n*(N-1)+2))
 def slab(self,poly,z,h,m,t=None):self.beam([[(*p,k) for p in poly]for k in(z,h)],m,t)
 def block(self,X,Y,L,H,m,t=None):self.slab([(X[0],Y[0]),(X[1],Y[0]),(X[1],Y[1]),(X[0],Y[1])],L,H,m,t)
 def lathe(self,p,prof,m,n=24,orient=0):
  self.beam([[(p[0]+r*cos(j*2*pi/n+orient),p[1]+r*sin(j*2*pi/n+orient),z)for j in range(n)]for z,r in prof],m)
 def rod(self,a,b,r,m,n=10):
  axis=(Vec(b)-Vec(a)).normalized();v=axis.orthogonal().normalized();w=axis.cross(v)
  self.beam([[Vec(t)+r*(v*cos(j*2*pi/n)+w*sin(j*2*pi/n))for j in range(n)]for t in(a,b)],m)
 def build(self):
  data=bpy.data.meshes.new(self.label);data.from_pydata(self.v,[],self.f);data.update()
  for m in mats:data.materials.append(m)
  data.polygons.foreach_set('material_index',self.k)
  data.attributes.new('Carrière','FLOAT','POINT').data.foreach_set('value',self.t)
  bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
  o=bpy.data.objects.new(self.label,data);coll.objects.link(o);o.location=(X,Y,0);o.rotation_euler[2]=atan2(S,C)
  if self.bev:
   mod=o.modifiers.new('Arêtes émoussées','BEVEL');mod.width=self.bev;mod.segments=1;mod.harden_normals=True
   mod.use_clamp_overlap=False;mod.show_viewport=False
  return o
def divisions(a,b,width,variance=.4):
 n=max(1,round((b-a)/width))
 intervals=[rn.uniform(1-variance,1+variance)for i in range(n)];k=(b-a)/sum(intervals);t=a
 for d in intervals:yield t,t+k*d;t=t+k*d
class Frame:
 def __init__(self,a,b,m):
  self.a=a;self.b=b;self.U=d2(a,b);self.V=side(self.U);self.L=dist(a,b);self.m=m
 def at(self,s,d):return add(add(self.a,self.U,s),self.V,d)
 def prof(self,ps,d,e,k,t=None):self.m.beam([[(*self.at(x,y),z)for x,z in ps]for y in(d,e)],k,t)
 def box(self,a,b,d,e,l,h,k,t=None):self.prof([(a,l),(b,l),(b,h),(a,h)],d,e,k,t)
 def wall(self,l,h,k=WALL,hrow=.30,n=.17,thick=.42,begin=-.01,end=None):
  end=self.L+.01 if end is None else end
  self.box(begin-.03,end+.03,-thick,-.015,l,h,MORTAR,.5)
  for c,d in divisions(l,h,hrow,n):
   for a,b in divisions(begin,end,(d-c)*1.91):
    mid=rn.uniform(-.007,.012)
    self.box(a+.005,b-.005,-.024,mid,c+.004,d-.004,k)
 def band(self,l,h,d,k=CUT):
  for a,b in divisions(-.004,self.L+.004,.88,.31):self.box(a+.003,b-.003,-.11,d,l,h,k)
 def voussoirs(self,xc,r,z,h,w,d,e,m=CUT,j=19,point=.0,rise=.035):
  # Keyed arch, mildly pointed or semicircular.
  def profile(a,r,h):return xc+r*cos(a),z+h*(sin(a)-point*abs(cos(a))*sin(a))
  for i in range(j):
   a=(i+.01)*pi/j;b=(i+.99)*pi/j;extra=rise if i==j//2 else 0
   self.prof([profile(t,r+v,h+v) for t,v in ((a,0),(b,0),(b,w+extra),(a,w+extra))],d,e+extra,m)
 def jamb(self,xc,r,l,h,w,d,e,k=CUT):
  for s in (-1,1):
   a,b=sorted([xc+s*r,xc+s*(r+w)])
   for u,v in divisions(l,h,.34,.1):self.box(a,b,d,e+rn.uniform(-.004,.004),u+.003,v-.003,k)
 def archglaze(self,xc,r,z,h,d,k=GLASS,window=True):
  curve=[(xc+r*cos(t),z+h+r*sin(t))for t in np.linspace(0,pi,39)]
  self.prof([(xc-r,z),(xc+r,z)]+curve,d-.04,d,k)
  self.jamb(xc,r,z,z+h,.164,d,d+.142)
  self.voussoirs(xc,r,z+h,r,.164,d,d+.142,j=13)
  self.box(xc-r-.19,xc+r+.19,d-.03,d+.175,z-.094,z,CUT)
  if window:
   self.box(xc-.029,xc+.029,d,d+.03,z,z+h+r,IRON)
   for t in np.arange(z+.34,z+h,.41):self.box(xc-r,xc+r,d,d+.025,t,t+.024,IRON)
  else:
   for t in np.arange(-r+.04,r,.135):
    self.box(xc+t-.008,xc+t,d,d+.009,z,z+h+sqrt(max(0,r*r-t*t)),IRON)
   for t in [.28,.93]:
    self.box(xc-r,xc+.1,d,d+.032,z+t*h,z+t*h+.049,IRON)
   self.box(xc+.24,xc+.30,d,d+.065,z+.92,z+1.04,IRON)
def floors():
 m=Mesh('Grand Degré • 156 marches, paliers et terrasse',.006)
 for a,b,z,zz,label,n in faces():
  if label==Q and (a[0][0]>0.0 or a[0][1]>=-9.661):continue
  if label==J and b[0][1]>-9.09:b=((T-1.24,U-.13),(T+1.24,U-.13))
  L=dist(lerp(*a),lerp(*b));wd=max(dist(*a),dist(*b))
  def slab(l,r,u,v,shift,ht,k):
   ring=[lerp(*tile(a,b,t),s)for t,s in ((l,u),(r,u),(r,v),(l,v))]
   ps=[(*p,height(p,a,b,z,zz)+shift)for p in ring]
   m.beam([[(x,y,h-ht)for x,y,h in ps],ps],k)
  slab(.0,1.,0.,1.,-.011,.41,MORTAR)
  if label==H:
   for u,v in ((-.57/wd,0.),(1.,1.+.31/wd)):slab(0.,1.,u,v,-.008,.29,TREAD)
  for l,r in divisions(0,1,1 if n else .57/L):
   for u,v in divisions(0,1,(1.46 if n else .84)/wd):
    if (v-u)*wd<.025:continue
    slab(l+(-.012 if n else .004)/L,r-.004/L,u+.004/wd,v-.004/wd,rn.uniform(-.004,.001),.189 if n else .055,TREAD)
 m.build()

def light(label,p,z,w,r,c):
 data=bpy.data.lights.new(label,'POINT');data.energy=w;data.shadow_soft_size=r;data.color=c
 o=bpy.data.objects.new(label,data);coll.objects.link(o);o.location=world(p,z)
def lantern(f,t,z,scale=1.):
 p=f.at(t,.175)
 f.box(t-.068,t+.068,-.02,.20,z-.11,z+.085,IRON)
 f.m.lathe(p,[(z+.01,.077),(z+.19,.077)],AMBER)
 f.m.lathe(p,[(z+.16,.082),(z+.196,.097),(z+.21,.048)],IRON)
 for a in (0,pi/2,pi,pi*1.5):
  q=add(p,(cos(a),sin(a)),.079)
  f.m.rod((*q,z),(*q,z+.19),.009,IRON,6)
 light('Applique • Grand Degré',f.at(t,.36),z+.085,18*scale,.12,(1.,.61,.296))
def column(m,p,z,h,r):
 base=[(0.,1.42),(.48,1.42),(.49,1.33),(.605,1.33),(.67,1.14),(.78,1.10),(.80,1.)]
 m.lathe(p,[(z+t*r,v*r)for t,v in base],CUT,8,pi/8)
 for a,b in divisions(z+.8*r,h-r*1.41,.38,.08):
  m.lathe(p,[(a+.002,r),(b-.002,r)],CUT)
 cap=[(-1.44,1),(-1.40,1.13),(-1.31,1.16),(-1.19,1),(-.94,1.05),(-.44,1.39),(-.40,1.49),(-.30,1.42),(-.28,1.54),(0.,1.54)]
 m.lathe(p,[(h+t*r,v*r)for t,v in cap],CUT)
def corridor(m,a,b,z,h,wbase,whi,lit):
 for s,t in ((a[0],b[0]),(b[1],a[1])):
  f=Frame(s,t,m);f.wall(z-.28,h+whi+.14,WALL,.32)
  if lit:lantern(f,f.L*.48 if s==a[0] else f.L*.73,(z+.47*(h-z) if s==a[0] else z+.27*(h-z))+2.35)
 def arc(c,height,t):return (*lerp(*c,.5+.5*cos(t)),height+wbase+(whi-wbase)*sin(t))
 step=pi/31
 for j in range(31):
  rows=[]
  for c,k in ((a,z),(b,h)):
   ps=[arc(c,k+q,step*(j+v))for q,v in ((0,0),(0,1),(.17,1),(.17,0))]
   rows.append(ps)
  m.beam(rows,VOUTE,.55)
 for v in (.095,.52,.94)if dist(lerp(*a),lerp(*b))>7 else (.59,):
  p=tile(a,b,v);f=Frame(*p,m);x=f.L/2;k=z+(h-z)*v
  f.jamb(x,x-.12,k-.20,k+wbase,.16,-.15,.15)
  f.voussoirs(x,x-.12,k+wbase,whi-wbase-.15,.28,-.16,.16,j=17)
def ogive(m,a,b,z,h,r):
 f=Frame(a,b,m);l=f.L/2
 for d,w in [(.0,r),(.091,r*.55)]:
  f.voussoirs(l,l-.066-d,z,h-.064-d,.155,-w,w,j=35,point=.18,rise=.0)
def groin(m,a,b,z,h):
 p=[G(a,0),G(a,5.3),G(b,5.3),G(b,0)]
 # Deux berceaux brisés se rencontrent sur les ogives diagonales.
 center=lerp(p[0],p[2])
 for u,v in zip(p,p[1:]+p[:1]):
  mid=lerp(u,v)
  for q in (u,v):
   rows=[]
   for t in np.linspace(.004,pi/2,28):
    h1=z+h*sin(t)*(1-.18*cos(t))
    l=lerp(mid,q,cos(t));r=lerp(center,q,cos(t))
    rows.append([(*l,h1),(*r,h1),(*r,h1+.20),(*l,h1+.20)])
   m.beam(rows,VOUTE,.52)
 for i in range(2):ogive(m,p[i],p[i+2],z,h,.12)
 for i in ([0,1,2,3] if a==0 else [0,2,3]):ogive(m,p[i-1],p[i],z,h,.17)
 m.lathe(center,[(z+h-.26,.188),(z+h-.20,.246),(z+h-.154,.292),(z+h+.012,.216)],CUT,8,pi/8)

def gate(f,z,r,h,d,arch,depth,top):
 # Parement au-dessus de l'ouverture et arcs à deux rouleaux.
 xc=f.L/2
 f.jamb(xc,r,z-.12,z+h,.28,d-depth,d)
 f.voussoirs(xc,r,z+h,arch,.20,d-depth,d+.015,point=.16)
 f.voussoirs(xc,r+.20,z+h,arch+.20,.115,d-.06,d+.104,point=.16)
 high=z+h+arch+.34
 if top>high:f.wall(high,top,CUT,.37)
 a=xc-(r+.18)
 if a>.03:
  for u,v in ((0.,a),(f.L-a,f.L)):
   f.wall(z-.22,high,CUT,.413,.093,depth,u,v)
 n=28
 def edge(t):return xc+(r+.168)*cos(t),z+h+(arch+.168)*sin(t)*(1.-.16*abs(cos(t)))
 for j in range(n):
  u=edge(j*pi/n);v=edge((j+1)*pi/n)
  f.prof([u,v,(v[0],high+.015),(u[0],high+.015)],d-depth,d-.014,CUT,.45)
def guard():
 m=Mesh('Belle-Chaise • entrée fortifiée et salle des Gardes',.004)
 corridor(m,es(.67,.955),EPORT,53.69,59.135,2.62,3.56,True)
 f=Frame(*EPORT[::-1],m);gate(f,59.135,.922,2.36,.08,1.06,.39,66.64)
 for a,b in ((G(.42,0),G(0,0)),(G(11.6,0),G(2.58,0)),
             (G(0,5.3),G(11.6,5.3)),(G(0,0),G(0,5.3)),
             (G(11.6,1.08),G(11.6,0)),(G(11.6,5.3),G(11.6,4.94))):
  Frame(a,b,m).wall(58.91,67.62,CUT,.33)
 for a,b in ((0.,4.57),(4.57,9.14),(9.14,11.6)):
  groin(m,a,b,63.71,3.07)
 for i,t in enumerate((0.,4.57,9.14,11.6)):
  for y in (0.,5.3):
   p=G(t,y)
   for k in [-1.,0.,1.]:
    q=G(t+k*.206,y+(.123 if k==0 else .032)*(-1 if y else 1))
    column(m,q,[59.11,59.23,60.54,61.50][i],63.74,.162 if not k else .112)
 f=Frame(*GP,m);gate(f,61.73,1.69,2.22,.052,1.64,.43,66.87)
 # Grande cheminée de la première travée, sur la paroi sud.
 f=Frame(G(0,5.3),G(11.6,5.3),m)
 f.box(.995,3.42,.021,.026,59.132,61.03,IRON)
 for x in (1.05,3.36):column(m,f.at(x,.355),59.131,60.95,.156)
 f.box(.82,3.61,.01,.52,60.93,61.55,CUT)
 for z in (60.92,61.45,61.59):f.box(.75,3.68,.005,.63,z,z+.106,CUT)
 for a,b in divisions(61.695,63.20,.32):
  f.box(.97,3.46,.015,.18+(63.2-a)*.19,a,b-.005,CUT)
 f.archglaze(6.47,.45,59.94,1.79,.025,OAK,False)
 f=Frame(G(0,0),G(0,5.3),m)
 for u in (-1,1):f.archglaze(f.L*.55+u*.42,.285,61.63,1.60,.032,FIRE)
 xc=f.L*.55
 f.voussoirs(xc,.89,63.59,1.06,.19,.008,.246)
 for j in range(32):
  a=2*pi*j/32;b=a+pi/16
  f.prof([(xc+.23*cos(a),63.99+.23*sin(a)),(xc+.23*cos(b),63.99+.23*sin(b)),(xc,63.99)],.02,.039,FIRE)
 light('Salle des Gardes • clarté de la baie est',G(.82,2.91),62.574,215,.68,(.84,.885,1.))
 f=Frame(G(11.6,0),G(2.58,0),m)
 f.archglaze(4.38,.59,59.978,1.91,.023,OAK,False)
 lantern(f,6.36,62.48,4);lantern(f,1.03,63.14,3)
 for i,(a,b,l,h) in enumerate([(GP,K0,61.73,61.73),(K0,K1,61.73,63.28),(K1,K2,63.28,65.01)]):
  corridor(m,a,b,l,h,3.42,4.53,i==1)
 m.build()

def cornice(f,z):
 f.band(z-.28,z-.164,.095);f.band(z-.16,z,.165,LICHEN)
def drain(f,t,z,h):
 p=f.at(t,.12)
 f.m.lathe(p,[(z,.063),(h-.31,.063),(h-.14,.121),(h,.12)],LEAD,12)
 for u in np.arange(z+.14,h,2.43):
  f.m.lathe(p,[(u,.071),(u+.039,.071)],IRON,12)
  f.box(t-.109,t+.109,.0,.09,u,u+.037,IRON)
def corbels(f,z,n,d=.425):
 step=f.L/n
 for j in range(n):
  t=(j+.5)*step
  for h,w in enumerate((.22,.263,.306,.354)):
   f.box(t-w*.5,t+w*.5,-.055,d*(h+1)/4,z-.616+h*.146,z-.476+h*.146,WET)
  if j<n-1:
   r=max(step*.5-.191,.124)
   f.voussoirs((j+1)*step,r,z-.114,r*.82,.126,.058,d+.018,j=9,point=.14)
   for s in (-1,1):
    u=(j+1)*step+s*r*.416
    f.prof([(u-r*.28,z+r*.58-.1),(u+r*.24,z+r*.58-.1),(u,z+r*.22-.1)],d-.28,d,CUT)
 f.box(.0,f.L,-.05,d+.014,z+.136,z+.425,CUT)
 f.band(z+.425,z+.52,d+.08,LICHEN)
def logis():
 m=Mesh('Logis • murailles, baies et bandeaux',.006)
 points=[K2[0],COUR[1][0][0],COUR[3][0][0],COUR[5][0][0],COUR[7][0][0],COUR[12][0][0],COUR[15][0][0]]
 for j,(a,b)in enumerate(zip(points,points[1:])):
  low=min(h for p,h,n in COUR if b[0]-.1<=p[0][0]<=a[0]+.1)-.28
  top=[77.91,83.74,84.22,84.10,83.96,84.21][j]
  f=Frame(a,b,m)
  f.wall(low,top,WALL,.245,.35)
  # Tablettes et reprises de maçonnerie.
  for z in (71.469,76.75,81.84):
   if top-.81>z>low+.72:f.band(z,z+.135,.127)
  cornice(f,top);drain(f,.18,low,top)
  for k in range(max(1,round(f.L/3.15))):
   x=(k+.48)*f.L/max(1,round(f.L/3.15))
   if j==0:
    f.archglaze(x,.29,72.16,1.51,.034)
    if k==0:f.archglaze(x,.49,65.04,1.98,.026,OAK,False)
    f.box(x-.1,x+.1,.021,.053,68.22,68.94,IRON)
    continue
   for k,z in enumerate((72.73,77.46,82.05)):
    if z<low+2 or (k==0 and j>=3) or (k==2 and j>=4):continue
    if j==1 and k==0:continue
    r=rn.uniform(.196,.352);h=rn.uniform(1.04,1.98)if k<2 else 1.14
    f.jamb(x,r,z,z+h,.14,.025,.145)
    f.box(x-r,x+r,.018,.031,z,z+h,GLASS)
    for u in (z-.128,z+h):f.box(x-r-.20,x+r+.20,.02,.203,u,u+.125,CUT)
    if h>1.77:f.box(x-r,x+r,.025,.126,z+h*.71,z+h*.71+.094,CUT)
  if j in (1,3,4):
   jx=[0,3.14,0,3.33,4.01][j]
   f.archglaze(jx,.49,[0,66.58,0,70.1,70.93][j],1.85,.027,OAK,False)
 m.build()
 m=Mesh('Murs nord • chapelles, transept et escalier',.007)
 points=[COUR[i][0][1]for i in (0,1,3,4,5,6,7,8,11,12,15,16)]
 for j,(b,a)in enumerate(zip(points,points[1:])):
  low=min(h for p,h,n in COUR if a[0]-.1<=p[1][0]<=b[0]+.1)-.38
  top=[78,84,83.3,83.4,87,91.12,86.41,86.54,85.,83.4,83.4][j]
  f=Frame(a,b,m)
  f.wall(low,top,WALL if j<2 else CUT,.25 if j<2 else .36,.25 if j<2 else .12)
  for h in (70.31,77.16):
   if h>low+.35:f.band(h,h+.14,.121,CUT)
  if j not in (5,6,7):cornice(f,top)
  if j in [0,1,2,3,4,9]:
   for t in ([.225,.724]if f.L>6.3 else [.514]):
    f.archglaze(f.L*t,.374,max(low+.68,72.2),2.04,.023)
    if j==0:continue
    f.archglaze(f.L*t,.451,80.16,1.58,.032)
  if j==0:
   corbels(f,top-1.5,9)
  if j==7:
   f.archglaze(5.42,.782,71.017,2.24,.032,OAK,False)
   f.voussoirs(5.42,1.015,73.27,.948,.24,.01,.211)
   f.band(75.05,75.21,.169)
   f.archglaze(3.14,.24,76.1,.93,.04)
  if j in (0,3,5,8,9):drain(f,.27,low,top)
 m.build()

def bridgetower():
 m=Mesh('Pont fortifié • mâchicoulis et culées',.006)
 # Arche basse du pont fortifié.
 p=((55.59,-16.22),(54.50,-12.49));f=Frame(*p,m);r=f.L/2
 f.jamb(r,r-.37,65.,69.04,.71,-1.,.94)
 for k in range(19):
  t=k*pi/19;u=t+pi/19
  lower=[(r+(r-.31)*cos(v),69.04+1.55*sin(v))for v in(t,u)]
  f.prof([*lower,(lower[1][0],71.76),(lower[0][0],71.76)],-.956,.955,WALL)
 f.box(-.21,f.L+.21,-.95,.95,71.712,71.85,TREAD)
 for x in (0,f.L):
  f.box(x-.372,x+.372,-.938,.938,68.945,71.722,CUT)
 for reverse in (False,True):
  f=Frame(*(p[::-1]if reverse else p),m)
  for k in range(2):
   f.voussoirs(r,r-.368+k*.152,69.04,1.51+k*.15,.165,.431,.97+k*.135,j=21)
  corbels(Frame(f.at(-.14,.945),f.at(f.L+.14,.945),m),71.69,6,.397)
  f.box(-.135,f.L+.135,.976,1.365,72.12,72.83,WALL)
  for x,y in divisions(-.135,f.L+.135,.71):f.box(x+.003,y-.003,.945,1.392,72.83,72.94,LICHEN)
  for t in (.0,f.L):
   f.jamb(t,.0,65.,68.82,.27,.24,1.065)
   f.box(t-.373,t+.373,.24,1.128,68.78,69.02,LICHEN)
 m.build()
 m=Mesh('Passerelle du transept • bardeaux de chêne',.003)
 # Galerie de bois entre l'église et les logis.
 x=32.30;ya=-24.23;yb=-18.94
 m.block((x-1.025,x+1.025),(ya,yb),79.407,79.63,OAK)
 for d in (-.905,-.31,.31,.905):
  m.block((x+d-.088,x+d+.088),(ya,yb),79.194,79.41,OAK)
  for y in (ya+.19,yb-.19):
   m.block((x+d-.14,x+d+.14),(y-.22,y+.22),78.875,79.22,CUT)
 for sg in (-1,1):
  a,b=((x+sg,ya),(x+sg,yb))
  f=Frame(*((a,b)if sg>0 else(b,a)),m)
  f.box(0,f.L,-.147,.007,79.427,82.687,OAK)
  # Essentes en recouvrement et six petits jours.
  for j in range(15):
   for u,v in divisions(0,f.L,.171,.21):
    z=79.501+.211*j+rn.uniform(-.016,.014)
    f.box(u+.002,v-.002,.023,.043+rn.uniform(-.005,.016),z,z+.227,SLATE)
  for j in range(6):
   u=f.L*.5+(.37*(j-2.5))+.145*(j//3-.5)
   f.box(u-.16,u+.16,.069,.076,81.022,81.77,GLASS)
   for t in (u-.18,u+.168):f.box(t,t+.035,.05,.142,80.99,81.86,SLATE)
   for z in (81.001,81.744):f.box(u-.168,u+.18,.053,.121,z,z+.031,SLATE)
  f.box(0,f.L,-.02,.197,82.605,82.742,OAK)
  for j in range(8):
   for u,v in divisions(0,f.L,.223):
    ps=[]
    for t in (u+.003,v-.003):
     ps.append([(*f.at(t,.214-(j+a)*.155),82.685+(j+a)*.161+h)for a,h in((0,.0),(1.07,.0),(1.07,.018),(0,.038))])
    m.beam(ps,LICHEN if rn.random()<.70 else WET)
 m.build()
 m=Mesh('Cour de l’église • contreforts et oratoire',.007)
 for x,y,r,l,h in [(45.78,-13.51,.47,65.4,88),(30.,-19.42,.472,69.75,89),
                     (36.58,-20.43,.698,69.5,90.8),(23.52,-19.42,.765,70.46,92.)]:
  f=Frame((x-r,y),(x+r,y),m)
  for a,b in divisions(l,h,.42,.07):
   v=.96 if b<l+2.43 else (.79 if b<l+7.82 else .54)
   f.box(0,f.L,-.33,v*r,a+.003,b-.003,CUT)
  for t in [l+.275,l+2.48,l+7.795,h-.23]:
   f.box(-.054,f.L+.054,-.341,r*1.096,t,t+.122,WET)
   f.box(-.073,f.L+.073,-.345,r*1.107,t+.168,t+.223,CUT)
 # Émergence du granit du rocher au pied du transept.
 for x,y,rx,ry,z in [(37.01,-20.627,.916,.92,1.14),(37.47,-21.018,.65,.54,.877)]:
  m.beam([[(x+rx*cos(u)*cos(t)*rn.uniform(.91,1.05),y+ry*sin(u)*cos(t)*rn.uniform(.91,1.05),
     69.68+z*sin(t)*rn.uniform(.94,1.035))for u in np.linspace(0,pi*2,22)[:-1]]for t in np.linspace(0,1.53,9)],WET)
 # Petite baie flamboyante de la chapelle donnant sur les marches.
 x=17.14;y=-18.85
 f=Frame((x-1.64,y),(x+1.64,y),m)
 for k in range(4):
  t=.5+k*.758
  f.archglaze(t,.294,78.976,1.202,.092)
  for sg in (-1,1):
   f.voussoirs(t+sg*.141,.124,80.09,.207,.047,.123,.198,j=9,rise=0)
 for z in (78.7,80.87):f.band(z,z+.167,.331,LICHEN)
 for t in (.026,3.258):
  column(m,f.at(t,.082),74.,78.7,.12)
 m.build()

def terrace():
 m=Mesh('Saut-Gaultier • grands emmarchements et balustrades')
 # Parapet côté baie, puis mur nord bordant le haut de l'escalier.
 for a,b,l,h,inner in [(COUR[15][0][0],(.53,-20.77),75.38,81.124,False),
          ((5.49,-14.47),(14.44,-14.47),75.43,80.93,True)]:
  f=Frame(a,b,m)
  f.wall(l,h-.18,WALL,.242,.3,.36)
  for x,y in divisions(0,f.L,.91):
   f.box(x+.004,y-.004,-.392,.052,h-.19,h,LICHEN)
  if not inner:
   for t in np.arange(.43,6.25,1.06):
    f.box(t,t+.276,-.11,.151,79.734,80.02,CUT)
    f.box(t-.014,t+.296,-.09,.28,79.976,80.118,WET)
 a,b=(14.44,-9.10),(14.44,-14.51);f=Frame(a,b,m)
 f.wall(79.78,83.55,CUT);f.archglaze(2.3,.585,80.22,1.767,.024,OAK,False);cornice(f,83.61)
 # Rives occidentales et porte de la salle des maquettes.
 for a,b,h in [((.53,-20.77),(.53,-13.03),84.18),((.53,-10.91),(.53,-9.08),86.31)]:
  f=Frame(a,b,m);f.wall(79.73,h);cornice(f,h+.03)
  if f.L>6:
   drain(f,5.41,80.,h)
   f.archglaze(3.96,.324,81.43,1.02,.026)
 f=Frame((.53,-13.03),(.53,-10.91),m)
 gate(f,80.08,.888,2.23,.041,.81,.41,85.89)
 m.build()
 m=Mesh('Portail sud de l’abbatiale • trumeau et archivoltes',.004)
 # Entrée à trumeau central. Les vantaux déployés se trouvent côté église.
 f=Frame((T,-9.123),(T+1.,-9.123),m)
 l=.55-T;r=14.47-T
 # Éviter de fermer les fenêtres du bas-côté.
 for a,b,h in [(l,-1.245,85.58),(1.245,2.52,85.52),(2.52,r,82.51)]:
  f.wall(79.81,h,CUT,.375,.08,.15,a,b)
 f.box(-.115,.115,-.862,.509,80.058,83.767,CUT)
 f.box(-.168,.168,-.89,.54,80.046,80.238,WET)
 f.box(-.16,.16,-.84,.54,83.493,83.704,CUT)
 for s in (-1,1):
  if s==-1:f.jamb(0,1.244,80.,83.704,.256,-.155,.403)
  for k in range(4):
   t=s*(1.54+k*.226)
   for a,b in divisions(80.016,84.55,.36,.12):
    f.box(t-.122,t+.122,-.06,.208+k*.156,a+.004,b-.004,CUT)
   column(m,f.at(t,.267+k*.165),80.079,84.437,.089)
   if s==-1:
    f.voussoirs(0,abs(t)-.118,84.41,1.91+k*.226,.225,.0,.273+k*.164,j=33,point=.20,rise=.006)
    f.voussoirs(0,abs(t)-.077,84.41,1.95+k*.226,.122,.28+k*.160,.359+k*.165,j=33,point=.20,rise=.012)
  # Consoles échancrées sous le linteau.
  for x,u in ((.112,1),(1.246,-1)):
   f.prof([(s*x,83.396),(s*(x+.03*u),83.501),(s*(x+.084*u),83.592),
           (s*(x+.172*u),83.616),(s*(x+.193*u),83.744),(s*x,83.744)],-.153,.417,CUT)
 f.box(-1.445,1.445,.061,.398,83.726,84.417,CUT)
 for a,b in divisions(-1.48,1.48,.592,.13):
  f.box(a+.003,b-.003,.064,.415,84.273,84.408,WET)
 # Tympan de pierre, après la dépose du bas-relief.
 f.wall(84.416,86.959,CUT,.29,.15,.148,-2.272,2.272)
 # Mur arrière et petite balustrade au droit des rampants.
 f.box(-2.84,2.826,-.112,.009,85.35,88.99,CUT)
 f.box(-2.83,2.904,-.22,.091,88.665,88.974,CUT)
 for i in range(14):
  x=-2.616+.398*i
  f.jamb(x,.141,88.963,89.356,.065,-.142,.092)
  f.voussoirs(x,.141,89.355,.162,.091,-.126,.105,j=9,point=.211,rise=.0)
 f.box(-2.834,2.917,-.187,.12,89.533,89.703,LICHEN)
 # Pignon à rampants, spandrels et larmier de pierre.
 for sign in (-1,1):
  for j in range(20):
   u,v=j*pi/40,(j+1)*pi/40
   def rim(k):return 2.296*sign*cos(k),84.41+2.79*sin(k)*(1-.20*cos(k))
   lo,hi=rim(u),rim(v)
   up=lambda q:(q[0],88.31-1.007*abs(q[0]))
   f.prof([lo,hi,up(hi),up(lo)],-.01,.729,CUT,.57)
  a,b=sorted((2.23*sign,2.373*sign))
  f.box(a,b,-.02,.742,83.988,85.95,CUT)
  for a,b in divisions(0.,2.465,.32,.04):
   for e,w in ((.765,.156),(.835,.072)):
    f.prof([(i*sign,88.338-1.007*i+h)for i,h in((a,0),(b-.002,0),(b-.002,-w),(a,-w))],-.014,e,CUT)
 for x in (6.74,12.68):
  t=x-T
  for a,b in divisions(80.04,89.04,.41,.07):
   f.box(t-.367,t+.367,-.22,1.29-max(0,a-84)*.17,a+.004,b-.004,CUT)
 m.build()
def lowerdoor():
 m=Mesh('Belle-Chaise • porte de la cour et tour Perrine')
 f=Frame(*K2[::-1],m)
 gate(f,65.12,1.32,2.45,.098,1.73,.455,78.31)
 f.jamb(f.L/2,1.377,65.,67.571,.18,.0,.187)
 for k in (-1,1):
  x=f.L/2+k*.378
  f.archglaze(x,.303,71.486,2.276,.052)
 f.voussoirs(f.L/2,.88,73.92,.852,.16,.0,.189)
 corbels(f,77.5,5,.188)
 m.build()

def clear(scene):
 # Évider les murs bouchés de l'ancien modèle sans changer les coordonnées de projection.
 # Les faces à cheval sur les limites des grands solides sont découpées en polygones.
 def prism(a,b,l,h):
  return np.array([a[0],a[1],b[1],b[0]],float),l,h
 cuts=[
  prism(es(.54,1.01),es(10.2,1.18),53.47,62.85),
  prism((G(-.075,5.4),G(-.075,-.05)),(G(11.75,5.4),G(11.75,-.05)),58.85,66.84),
  prism(GP,K0,61.44,66.36),prism(K0,K1,61.44,67.84),prism(K1,K2,63.08,69.55)]
 roomcut=[
  prism(us(.73,-13.79,-10.36),us(-15.50,-13.79,-10.36),79.97,83.222),
  prism(us(DX+.63,-10.54,-9.44),us(DX-.63,-10.54,-9.44),79.97,82.55)]
 def planes(box,extra):
  v,l,h=box;senses=[(0.,0.,1.,-l),(0.,0.,-1.,h)]
  sign=1 if turn(v[0],v[1],v[2])>0 else -1
  for u,v in zip(v,np.roll(v,-1,axis=0)):
   a,b=side(d2(v,u));a*=sign;b*=sign
   senses.append((a,b,0.,-u[0]*a-u[1]*b+extra))
  return senses
 def clip(face,L):
  parts=[];f=face
  for plane in L:
   inside=[];outside=[]
   x,y,z,w=plane
   def d(p):return x*p[0]+y*p[1]+z*p[2]+w
   a=f[-1];da=d(a)
   for b in f:
    db=d(b)
    if da*db<0:
     hit=a+(b-a)*(da/(da-db));inside.append(hit);outside.append(hit)
    if db<=0:outside.append(b)
    if db>=0:inside.append(b)
    a=b;da=db
   if len(outside)>=3:parts.append(outside)
   f=inside
   if len(f)<3:return [face]
  return parts
 def carved(o,prisms):
  if o is None:return
  bm=bmesh.new();bm.from_mesh(o.data)
  uv=bm.loops.layers.uv.active;w=o.matrix_world;iv=w.inverted()
  boxes=[(v.min(0)-.1,v.max(0)+.1,l,h,planes((v,l,h),.021))for v,l,h in prisms]
  removed=[];new=[]
  for f in bm.faces[:]:
   ps=[w@loop.vert.co for loop in f.loops]
   p=np.array([(*local(u.x,u.y),u.z)for u in ps])
   l,h=p.min(0),p.max(0)
   hit=[pl for a,b,z,zz,pl in boxes if h[2]>=z and l[2]<=zz and l[0]<=b[0] and h[0]>=a[0]and l[1]<=b[1] and h[1]>=a[1]]
   if not hit:continue
   if uv:p=np.c_[p,[loop[uv].uv[:] for loop in f.loops]]
   spans=[p]
   for geom in hit:spans=[ps for span in spans for ps in clip(span,geom)]
   if len(spans)==1 and spans[0]is p:continue
   removed.append(f)
   for points in spans:new.append((points,f.material_index))
  if removed:bmesh.ops.delete(bm,geom=removed,context='FACES')
  for points,idx in new:
   vs=[bm.verts.new(iv@Vec(world(p[:2],p[2])))for p in points]
   nf=bm.faces.new(vs);nf.material_index=idx
   if uv:
    for loop,p in zip(nf.loops,points):loop[uv].uv=p[3:]
  print('Évidement',o.name,len(removed),'faces.')
  bm.to_mesh(o.data);bm.free()
 for n in ('Châtelet • porte, tourelles et machicoulis','Merveille • logis et contreforts à l’est','Terrasse ouest et soubassements'):
  carved(scene.objects.get(n),cuts)
 carved(scene.objects.get('Terrasse • bâtiments nord et sud'),roomcut)
 # Retirer le pavement et les parois de l'ancien scan à l'intérieur des volumes rénovés.
 # Restes de toit de la passerelle et pignon du portail sud du scan.
 extra=[prism(us(30.10,-23.78,-19.70),us(34.52,-23.78,-19.70),83.86,87.5),
        prism(us(1.,-12.9,-8.72),us(7.33,-12.9,-8.72),83.87,90.93),
        prism(us(.835,-12.25,-8.74),us(6.97,-12.25,-8.74),79.85,85.63)]
 boxes=cuts+roomcut+extra+[prism(a,b,l-.44,84.18 if s==H else 84.39)for a,b,l,h,n,s in PATCH if s in (H,J)]
 for name in ['Châtelet et logis','Tribunes et bâtiments monastiques','Abbatiale']:
  o=scene.objects.get(name)
  if not o:continue
  data=o.data;nn=len(data.polygons);pos=np.empty(nn*3,'f4')
  data.polygons.foreach_get('center',pos);p=np.einsum('ij,kj->ki',np.array(o.matrix_world.to_3x3()),pos.reshape(-1,3))+np.array(o.matrix_world.translation)
  x,y=local(p[:,0],p[:,1]);z=p[:,2];mask=np.zeros(nn,'bool')
  for box in boxes:
   vv,l,h=box
   keep=(z>=l)&(z<=h)&(x>vv[:,0].min()-.42)&(x<vv[:,0].max()+.42)
   ids=np.flatnonzero(keep);xx,yy=x[ids],y[ids];val=np.ones(len(ids),bool)
   for a,b,_,w in planes(box,.24)[2:]:
    val &= a*xx+b*yy+w>=0
   mask[ids]|=val
  bm=bmesh.new();bm.from_mesh(data);bm.faces.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.faces[int(i)]for i in np.where(mask)[0]],context='FACES')
  bm.to_mesh(data);bm.free()
  print('Retrait',name,int(mask.sum()),'faces.')

def maquettes():
 m=Mesh('Anciennes infirmeries • sol de terre cuite et plafond',.004)
 clay=len(mats);jar=clay+1;cream=clay+2;green=clay+3
 mats.extend([mat('Tomette ferrugineuse',(.39,.151,.063),'sol'),mat('Verre clair',(.91,.98,1.)),
              mat('Plâtre et pierre des maquettes',(.723,.598,.413)),mat('Massifs des maquettes',(.138,.174,.072))])
 bs=mats[jar].node_tree.nodes.get('Principled BSDF')
 bs.inputs['Transmission Weight'].default_value=1.;bs.inputs['Roughness'].default_value=.027
 x0,x1=-15.415,.532;y0,y1=-13.74,-10.42
 def box(a,b,c,d,l,h,i):m.block((a,b),(c,d),l,h,i)
 box(x0,x1,y0,y1,79.81,ZP-.009,MORTAR)
 for a,b in divisions(x0,x1,.212,.008):
  for c,d in divisions(y0,y1,.212,.008):box(a+.003,b-.003,c+.003,d-.003,ZP-.012,ZP-rn.uniform(.0,.004),clay)
 box(x0,x1,y0-.015,y1+.016,83.194,83.285,OAK)
 for x in np.arange(x0,x1,.321):
  box(x,x+.112,y0,y1,83.024,83.201,OAK)
  if round((x-x0)/.321)%12==0:box(x-.071,x+.146,y0,y1,82.84,83.071,OAK)
 for a,b,c,d in [(x0,x1,y0-.21,y0),(x0,DX-.538,y1,y1+.22),(DX+.538,x1,y1,y1+.22),
                 (x0-.145,x0,y0,y1),(x1-.202,x1-.187,y0,-13.037),(x1-.202,x1-.187,-10.90,y1)]:
  box(a,b,c,d,80.01,83.24,VOUTE)
 box(DX-.71,DX+.71,y1,y1+.449,82.412,83.225,CUT)
 for i in (-1,1):
  a,b=sorted([DX+i*.561,DX+i*.631]);box(a,b,y1-.064,y1+.639,80.04,82.53,OAK)
 for x in (-3.,-9.73):
  f=Frame((x+1.3,y0),(x-1.3,y0),m)
  for k in (-1,1):
   t=f.L*.5+.283*k
   f.box(t-.263,t+.263,.014,.031,81.115,82.56,FIRE)
   for a in (t-.29,t+.269,t):f.box(a,a+.026,.024,.13,81.115,82.56,OAK)
   for h in np.arange(81.11,82.59,.36):f.box(t-.285,t+.28,.024,.13,h,h+.028,OAK)
  light('Salle des maquettes • fenêtre',(x,y0+.49),81.889,145,.446,(.94,.982,1.))
 m.build()
 e=Mesh('Quatre maquettes • vitrines',.001)
 m=Mesh('Quatre maquettes • bâtiments et jardins',0)
 for j,x in enumerate((-3.,-5.1,-7.2,-9.3)):
  y=-11.06;w=.52
  def rect(a,b,c,d,z,h,i,mesh=e):mesh.block((x+a,x+b),(y+c,y+d),z,h,i)
  for s in (-1,1):
   for k in (-1,1):
    a=w*s;c=w*k;rect(a-.019,a+.019,c-.019,c+.019,80.08,80.98,IRON)
   d=w*s
   rect(-w,w,d-.013,d+.013,80.077,80.117,IRON)
   rect(d-.013,d+.013,-w,w,80.077,80.117,IRON)
   rect(-.519,.519,d-.003,d+.003,81.,81.638,jar)
   rect(d-.003,d+.003,-.518,.518,81.,81.638,jar)
  rect(-.524,.524,-.524,.524,81.638,81.646,jar)
  rect(-.537,.537,-.537,.537,80.921,80.985,IRON)
  rect(-.535,.535,-.535,.535,80.984,81.,cream)
  rect(-.433,-.139,-.49,-.433,81.,81.003,VOUTE)
  # Petites maquettes originales inspirées des silhouettes successives, sans datation.
  m.beam([[(x+(r+rn.uniform(-.02,.02))*cos(a),y+r*sin(a)*.86,81+z+rn.uniform(-.007,.007))for a in np.arange(0,pi*2,.107)]
          for r,z in [(.451,.003),(.373,.033),(.246,.098),(.21,.144),(.132,.193),(.087,.214)]],cream)
  def house(a,c,s,h,z,mden=cream,t=SLATE):
   rect(a-s/2,a+s/2,c-h/2,c+h/2,81.015,z,mden,m)
   m.beam([[(x+u,y+v,z+w) for v,w in ((c-h*.52,0),(c+h*.52,0),(c,h*.51))] for u in(a-.53*s,a+.53*s)],t)
  for k in range(165):
   v=rn.random()*pi*2;r=rn.uniform(.18,.409);p=(x+cos(v)*r,y+.86*r*sin(v));z=81.02+(.407-r)*.57
   if k%5 or j==0:m.lathe(p,[(z-.019,.006),(z+.017,.016),(z+.037,.003)],green,6)
   else:house(p[0]-x,p[1]-y,.032,.026,z+.051)
  house(-.015,.0,[.124,.24,.252,.202][j],.053,[81.232,81.261,81.271,81.278][j])
  if j:
   house(.006,.015,.047,.116,81.254)
   rect(-.021,.024,-.021,.024,81.261,81.327,cream,m)
   m.lathe((x,y),[(81.327,.04),(81.391 if j<3 else 81.457,.002)],SLATE,4,.25*pi)
  if j>=2:
   house(.058,.085,.142,.048,81.248)
   for a in (-.073,-.011):house(a,.091,.016,.058,81.227)
   for y2 in (.062,.121):house(-.042,y2,.061,.014,81.227)
   house(.052,-.08,.103,.03,81.22)
   for a in np.linspace(.85*pi,2.16*pi,10):
    p=(x+.411*cos(a),y+.35*sin(a));m.lathe(p,[(81,.019),(81.072,.019)],cream,12)
    r=(x+.411*cos(a+.45),y+.35*sin(a+.45))
    f=Frame(p,r,m);f.box(0,f.L,-.007,.007,81.,81.061,cream)
  light('Maquette • éclairage chaud',(x,y),82.32,18,.20,(1.,.81,.60))
 m.build();e.build()
def construire(scene):
 global coll,mats
 rn.seed(1212);coll=bpy.data.collections.new('L’ascension • Châtelet et Grand Degré')
 scene.collection.children.link(coll)
 clear(scene)
 mats=palette()
 floors();guard();clartes();logis();bridgetower();lowerdoor();terrace();maquettes()
 bpy.context.view_layer.update()
 print('ASCENSION',sum(len(o.data.polygons)for o in coll.objects if o.type=='MESH'))
 return coll

def clartes():
 # Ciel réfléchi dans les passages étroits. Lumières séparées réglables dans Blender.
 for x,y,z,size,w in [(57.93,-12.18,71.39,2.84,254),(51.16,-15.71,73.18,3.71,790),
                      (38.84,-19.61,77.672,4.38,425),(28.6,-22.01,77.52,3.35,395)]:
  label='Jour diffus • Grand Degré'
  data=bpy.data.lights.new(label,'AREA');data.energy=w;data.shape='DISK';data.size=size;data.color=(.805,.896,1.)
  o=bpy.data.objects.new(label,data);coll.objects.link(o);o.location=world((x,y),z)
