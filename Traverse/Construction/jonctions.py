import bpy,bmesh,math
import numpy as np
from math import pi,cos,sin
from mathutils import Vector,Matrix
from espace import *
import pierre as k
D=bpy.data
def coords(ob):
 a=np.empty(len(ob.data.vertices)*3,np.float32)
 ob.data.vertices.foreach_get("co",a)
 return a.reshape(-1,3)
def mondiaux(ob):
 t=np.array(ob.matrix_world)
 return coords(ob)@t[:3,:3].T+t[:3,3]
def relatif(p):
 x,y=eglise(*p[:,:2].T)
 return np.column_stack([x,y,p[:,2]-BASE])
def erase(ob,indices):
 if not len(indices):return
 if ob.data.users>1:ob.data=ob.data.copy()
 bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.faces[int(i)] for i in indices],context='FACES')
 bm.to_mesh(ob.data);bm.free();ob.data.update()
def supprimer(ob,mask):
 mesh=ob.data
 vert=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get("vertex_index",vert)
 l=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_start',l)
 ma=np.empty(len(l),np.int32);mesh.polygons.foreach_get('material_index',ma)
 v=mondiaux(ob)
 inside=mask(v, np.repeat(ma,np.diff(np.r_[l,len(vert)])),vert)
 remove=np.logical_or.reduceat(inside,l)
 if remove.any():
  print('Dégagé',ob.name,remove.sum(),flush=True)
  erase(ob,np.flatnonzero(remove))
def entaille(ob,x,y,z,w,h,eps=.001):
 # Dégagement local du contre-mur sud. Le nouveau berceau ferme les faces coupées.
 frame=Matrix.Translation(nef(x,y,z))@Matrix.Rotation(ANG,4,'Z')
 mat=frame.inverted()@ob.matrix_world
 bm=bmesh.new();bm.from_mesh(ob.data)
 bm.transform(mat)
 for co,no in [((w,0,0),(1,0,0)),((-w,0,0),(1,0,0)),((0,0,h),(0,0,1)),((0,0,-.008),(0,0,1))]:
  bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],dist=.00002,plane_co=co,plane_no=no)
 def near(f):
  p=f.calc_center_median()
  return abs(p.x)<w and -.008<p.z<h
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if near(f)],context='FACES')
 bm.transform(mat.inverted())
 bm.to_mesh(ob.data);bm.free();ob.data.update()
def cube_light(col,title,xyz,power,color,radius=.17):
 data=D.lights.new(title,'POINT');data.energy=power;data.color=color;data.shadow_soft_size=radius
 o=D.objects.new(title,data);col.objects.link(o);o.location=nef(*xyz)
def finish(m,col,title,x=0,y=0,z=0,angle=0,bevel=.002):
 o=m.obj(col,title,k.MATS,bevel)
 o.location=nef(x,y,z);o.rotation_euler[2]=ANG+angle
 return o
def vantail(col,title,x,y,z,angle,w,h,d,blue=False):
 # +X longe le vantail. Serrure à plaque, anneau forgé, panneaux à plate-bande.
 m=k.Work()
 m.box(.004,w-.004,-.046,.046,.009,h-.009,6)
 for side in [1,-1]:
  ma=12 if side==d and blue else 6
  def relief(a,b,c,e,t,u,material=ma):
   x0,x1=sorted([side*t,side*u])
   m.box(a,b,x0,x1,c,e,material)
  def frame(l,r,u,v,width,dep):
   for a,b in [(l,l+width),(r-width,r)]:relief(a,b,u,v,.046,dep)
   for a,b in [(u,u+width),(v-width,v)]:relief(l+width,r-width,a,b,.046,dep)
  relief(0,w,.007,h-.005,.046,.052)
  frame(0,w,.01,h-.01,.089,.067)
  for a,b in [(0.055,.258),(.304,.688),(.742,.95)]:
   for p,ww,dpth in [(0,.029,.099),(.03,.017,.089),(.049,.014,.079)]:
    frame(.104+p,w-.104-p,h*a+p,h*b-p,ww,dpth)
   relief(.193,w-.193,h*a+.089,h*b-.089,.055,.082)
  mat=8
  ey=.12*side
  for z0 in [.14,h*.286,h*.72,h-.135]:
   p=[(a*w,z0+b)for a,b in [(.025,-.036),(.17,-.025),(.34,-.016),(.38,-.048),(.487,0),(.38,.048),(.34,.016),(.17,.025),(.025,.036)]]
   m.profile(p,*sorted((side*.068,side*.081)),8)
   for q in [.085,.18,.385]:m.ball((w*q,side*.086,z0),.013,.008,.013,8,10)
  h0=1.35;xs=w-.062
  relief(xs-.036,xs+.036,h0-.162,h0+.117,.064,.081,8)
  m.ball((xs,ey*.86,h0),.031,.045,.031,14,10)
  m.tube([(xs+.063*cos(t*pi/20),ey,h0-.073+.078*sin(t*pi/20))for t in range(41)],.010,9,10)
  for xx in [-.021,.021]:
   for zz in [-.142,.093]:m.ball((xs+xx,side*.083,h0+zz),.007,.007,.007,7,10)
 for zz in [.14,h*.286,h*.72,h-.135]:
  m.lathe(.001,0,[(zz+a,r) for a,r in [(-.10,.028),(-.076,.055),(-.071,.046),(.07,.046),(.075,.054),(.097,.035)]],8,18)
 return finish(m,col,title,x,y,z,angle,.002)
def liaison(col):
 # Escalier vers la porte sud du cloître.
 m=k.Work()
 r=1.38
 for sign in [-1,1]:
  x=N+sign*r
  a,b=sorted((x,x+.42*sign))
  m.box(a+.02,b-.02,10.03,18.68,-DZ-.268,2.434,1)
  z=-DZ-.24
  while z<2.41:
   h=min(2.422,z+k.R.uniform(.232,.333))
   y=10.023
   while y<18.66:
    y1=min(18.67,y+k.R.uniform(.24,.752))
    m.box(a+k.R.uniform(-.007,0),b+k.R.uniform(0,.007),y+.0035,y1-.0035,z+.003,h-.004,0)
    y=y1
   z=h
  for v in [10.85,13.23,15.64,18.01]:
   k.column(m,x-sign*.051,v,nord(v+.22)-.08,2.419,.13,small=True)
 for y in [10.85,13.23,15.64,18.01]:
  k.voussoirs(m,N,y-.138,y+.138,2.42,1.225,1.145,.205,True)
 # Berceau continu et doubleaux engagés.
 for j in range(56):
  a=j*pi/56;t=(j+1)*pi/56
  pts=[(N+rad*cos(h),2.411+rr*sin(h)) for rad,rr,h in [(r,1.306,a),(r,1.306,t),(r+.18,1.487,t),(r+.18,1.487,a)]]
  m.profile(pts,9.978,18.66,2)
 for y,h in [(10.027,0),(18.325,-DZ)]:
  if h<0:k.portal(m,N-1.44,N+1.44,y,19.43,h-.026,3.87,N,.718,h+1.81,.931,.234)
  else:
   for x in [-1.08,1.08]:m.box(N+x-.293,N+x+.293,10.035,10.14,h-.01,2.87,0)
   m.box(N-1.41,N+1.41,10.04,10.14,2.70,3.91,0)
 finish(m,col,'Descente du cloître • doubleaux, berceau et parements')
 # Marches à nez arrondi, paliers dallés et main courante.
 m=k.Work()
 cuts=[9.625,10.31,10.98,11.66]+[12.33+.43*i for i in range(11)]+[17.26,17.94,18.53,19.12,19.79,20.35]
 for a,b in zip(cuts,cuts[1:]):
  z=nord((a+b)*.5)
  m.box(N-r-.04,N+r+.04,a,b,-DZ-.36,z-.01,1)
  x=N-r-.03
  while x<N+r+.028:
   t=min(N+r+.03,x+k.R.uniform(.52,1.11))
   if N+r+.03-t<.18:t=N+r+.03
   m.box(x+.002,t-.002,a+.002,b-.002+.018*(12.32<b<16.23),z-.20,z-.002,0)
   x=t
 finish(m,col,'Descente • granite usé des dix degrés',bevel=.008)
 m=k.Work()
 for sign in [-1,1]:
  x=N+sign*.993
  path=[(x,11.62,.87),(x,11.66,.93),(x,12.12,.93),(x,16.42,.93-DZ),(x,16.93,.93-DZ),(x,16.97,.87-DZ)]
  m.tube(path,.028,16,8)
  for v in (11.78,12.75,14.18,15.16,16.78):
   z=.93-DZ*max(0,min(1,(v-12.12)/4.3))
   m.tube([(x,v,z),(x,v,z-.09),(x+sign*.03,v,z-.117),(N+sign*1.39,v,z-.117)],.014,9,8)
   m.ball((N+sign*1.36,v,z-.117),.015,.052,.052,12,8)
 for j,y in enumerate((11.66,14.47,17.04)):
  x=N+1.13*(-1)**j;z=2.11+nord(y)
  m.tube([(N+1.39*(-1)**j,y,z+.23),(x,y,z+.32),(x,y,z+.23)],.016,12,8)
  m.lathe(x,y,[(z+h,r)for h,r in [(.24,.022),(.218,.021),(.133,.104),(.12,.112)]],8,8)
  m.lathe(x,y,[(z-.176,.028),(z-.115,.093),(z-.108,.092)],8,8)
  m.lathe(x,y,[(z-.107,.074),(z+.122,.087)],13,8)
  for t in range(8):
   ang=t*pi/4
   m.tube([(x+r*cos(ang),y+r*sin(ang),z+h)for r,h in [(.076,-.112),(.088,.124)]],.0055,6,8)
  cube_light(col,'Applique • contre-jour',(x-.20*(-1)**j,y,z),21,(1.,.57,.255),.114)
  cube_light(col,'Lueur du berceau',(N,y,2.37),12,(1.,.68,.42),.32)
 finish(m,col,'Appliques et main courante • fer et verre ambré',bevel=0)
