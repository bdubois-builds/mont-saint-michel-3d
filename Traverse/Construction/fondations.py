"""Création des fondations du Mont-Saint-Michel sous Blender 4.5 LTS.
blender -b --factory-startup -P fondations.py
"""
import bpy as b, numpy as np
import random,os,sys
from math import *
from mathutils import Vector as V,Matrix
from pathlib import Path
WD=Path(__file__).resolve().parent;sys.path.insert(0,str(WD))
from crypte_lien import AH,AC,ZH,ZC,h,c,ih
from outils_piliers import Mesh,Surface,granite
from chapelles import P,U,BAYS
r=random.Random(1446);u=r.uniform
Z=V((0,0,1.))
s=b.context.scene
s.name="Les fondations"
for a in list(b.data.objects):b.data.objects.remove(a,do_unlink=True)
for a in list(b.data.collections):b.data.collections.remove(a)
s.unit_settings.system='METRIC'
def group(name,parent):
 col=b.data.collections.new(name);parent.children.link(col);return col
C=group("Les fondations • géométrie et lumières",s.collection)
cobs=group("Les fondations • caméras",s.collection)
def place(name,fn,ang):
 global cg,T
 cg=group(name,C)
 T=Matrix.Translation(fn(0,0,0))@Matrix.Rotation(ang,4,"Z")
def ar(name,loc,dir,size,power,col,sizey=None,spread=175):
 d=b.data.lights.new(name,'AREA');d.shape='RECTANGLE' if sizey else 'DISK'
 d.size=size
 if sizey:d.size_y=sizey
 d.energy=power;d.color=col;d.spread=radians(spread)
 a=b.data.objects.new(name,d)
 cg.objects.link(a);a.rotation_euler=(T.to_3x3()@V(dir)).to_track_quat('-Z','Y').to_euler()
 a.location=T@V(loc)
cams=[]
def cam(name,loc,target,lens,shift=0):
 name=f'F{len(cams)+1:02d} • '+name
 d=b.data.cameras.new(name);d.lens=lens;d.shift_y=shift
 d.clip_start=.04;d.clip_end=700
 a=b.data.objects.new(name,d);cobs.objects.link(a)
 a.location=T@V(loc);a.rotation_euler=(T.to_3x3()@(V(target)-V(loc))).to_track_quat('-Z','Y').to_euler()
 a['exposition']=[.295,.71,.31,.263,.279,.237,.557,.51,.21][len(cams)];cams.append(a)
def vv(p,z):return V((p[0],p[1],z))
def perp(q):return V((-q[1],q[0]))
def angles(n,phase=0):return [2*pi*i/n+phase for i in range(n)]
def unit(t):return V((cos(t),sin(t)))
M=[]
def mat(label,color,rough=.65,metal=0,em=0,wear=0):
 w=Surface(label,color)
 w.set(w.bs,'Roughness',rough);w.set(w.bs,'Metallic',metal)
 if em:w.set(w.bs,'Emission Color',(*color,1));w.set(w.bs,'Emission Strength',em)
 if wear:
  t,p=w.setup()
  if label.startswith('Banc'):p=w.vop('MULTIPLY',p,(.026,1,1))
  nc=w.noise(p,13.3)
  micro=w.noise(p,173,2)
  shade=w.calc('ADD',.05,w.calc('ADD',w.calc('MULTIPLY',t,.384),w.calc('ADD',w.calc('MULTIPLY',micro,.68),w.calc('MULTIPLY',nc,.83))))
  bump=w.bump(micro,wear*.25,.41,w.bump(nc,wear))
  w.finish(w.vop('MULTIPLY',color,shade),norm=bump)
 M.append(w.mat);return len(M)-1
def cut(name,color,intensity):
 w=Surface(name,color)
 t,p=w.setup()
 raw=w.node('TexCoord').outputs['Object']
 z=w.node('SeparateXYZ',{0:raw}).outputs['Z']
 bands=w.noise(w.vop('MULTIPLY',p,(1.2,1.2,.45)),1.6,3)
 pat=w.ramp(t,[(0,(.618,.635,.612)),(.1,(.814,.763,.682)),(.34,(.78,.82,.86)),(.6,(1,.98,.95)),(.87,(1.175,1.12,1.046)),(.96,(.83,.66,.52)),(1,(1.187,1.12,1.07))])
 gr=w.noise(p,322,2.5)
 grain=w.ramp(gr,[(.28,(.24,.218,.18)),(.43,(.878,.874,.848)),(.58,(1.137,1.14,1.133)),(.72,(1.925,1.864,1.76))])
 pits=w.noise(p,51)
 low=w.calc('SUBTRACT',z,w.calc('MULTIPLY',bands,.743))
 moist=w.ramp(low,[(0,(.598,.587,.557)),(.73,(.956,.935,.910)),(1,(1,1,1))])
 a=w.calc('ADD',.441,w.calc('ADD',w.calc('MULTIPLY',bands,.68),w.calc('MULTIPLY',pits,.452)))
 rgb=w.vop('MULTIPLY',w.vop('MULTIPLY',pat,grain),w.vop('MULTIPLY',moist,w.vop('MULTIPLY',color,a)))

 # Les efflorescences traversent les joints. Un second champ suit chaque bloc.
 salt=w.noise(raw,1.875,5)
 chip=w.noise(p,15.61,5)
 mask=w.calc('ADD',salt,w.calc('MULTIPLY',chip,.372))
 exposure=w.ramp(mask,[(.37,(.43,.416,.374)),(.54,(.729,.704,.664)),(.66,(1,1,1)),(.79,(1.153,1.122,1.091)),(.84,(1.36,1.355,1.32)),(.889,(1.746,1.754,1.728))])
 large=w.noise(p,26.7,2.82)
 spots=w.ramp(large,[(.678,(1,1,1)),(.731,(1.874,1.874,1.811)),(.77,(1.932,1.930,1.883))])
 rgb=w.vop('MULTIPLY',rgb,w.vop('MULTIPLY',exposure,spots))

 norm=w.bump(gr,.0009,.402,w.bump(pits,.007*intensity,.526,w.bump(bands,.02*intensity,.687)))
 M.append(w.finish(rgb,w.calc('ADD',.464,w.calc('MULTIPLY',bands,.51)),norm))
 return len(M)-1
gran=cut("Assises brunes • granit et veinures",(.294,.267,.233),1)
pale=cut("Pierre blonde • grain fin",(.388,.359,.302),.86)
soot=cut("Suie et granit • contre-cœur",(.134,.102,.082),1.18)
M.append(granite());floor=len(M)-1
joint=mat("Joints • chaux et sable",(.373,.334,.279),wear=.0068)
lime=mat("Plâtre fin des voûtains",(.595,.561,.487),wear=.004)
iron=mat("Fer patiné",(.047,.037,.031),.38,.71,wear=.002)
wood=mat("Bancs • chêne",(.129,.058,.024),.41,wear=.005)
gold=mat("Or bruni",(.752,.458,.142),.35,.67,wear=.002)
dark=mat("Bois noir • sculpture",(.023,.015,.012),.392,wear=.0011)
blue=mat("Lapis du globe",(.038,.146,.267),.386,wear=.0009)
glass=mat("Lumière du jour • verre",(.686,.826,1.),.26,.18,4.1,wear=.002)
emerald=mat('Vitrail émeraude',(.187,.578,.319),.257,.35,2.054,wear=.004)
limefill=mat("Lits de chaux • polis par le passage",(.338,.318,.293),.188,wear=.00041)
amber=mat("Lueur d'ambre",(.96,.525,.214),.29,0,11.)
tile=mat("Terre rouge estampée",(.191,.086,.035),.464,wear=.002)
clay=mat("Barbotine dorée",(.542,.397,.217),.499,wear=.0017)
class Batch(Mesh):
 def finish(self,name,bevel=0,stone=False,smooth=False,normals=True,foot=False):
  if not self.f:return
  o=self.obj(cg,name,M,bevel,normals);o.matrix_world=T.copy()
  if smooth:
   d=o.data
   d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),dtype=bool))
   d.set_sharp_from_angle(angle=.66)
  if foot:o["sol"]=True
  return o
 def ball(self,p,axes,ma,n=24,m=16):
  p=V(p);a,b,h=axes
  disc=[V((a*cos(t),b*sin(t),0))for t in angles(n)]
  self.beam([[p+q*max(cos(t),.0004)+Z*h*sin(t)for q in disc]for t in np.linspace(-pi/2,pi/2,m+1)],ma)
 def lathe(self,p,profile,ma,n=32,ph=0):
  disc=[unit(t)for t in angles(n,ph)]
  self.beam([[vv(V(p)+q*r,z)for q in disc]for r,z in profile],ma)
 def box(self,x1,x2,y1,y2,z1,z2,ma):
  self.slab(((x1,y1),(x2,y1),(x2,y2),(x1,y2)),z1,z2,ma)
 def wire(self,path,r,ma,n=8,axis=None):
  prev=V(axis) if axis is not None else None;rows=[]
  for i,p in enumerate(path):
   t=(V(path[min(i+1,len(path)-1)])-V(path[max(0,i-1)])).normalized()
   v=t.cross(prev if prev is not None else (Z if abs(t.z)<.94 else V((1,0,0)))).normalized()
   prev=v.cross(t)
   rows.append([V(p)+r*(cos(a)*prev+sin(a)*v)for a in angles(n)])
  self.beam(rows,ma)
 def rod(self,a,b,r,ma,n=8):self.wire([a,b],r,ma,n)
def gothic(w,h,N=32):
 # de gauche à droite
 if h<w/2:
  R=h*.5+w*w/(8*h);t=asin(w/(2*R))
  return [(R*sin(u),h-R*(1-cos(u))) for u in np.linspace(-t,t,N+1)]
 R=w*.25+h*h/w;t=acos(1-w/(2*R))
 pts=[(-w/2+R*(1-cos(a)),R*sin(a))for a in np.linspace(0,t,N//2+1)]
 return pts+[(-x,y)for x,y in reversed(pts[:-1])]
class Wall:
 # la gauche du vecteur A vers B est le côté extérieur
 def __init__(self,m,a,b):
  self.o=V(a);q=V(b)-self.o
  self.L=q.length;self.q=q.normalized();self.n=perp(self.q)
  self.m=m
 def at(self,x,d,z=0):return vv(self.o+self.q*x+self.n*d,z)
 def pr(self,path,d0,d1,ma):
  self.m.beam([[self.at(t,d,z)for t,z in path]for d in [d0,d1]],ma)
 def box(self,l,r,d0,d1,z0,z1,ma):
  if abs(z1-z0)<.00001 or r-l<.00001:return
  self.pr([(l,z0),(r,z0),(r,z1),(l,z1)],d0,d1,ma)
 def dress(self,l,r,z0,z1,ma,dep=.0,d=0):
  h=z0
  while h<z1-.018:
   z=min(z1,h+u(.233,.409))
   if z1-z<.105:z=z1
   x=l
   while x<r-.015:
    y=min(r,x+u(.274,.906))
    if r-y<.165:y=r
    e=u(.0036,.008);v=[(x+e,h+e),(y-e,h+e),(y-e,z-e),(x+e,z-e)]
    g=u(.007,.019);bump=u(.003,.006)
    rows=[[self.at(i,d+dep+.002,j)for i,j in v],[self.at(i,d-g+bump,j)for i,j in v],
          [self.at(i+copysign(u(.002,.006),x+y-2*i),d-g+u(-.0024,.0024),j+copysign(u(.002,.006),z+h-2*j))for i,j in v]]
    self.m.beam(rows,ma)
    x=y
   h=z
 def field(self,l,r,z0,z1,ma,dep=.44):
  if z1<=z0+.001 or r-l<.015:return
  self.box(l,r,0,dep,z0,z1,joint)
  self.dress(l,r,z0,z1,ma)
 def hood(self,x,w,s,h,t,ma,deep=.44,front=-.05):
  n=max(12,round((h+w*.44)*8)*2)
  path=[V((x+p,s+q))for p,q in gothic(w,h,n)]
  axis=[perp((path[min(i+1,n)]-path[max(i-1,0)]).normalized()) for i in range(n+1)]
  for j in range(0,n,2):
   rows=[]
   for i in range(j,j+3):
    p=path[i].lerp(path[j+1],.036)
    rows.append([self.at(p.x+a*axis[i].x,d,p.y+a*axis[i].y) for a,d in [(0,deep),(-.008,deep-.01),(-.012,front+.013),(.006,front),(t-.006,front),(t,front+.007),(t,deep)]])
   self.m.beam(rows,ma)
 def wall(self,zmax,openings=(),ma=gran,dep=.44,zmin=-.03):
  left=0
  for x,w,z,s,h in sorted(openings):
   a,b=x-w/2,x+w/2
   self.field(left,a,zmin,zmax,ma,dep);left=b
   self.field(a,b,zmin,z,ma,dep);self.field(a,b,s+h,zmax,ma,dep)
   path=[(x+p,s+q)for p,q in gothic(w,h)]
   self.pr([*path,(b,s+h+.013),(a,s+h+.013)],0,dep,ma)
   for t,sign in [(a,-1),(b,1)]:
    n=ceil((s-z)/.36)
    for k in range(n):
     z0=z+(s-z)*k/n+.004;z1=z+(s-z)*(k+1)/n-.003
     p,q=sorted([t-sign*.009,t+sign*u(.26,.38)])
     self.box(p,q,-.031,dep,z0,z1,ma)
   self.hood(x,w,s,h,.28,ma,dep)
  self.field(left,self.L,zmin,zmax,ma,dep)
 def glass(self,x,w,z,s,h,dep,power,dia=True):
  a,b=x-w/2,x+w/2
  self.pr([(a,z),*[(x+p,s+q)for p,q in gothic(w,h)],(b,z)],dep,dep+.02,glass)
  for zz in np.arange(z,s,.537):
   self.m.rod(self.at(a,dep-.036,zz),self.at(b,dep-.036,zz),.012,iron)
  if dia:
   for sign in [1,-1]:
    lo,hi=(a,b) if sign>0 else (b,a)
    k=1.61
    for zz in np.arange(z-k*w,s,.19):
     d1=max(0,(z-zz)/k);d2=min(w,(s-zz)/k)
     if d2>d1+.012:self.m.rod(self.at(lo+sign*d1,dep-.009,zz+k*d1),self.at(lo+sign*d2,dep-.009,zz+k*d2),.00315,iron,5)
  if power:ar('Jour • embrasure',self.at(x,dep-.045,(z+s)/2),vv(-self.n,-.025),w*.90,power,(.694,.817,1),s-z-.04,132)
def pave(m,x0,x1,y0,y1,regular=False,z=0):
 m.box(x0,x1,y0,y1,z-.18,z-.0043,limefill if regular else joint)
 y=y0
 while y<y1-.024:
  ymax=min(y1,y+u(.512,.737) if regular else y+u(.385,.754))
  if y1-ymax<.19:ymax=y1
  x=x0
  while x<x1-.024:
   xmax=min(x1,x+(u(.746,.852)if regular and x>x0 else u(.424,1.061)))
   if x1-xmax<.193:xmax=x1
   gap=.004 if regular else u(.005,.011)
   poly=[V((x+gap,y+gap)),V((xmax-gap,y+gap)),V((xmax-gap,ymax-gap)),V((x+gap,ymax-gap))]
   center=sum(poly,V((0,0)))/4
   points=[]
   for i,v in enumerate(poly):
    ch=u(.001,.016 if regular else .031)
    points+= [v.lerp(poly[k%4],ch)for k in (i-1,i+1)]
   h=z+u(-.0024,.0024)
   m.beam([[vv(p,-.034+z) for p in points],[vv(p,h-.006)for p in points],[vv(p.lerp(center,u(.009,.017)),h+u(-.0011,.0011))for p in points]],floor)
   x=xmax
  y=ymax


# Chaque demi-voûtain est défini par le doubleau et la nervure rejoignant la clé.
rads={}
def key(a):return tuple(round(f,2)for f in a)
class Vault:
 def __init__(self,z1,z2,light):
  self.m=Batch();self.f=Batch();self.edges=set()
  self.spring=z1;self.z=z2;self.light=light
 def arch(self,a,p,z,hype):
  q=(p-a).normalized()
  a=a+q*min((p-a).length*.75,max(0,rads.get(key(a),0)-.03))
  h=self.spring
  return [vv(a.lerp(p,t*t),h+(z-h)*t*sqrt((2-hype)-(1-hype)*t*t)) for t in (i/30 for i in range(31))]
 def rib(self,a,path,edge=False):
  w=(.115 if edge else .088) if self.light else (.158 if edge else .106)
  d=.172 if edge else .132
  ma=pale if self.light else gran
  v=vv(perp((path[-1].xy-a).normalized()),0)
  side=[(-1,-.63),(-1,.22),(-.89,.34),(-.78,.36),(-.64,.47),(-.55,.63),(-.49,.788),(-.326,.932),(-.141,.996)]
  prof=side+[(0,1)]+[(-x,y)for x,y in side[::-1]]
  rows=[]
  for i,p in enumerate(path):
   axis=v.cross((path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized())
   taper=min(.999,.16+i*.149) if not self.light else 1.
   rows.append([p+w*x*v+d*y*axis*taper for x,y in prof])
  for i in range(0,len(rows)-1,3):
   last=min(i+3,len(rows)-1)
   part=rows[i:last+1]
   if len(part)<2:continue
   part[0]=[v.lerp(t,.026)for v,t in zip(part[0],part[1])]
   part[-1]=[v.lerp(t,.026)for v,t in zip(part[-1],part[-2])]
   self.m.beam(part,ma)
 def patch(self,path,other):
  m=self.f;ma=lime if self.light else joint
  for i,(a,b)in enumerate(zip(path,other)):
   j=len(m.v);m.v.extend([tuple(a),tuple(b)]);m.s.extend([.48,.48])
   if not i:continue
   m.face((j-2,j-1,j+1,j),ma)
 def bay(self,poly,hole=False):
  poly=list(map(V,poly))
  o=sum(poly,V((0,0)))/len(poly)
  zc=self.z
  if hole:
   # Polygone tangent masqué par l'anneau de l'oculus.
   for p in poly:
    q=o+.407*(p-o).normalized()
    self.rib(p,self.arch(p,q,zc,.061))
  else:
   for p in poly:self.rib(p,self.arch(p,o,zc,.03))
   self.m.lathe(o,[(.123,zc-.181),(.143,zc-.163),(.123,zc+.08)],pale,24)
   if self.light:
    for a in angles(6):
     self.m.ball(vv(o+unit(a)*.064,zc-.173),(.042,.041,.03),pale,10,6)
  for j,a in enumerate(poly):
   b=poly[j-1];e=(a+b)*.5
   pathkey=tuple(sorted([key(a),key(b)]))
   z=self.z-(.193 if self.light else .29)
   for p in [a,b]:
    ee=self.arch(p,e,z,.438)
    if pathkey not in self.edges:self.rib(p,ee,True)
    if hole:
     q=o+.407*(p-o).normalized()
     other=self.arch(p,q,zc,.061)
     m=self.f;k=len(m.v)
     q2=o+.407*(e-o).normalized()
     m.v.extend([tuple(x)for x in (other[-1],ee[-1],vv(q2,zc))]);m.s.extend([.48]*3)
     m.face((k,k+1,k+2),joint)
    else:other=self.arch(p,o,zc,.03)
    self.patch(ee,other)
   self.edges.add(pathkey)
  if hole:
   profile=[(.605,zc+.061),(.565,zc-.095),(.527,zc-.118),(.535,zc-.145),(.475,zc-.188),(.416,zc-.157),(.401,zc-.098),(.359,zc-.091),(.323,zc-.047),(.32,zc+.89),(.55,zc+.89)]
   for i in range(16):
    self.m.beam([[vv(o+unit(a)*r,z)for r,z in profile]for a in np.linspace(2*pi*i/16+.004,2*pi*(i+1)/16-.004,6)],pale)
   self.m.lathe(o,[(.326,zc+.85),(.326,zc+.862)],glass)
   for x in np.arange(-.30,.301,.10):
    for u1,v1 in ((V((1,0)),V((0,1))),(V((0,1)),V((1,0)))):
     self.m.rod(*[vv(o+u1*x+v1*y*.36,zc+.79)for y in [-1,1]],.013,iron)
   ar("Jour • oculus",vv(o,zc+.41),(0,0,-1),.47,181,(.62,.784,1))
 def finish(self,n):
  self.m.finish(n+" • clés, arcs et voussoirs",smooth=True)
  self.f.finish(n+" • voûtains",smooth=True)
def motifs(m,p):
 for a in angles(12):
  e=unit(a);l=perp(e)
  rows=[]
  for R,z,w in [(.189,4.495,.011),(.208,4.536,.039),(.254,4.592,.058),(.278,4.637,.056),(.304,4.663,.044),(.312,4.677,.034),(.32,4.66,.028),(.307,4.641,.013)]:
   rows.append([vv(p+(R+h*w)*e+w*x*l,z)for h,x in ((.224,0),(0,.73),(.052,.96),(-.42,1),(-.35,0),(-.42,-1),(.03,-.98),(0,-.64))])
  m.beam(rows,pale)
  for sign in (-1,1):
   root=p+.233*e+.029*sign*l
   m.wire([vv(root+t*sign*l+d*e,h)for d,t,h in [(0,0,4.56),(.035,.016,4.608),(.057,.033,4.626),(.056,.035,4.611)]],.01,pale)
def hcolumn(m,point,free):
 p=V(point)
 m.lathe(p,[(.345,-.015),(.345,.241),(.32,.294),(.32,.425),(.294,.452)],pale,8,pi/8)
 m.lathe(p,[(.259,.452),(.276,.476),(.271,.502),(.231,.514),(.204,.541),(.203,.573),(.217,.585),(.196,.604)],pale,48)
 N=3 if free else 12
 for j in range(N):
  z=.596+3.854*j/N;h=3.854/N;rad=u(.191,.194)
  m.lathe(p,[(rad-.004,z),(rad,z+.006),(rad,z+h-.006),(rad-.004,z+h)],gran if free else pale,48)
 m.lathe(p,[(.191,4.424),(.207,4.436),(.212,4.450),(.209,4.466),(.194,4.481),(.194,4.495),(.226,4.584),(.266,4.659),(.296,4.684),(.305,4.711),(.291,4.734),(.338,4.761),(.348,4.785),(.341,4.815),(.328,4.829),(.307,4.832),(.304,4.86)],pale,48)
 motifs(m,p)
def bench(m,x,y):
 m.box(x-1.01,x+1.01,y-.171,y+.165,.411,.465,wood)
 m.box(x-1.03,x+1.03,y-.221,y-.193,.646,.843,wood)
 for a in [x-.839,x+.839]:
  m.box(a-.076,a+.076,y-.197,y+.144,.014,.419,wood)
  m.box(a-.029,a+.029,y-.192,y-.151,.159,.856,wood)
  for z in [.672,.797]:m.rod((a,y-.171,z),(a,y-.147,z),.008,iron)
 m.box(x-.98,x+.98,y-.023,y+.023,.113,.167,wood)
def light_window(w):
 x=w.L/2
 front=(x,2.94,.27,4.714,1.941)
 w.wall(8.352,[front],pale,1.148)
 # Paire de lancettes, meneau et traverse
 a=Wall(w.m,w.at(x-1.48,.96).xy,w.at(x+1.48,.96).xy)
 slots=[(i,.627,.52,5.271,.437)for i in [.965,1.995]]
 a.wall(6.78,slots,pale,.221,.256)
 for p,t,z,s,h in slots:
  a.glass(p,t,z,s,h,.176,52)
  a.box(p-t/2-.033,p+t/2+.033,-.021,.243,2.331,2.613,pale)
 for x0 in (x-1.375,x+1.375):
  w.box(x0-.216,x0+.216,-.012,.897,.244,.475,pale)

def hearth(m,y):
 # Les deux hottes en pierre, portées par des plates-bandes.
 f=Wall(m,(17.14,y-2.42),(17.14,y+2.42))
 f.wall(8.44,[(2.42,3.74,-.05,2.12,.28)],gran,1.04)
 w=Wall(m,f.at(.48,1.041).xy,f.at(4.365,1.041).xy)
 w.wall(3,ma=soot,dep=.253)
 for x in (.396,4.444):
  for j in range(7):f.box(x-.234,x+.234,-.772,.171,.26*j-.01,.26*j+.244,gran)
  f.box(x-.271,x+.271,-.836,.055,1.813,1.929,pale)
  f.box(x-.306,x+.306,-.924,.011,1.906,2.068,gran)
  f.box(x-.364,x+.364,-1.002,.11,2.056,2.112,pale)
 f.box(.01,4.83,-1.016,.079,2.228,2.51,gran)
 for j in range(11):
  a=.301+j*4.238/11;bb=.291+(j+1)*4.238/11
  k=u(.012,.026) if j%3 else u(.068,.145)
  f.pr([(a,2.142+k),(a+k,2.114+u(-.021,.012)),(bb,2.10),(bb+(bb-2.42)*.128,2.516),(a+(a-2.42)*.128,2.516)],-1.036+u(-.009,.004),-.793,pale)
 f.box(.037,4.799,-1.112,.11,2.507,2.614,pale)
 def mouth(z):
  ratio=(z-2.608)/(7.992-2.608)
  return .373+1.337*ratio,.968-.856*ratio
 m.beam([[f.at(x,d,z)for x in (l,4.84-l)for d in ((.084,-dp)if x==l else(-dp,.084))]for z in [2.608,7.989]for l,dp in [mouth(z)]],joint)
 z0=2.62
 while z0<7.982:
  z1=min(z0+u(.288,.353),7.988)
  x=0
  while x<.998:
   q=min(1,x+u(.421,.804)/(4.84-2*mouth(z0)[0]))
   if 1-q<.075:q=1
   pts=[]
   for z,t in [(z0,x+.001),(z0,q-.001),(z1,q-.001),(z1,x+.001)]:
    l,g=mouth(z);pts.append((l+t*(4.84-2*l),-g-.011+u(-.004,.004),z))
   m.beam([[f.at(a,d+i,v)for a,d,v in pts]for i in [.034,0]],pale,u(.33,.81))
   x=q
  z0=z1+.009
def applique(m,p,n):
 # Chaque petit luminaire mural dirige son faisceau vers la pierre.
 p=V(p)+V(n)*.078
 m.lathe(p,[(.042,1.63),(.056,1.651),(.056,1.79)],iron)
 m.lathe(p,[(.043,1.791),(.043,1.795)],amber)
 ar('Applique • lueur sur les assises',vv(p,1.7958),vv(-V(n)*.24,1),.077,5.72,(1,.477,.148),spread=161)
def sud(m):
 f=Wall(m,(50.621,-1.37),(17.14,-1.37))
 slots=[(50.621-k,1.342,.601,3.148,.163)for k in [20.40,23.11,25.50]]
 holes=[]
 for k in [43.43,48.19]:
  for e in [-1,1]:
   holes.append((50.621-k+e*.378,.521,1.17 if k<46 else .487,3.184 if k<46 else 5.16,.519))
 f.wall(8.413,slots+holes+[(50.621-38.47,.941,-.02,1.918,.125)]+[(50.621-33.885,1.833,-.02,1.854,.174)],pale,.466)
 t=50.621-38.47
 f.box(t-.477,t+.478,.172,.224,-.03,2.143,dark)
 for j in range(7):
  l=t-.472+.944*j/7
  f.box(l+.001,l+.135,.133,.174,.005,2.141,wood)
 for z in [.411,1.51]:f.box(t-.461,t+.144,.127,.134,z-.018,z+.018,iron)
 m.wire([f.at(t+.352+.06*cos(a),.062,1.069+sin(a)*.06)for a in np.linspace(0,tau,20)],.009,iron)
 m.rod(f.at(t+.352,.044,1.131),f.at(t+.352,.133,1.131),.014,iron)
 for x,t,z,top,roof in holes:
  start=len(m.shade)
  f.glass(x,t,z,top,roof,.452,49 if x<4 else 0)
  if x>4:
   m.shade[start:]=[emerald if q==glass else q for q in m.shade[start:]]
   ar('Lueur émeraude', f.at(x,.36,(z+top)/2),vv(-f.n,0),.5,33,(.338,1,.567),2.011,128)
  else:
   f.box(x-.303,x+.303,-.051,.461,2.338,2.551,pale)
   ar('Reflets des baies du midi', f.at(x,.014,3.96),(-.816,1,-1.105),.375,199,(1,.77,.465),1.315,6.6)
 # Foyer de salle dans le gouttereau. Le dessin de ses moulures est interprété.
 t=50.621-33.885
 for x in [t-1.01,t+1.01]:
  for j in range(7):
   z=j*.245
   f.box(x-.16,x+.16,-.278,.461,z,z+.239,gran)
  f.box(x-.188,x+.188,-.323,.374,1.7,1.865,pale)
  f.box(x-.198,x+.198,-.437,.374,1.853,1.995,gran)
 f.box(t-1.258,t+1.258,-.513,.16,1.926,2.232,gran)
 f.box(t-1.323,t+1.323,-.579,.16,2.221,2.302,pale)
 f.box(t-1.,t+1.,.423,.528,-.05,2.35,soot)
 w=Wall(m,f.at(t-.992,.42).xy,f.at(t+.992,.42).xy)
 w.dress(0,w.L,0,2.185,soot)

def salle():
 place('Le double vaisseau • salle des Hôtes',h,AH)
 X=[17.14+i*4.783 for i in range(8)];Y=[-1.37,3.47,8.31]
 m=Batch();pave(m,15.89,X[7]+.968,-1.49,9.28,True)
 m.finish("Dalles blondes • salle des Hôtes",foot=True)
 m=Batch()
 for i in range(7):light_window(Wall(m,(X[i],8.31),(X[i+1],8.31)))
 for j in range(2):light_window(Wall(m,(X[7],Y[j+1]),(X[7],Y[j])))
 m.finish("Lancettes • vitraux, plombs et embrasures")
 m=Batch()
 for i in range(2):hearth(m,(Y[i]+Y[i+1])/2)
 m.finish("Âtres jumelés, hottes et plates-bandes",smooth=True)
 m=Batch()
 sud(m)
 m.finish("Les trois portes du mur sud")
 m=Batch()
 for x in [29.05,43.36,48.07]:bench(m,x,-.956)
 m.finish('Bancs le long du mur sud',.006)
 m=Batch();v=Vault(4.823,8.15,True)
 for i,x in enumerate(X):
  for j,y in enumerate(Y):
   hcolumn(m,(x,y),j==1 and 0<i<7)
   rads[key((x,y))]=.126
 for i in range(7):
  for j in range(2):
   v.bay([(X[i],Y[j]),(X[i],Y[j+1]),(X[i+1],Y[j+1]),(X[i+1],Y[j])])
 m.finish('Crochets et feuillages • colonnes de la salle',smooth=True)
 v.finish('Quatorze travées')
 m=Batch()
 for j in range(7):
  for x in [X[j]+.489,X[j+1]-.489]:applique(m,(x,8.287),(0,-1))
  if j>1:
   for x in [X[j]+.475,X[j+1]-.475]:applique(m,(x,-1.348),(0,1))
 for j in (0,1):
  for y in (Y[j]+.533,Y[j+1]-.533):applique(m,(50.594,y),(-1,0))
 m.finish("Feux muraux",smooth=True)
 cam('Sous les crochets',(22.348,1.527,1.397),(45,4.124,3.806),18.7,.078)
 cam('Les deux cheminées',(28.694,6.38,1.51),(17.18,3.66,2.98),21,.071)
 cam('Les trois passages',(25.21,5.756,1.52),(22.791,-1.49,2.85),22,.037)
 cam('Branches du chapiteau',(34.22,1.91,3.63),(36.21,3.47,4.705),51)


def flight(m,a,b,w,N,z,zz):
 A,B=V(a),V(b)
 L=(B-A).length;q=(B-A).normalized();l=perp(q)
 if z<.03:
  m.beam([[vv(p+(.5*w-.012)*k*l,-.241 if i else a-.151)for k,i in [(-1,0),(1,0),(1,1),(-1,1)]]for p,a in [(A,z),(B,zz)]],gran)
 d=(zz-z)/N
 for i in range(1,N+1):
  top=z+d*i;x=L*(i-1)/N;t=L*i/N
  outline=[(x,top-.241),(x,top-.062),(x-.013,top-.034),(x-.015,top-.013),(x-.004,top-.003),(x+.014,top),(t,top),(t,top-.244)]
  m.beam([[vv(A+q*x+w*f*l,z-((.010*(1-abs(2*f)))if j in (3,4,5)else 0))for j,(x,z)in enumerate(outline)]for f in (-.5,-.37,-.19,.03,.27,.40,.5)],pale)
 m.beam([[vv(p+.5*w*k*l,a-y-.069)for k,y in [(-1,.214),(-1,-.012),(1,-.012),(1,.214)]]for p,a in [(A,z),(B,zz)]],joint)
def handrail(m,A,B,offset):
 a,b,w=V(A),V(B),V(offset)
 points=[a+w,a,a.lerp(b,.5),b,b+w];m.wire(points,.026,iron,12)
 for t in np.arange(.105,.964,.198):
  p=a.lerp(b,t)-Z*.096
  m.rod(p,p+Z*.091,.013,iron);m.rod(p,p+w,.017,iron)
  m.rod(p+w*.87,p+w,.036,iron,12)
def lampe(m,location,power):
 p=V(location)
 m.rod(p+Z*.161,p+Z*(.81 if p.z<7.0 else 12.877-p.z),.009,iron)
 m.lathe(p.xy,[(.082,p.z),(.086,p.z+.184)],iron)
 m.lathe(p.xy,[(.067,p.z-.005),(.067,p.z+.011)],amber)
 ar('Ampoule • ivoire',p-Z*.014,(0,0,-1),.124,power,(1,.594,.305),spread=151)
def descente():
 place('De la table des moines aux cryptes',h,AH)
 m=Batch()
 for x in [20.40,23.11]:flight(m,(x,.26),(x,-4.88),1.54,14,0,2.44)
 flight(m,(25.50,.26),(25.5,-1.576),1.54,5,0,.87)
 flight(m,(24.25,-7.407),(29.83,-7.407),2.119,18,2.44,5.55)
 flight(m,(29.83,-4.635),(23.63,-4.635),2.752,20,5.55,9.0)
 pave(m,17.817,24.251,-8.451,-4.879,True,2.44)
 pave(m,29.829,31.846,-8.451,-3.286,True,5.55)
 pave(m,17.817,23.634,-6.012,-3.285,True,9.0)
 pave(m,18.195,20.018,-3.286,-1.904,True,9.0)
 m.finish('Marches • trois volées et paliers',foot=True)
 m=Batch()
 w=Wall(m,(21.916,-1.89),(16.46,-1.89))
 w.wall(15.541,[(21.916-19.11,1.797,8.925,10.96,1.19)],pale,1.327,8.882)
 w=Wall(m,(17.816,-3.294),(31.851,-3.294))
 w.wall(12.904,[(19.11-17.816,1.797,8.918,10.96,1.19)],gran,.064,5.24)
 # Murs des volées basses.
 for x in [20.4,23.11]:
  for k in [-1,1]:
   t=x+k*.708
   a,b=[(t,y)for y in [-4.885,-1.829]]
   f=Wall(m,*((a,b)if k<0 else (b,a)))
   f.wall(5.59,ma=gran)
   handrail(m,(x+k*.616,-1.831,1.996),(x+k*.616,-4.843,3.309),(k*.093,0,0))
  m.box(x-.745,x+.745,-4.919,-1.816,5.53,5.64,gran)
 for a,b in [(17.817,19.683),(21.117,22.39),(23.83,24.25)]:
  Wall(m,(a,-4.89),(b,-4.89)).wall(5.607,ma=gran)
 Wall(m,(24.25,-4.89),(24.25,-6.05)).wall(5.446)
 m.box(17.815,24.24,-6.02,-4.83,5.391,5.549,gran)
 # Murs et noyau de l'escalier en retour.
 Wall(m,(17.82,-8.45),(17.82,-3.21)).wall(12.944)
 Wall(m,(29.83,-6.01),(17.82,-6.01)).wall(12.922,dep=.344,zmin=5.401)
 Wall(m,(24.25,-6.36),(29.83,-6.36)).wall(12.912,dep=.341,zmin=2.24)
 Wall(m,(17.82,-6.369),(24.25,-6.369)).wall(12.912,dep=.34,zmin=5.399)
 Wall(m,(31.85,-8.45),(17.82,-8.45)).wall(12.92,[(31.85-20.4,1.824,2.34,4.39,.87)])
 w=Wall(m,(31.84,-3.21),(31.84,-8.47))
 openings=[(w.L/2+i*1.196,.743,6.43,10.323,.441)for i in [-1,1]]
 w.wall(12.904,openings)
 for slot in openings:w.glass(*slot,.436,203)
 m.box(17.788,31.89,-8.49,-3.225,12.85,13.004,gran)
 for x in np.arange(17.88,31.96,.69):m.box(x,x+.141,-8.46,-3.225,12.626,12.856,wood)
 handrail(m,(24.38,-8.354,3.54),(29.75,-8.354,6.481),(0,-.091,0))
 handrail(m,(23.72,-5.909,9.912),(29.71,-5.909,6.652),(0,-.108,0))
 for goal,watts in [((19.32,-4.378,12.447),43),((23.71,-4.39,12.443),56),((20.42,-5.48,5.244),26),((23.08,-5.49,5.243),29),((24.124,-7.35,7.61),35)]:
  lampe(m,goal,watts)
 # Vantaux rabattus. Le dernier passage, non relevé, reste fermé.
 for i,x in enumerate([20.4,23.11,25.5]):
  if i<2:
   k=-1 if i==0 else 1
   f=Wall(m,(x+.675*k,-1.326),(x+.816*k,.094))
  else:f=Wall(m,(x-.684,-1.523),(x+.695,-1.523))
  for j in range(9):f.box(j*f.L/9+.0013,(j+1)*f.L/9,-.031,.032,.887,3.219 if i!=2 else 3.388,wood)
  for side in [-1,1]:
   for z in [1.263,2.868]:
    f.box(.016,1.266,-.042*side,-.03*side,z-.033,z+.033,iron)
    for t in np.arange(.039,1.25,.225):m.rod(f.at(t,-.042*side,z),f.at(t,-.047*side,z),.01,iron)
   m.wire([f.at(1.136+sin(a)*.064,side*.122,1.91+cos(a)*.064)for a in np.linspace(0,tau,18)],.013,iron)
   m.rod(f.at(1.136,side*.033,1.976),f.at(1.136,side*.133,1.976),.015,iron)
 m.finish("Descente • murs, lumière et ferronneries")
 m=Batch()
 # Le petit passage réunit deux axes différents.
 a,b=[V((20.4+k*1.174,-8.84))for k in [-1,1]]
 p,q=[V(ih(*c(5.5+k*1.16,12.79))[:2])for k in [-1,1]]
 for left,right in [(p,a),(b,q)]:Wall(m,left,right).wall(5.786,zmin=2.423)
 m.slab([a,b,q,p],5.723,5.825,gran)
 for t in [0.12,.88]:
  w=Wall(m,p.lerp(a,t),q.lerp(b,t))
  w.hood(w.L/2,w.L-.049,4.453,1.152,.32,gran,.171)
 mid=vv((p+a+b+q)/4,5.542)
 lampe(m,mid,23)
 m.finish('Passage de la Merveille • ébrasements')
 m=Batch();a.y+=.39;b.y+=.39;p+=V((.065,-.342));q+=V((.065,-.342))
 m.slab([a,b,q,p],2.204,2.431,joint)
 for j in range(9):
  for k in range(3):
   poly=[a.lerp(b,l).lerp(p.lerp(q,l),y)for l,y in [((k+.01)/3,(j+.009)/9),((k+.99)/3,(j+.009)/9),((k+.99)/3,(j+.991)/9),((k+.01)/3,(j+.991)/9)]]
   m.slab(poly,2.401,2.443+u(-.002,.002),floor)
 m.finish('Passage • pierre usée',foot=True)


def pillar(m,p,r):
 # Assises de claveaux. Le vide entre les pierres révèle la chaux.
 f=r/.761
 h=.616*f
 q=V(p)
 m.lathe(p,[(r*1.211,-.012),(r*1.21,h*.446),(r*1.175,h*.518)],gran,12,pi/12)
 for j in range(12):
  lo=tau*(j+.5)/12+.006
  hi=lo+tau/12-.012
  rows=[]
  for t in (0,.055,.262,.491,.719,.932,1):
   v=unit(lo).lerp(unit(hi),t)
   chipped=u(.004,.021)
   rows.append([vv(q+v*r*d,z) for d,z in ((1.198,-.018),(1.231,-.013),(1.234-chipped*.125,h*.436-chipped),(1.216,h*.437),(1.175,h*.491))])
  m.beam(rows,gran)
 m.lathe(p,[(r*i,h*j) for i,j in [(1.121,.499),(1.132,.526),(1.128,.544),(1.155,.558),(1.18,.594),(1.18,.624),(1.141,.681),(1.113,.693),(1.096,.728),(1.092,.771),(1.107,.796),(1.103,.852),(1.059,.867),(1.045,.94),(1.003,.976),(1.003,1.01)]],gran,60)
 m.lathe(p,[(r-.003,h),(r-.003,6.291)],joint,64)
 z=h
 i=0
 while z<6.209:
  end=z+u(.227,.372)
  n=max(4,round(tau*r/.729))
  a=tau*(i%2)*.50/n
  slots=[a]+[a+tau*(j+u(-.185,.185))/n for j in range(1,n)]+[a+tau]
  for j in range(n):
   lo,hi=slots[j]+.005/r,slots[j+1]-.005/r
   f1,f2=z+u(.005,.009),end-u(.006,.009)
   off=u(.000,.007)
   rows=[]
   for k,t in enumerate(np.linspace(lo,hi,9)):
    R=r+off+u(-.0013,.0013)-.001*(k in (0,8))
    profile=[(r-.032,f1),(R-.006,f1),(R,f1+.006+u(-.002,.004)),(R,f2-u(.003,.01)),(R-.006,f2),(r-.032,f2)]
    rows.append([vv(q+rad*unit(t),zz)for rad,zz in profile])
   m.beam(rows,gran)
  z=end;i+=1
 rads[key(p)]=r
def plate(m,outline):
 q=[V(p)for p in outline];center=sum(q,V((0,0)))/len(q)
 def clip(poly):
  for i,a in enumerate(q):
   n=perp((a-q[i-1]).normalized())
   if n.dot(center-a)<0:n=-n
   pts=[]
   for j,v in enumerate(poly):
    prev=poly[j-1]
    c1,c2=prev.dot(n)-a.dot(n)-.004,v.dot(n)-a.dot(n)-.004
    if c1*c2<0:pts.append(prev.lerp(v,c1/(c1-c2)))
    if c2>=0:pts.append(v)
   poly=pts
  return poly
 m.slab(q,-.271,-.009,joint)
 y=min(p.y for p in q)
 while y<max(p.y for p in q):
  h=u(.371,.711);z=y+h
  x=min(p.x for p in q)
  while x<max(p.x for p in q):
   t=x+u(.372,.915)
   p=clip([V(s)for s in [(x+.005,y+.006),(x+.011,z-.009),(t-.006,z-.005),(t-.008,y+.007)]])
   if len(p)>2:
    ct=sum(p,V((0,0)))/len(p);top=u(-.002,.003)
    m.beam([[vv(a,-.026)for a in p],[vv(a,top-.006)for a in p],[vv(a.lerp(ct,u(.005,.026)),top+u(-.002,.002))for a in p]],floor)
   x=t
  y=z
def carreaux(m,center):
 # Tapis carré de terre cuite et décor incrusté.
 ox,oy=center;l=.219
 m.box(ox-.667,ox+.667,oy-.667,oy+.667,-.011,.005,joint)
 for a in range(6):
  for b1 in range(6):
   x,y=ox+(a-2.5)*l,oy+(b1-2.5)*l;p=V((x,y))
   t=u(.008,.010)
   m.box(x-.107,x+.107,y-.107,y+.107,-.03,t,clay)
   for k in range(32):
    row=[p+w*unit(tau*(k+i)/32)for i,w in ((0,.092),(1,.092),(1,.079),(0,.079))]
    m.slab(row,t-.001,t+.0004,tile)
   for i in range(4):
    v=unit(i*pi/2)
    m.slab([p+v*t0+perp(v)*t1 for t0,t1 in ((.004,0),(.043,-.016),(.061,-.009),(.065,0),(.059,.011),(.046,.017))],t-.001,t+.0004,tile)
    m.slab([p+v*t0+perp(v)*t1 for t0,t1 in ((.097,.097),(.048,.097),(.081,.081),(.097,.048))],t-.002,t+.0004,tile)
def chapelle(m,v,i):
 poly=BAYS[i]
 if len(poly)==4:
  v.bay(poly)
 else:
  end1,end2=poly[1],poly[-2]
  v.bay([poly[0],end1,end2,poly[-1]])
  v.bay(poly[1:-1])
 for j in range(len(poly)-1):
  if (i,j)in [(1,2),(2,0),(8,2),(9,0)]:continue
  p1,p2=poly[j:j+2]
  w=Wall(m,p1,p2)
  # Les chapelles mitoyennes partagent l'épaisseur des piédroits.
  if i==1 and j==1:
   w.wall(6.335,[(1.75,1.68,-.08,2.17,.743)],dep=.397)
  elif (i,j)in ((4,3),(5,3),(6,2),(7,2),(3,1)):
   f=(w.L/2,min(.954,w.L-.326),.624,3.008,.28)
   w.wall(6.34,[f],dep=.428)
   w.glass(*f,.42,472 if i in [4,5,6]else 268)
   w.box(w.L/2-.512,w.L/2+.512,-.113,.431,.535,.636,pale)
  else:w.wall(6.33,dep=.204)

def rose(m):
 p=V((5.50,-2.634));d=.136
 def tilept(x,y):return p+V((x,y))*d
 m.box(p.x-.694,p.x+.694,p.y-.694,p.y+.694,-.018,.006,joint)
 for x in range(10):
  for y in range(10):
   a=tilept(x-4.5,y-4.5);w=.066
   m.box(a.x-w,a.x+w,a.y-w,a.y+w,-.017,.009,clay)
   if (p-a).length<.348:continue
   for j in [0,1,2,3]:
    q=unit(j*pi/2)+V((0,0))
    m.slab([a+q*(t*d)+perp(q)*(v*d)for t,v in [(.011,.001),(.226,-.095),(.401,.002),(.213,.095)]],.0089,.00935,tile)
 for r in [.303,.236,.06]:
  for i in range(48):
   m.slab([p+unit(tau*(i+j)/48)*(r-k)for j,k in [(0,0),(1,0),(1,.007),(0,.007)]],.00896,.00938,tile)
 for k in range(12):
  a=k*pi/6;v=unit(a);w=perp(v)
  pts=[p+v*x+w*y for x,y in [(.087,0),(.158,-.024),(.181,-.018),(.216,0),(.181,.018),(.158,.024)]]
  m.slab(pts,.00896,.009385,tile)
  for sign in [-1,1]:
   m.slab([p+v*x+sign*w*y for x,y in [(.253,.001),(.286,.024),(.291,.048),(.274,.059),(.267,.038)]],.009,.00938,tile)


def crypte():
 place("La forêt de pierre • crypte des Gros Piliers",c,AC)
 m=Batch()
 plate(m,list(U[1:-1]))
 for i in range(1,10):plate(m,BAYS[i])
 carreaux(m,(10.71,0))
 rose(m)
 m.finish('Du déambulatoire aux chapelles • dalle et terre rouge',foot=True)
 m=Batch()
 Va=(3.75,0);Vb=(7.25,0);Vc=(8.672,0)
 for p in P[1:-1]:pillar(m,p,.775)
 for p in (Vb,Vc):pillar(m,p,.461)
 for p in U[1:-1]:pillar(m,p,.468)
 m.finish("Dix piles, deux colonnes et supports des chapelles",smooth=True)
 m=Batch()
 Wall(m,U[-2],U[1]).wall(6.38)
 v=Vault(3.416,6.154,False)
 v.bay([Va,P[1],P[2],Vb],True)
 v.bay([Vb,P[9],P[10],Va])
 # Partie centrale en éventail autour des deux colonnes plus étroites.
 for poly in [[Vb,P[2],Vc],[Vc,P[9],Vb]]:
  v.bay(poly)
 for i in range(2,9):v.bay([Vc,P[i],P[i+1]])
 for i in range(1,10):
  v.bay([P[i],U[i],U[i+1],P[i+1]])
  chapelle(m,v,i)
 m.finish("Mur occidental, déambulatoire et chapelles")
 v.finish("Bas-chœur")
 m=Batch()
 for x,y,z,power in [(11.17,.04,5.668,235),(5.54,-2.22,5.89,26),(6.18,7.18,5.852,26),(7.0,-11.27,5.644,42),(9,-1.94,5.644,24),(19.93,-.21,5.83,25),(5.59,10.76,5.85,23)]:
  lampe(m,(x,y,z),power)
 for x,y in [(5.85,-12.863),(8.317,-12.863)]:bench(m,x,y)
 m.finish("Éclairage et bancs du bas-chœur",smooth=True)
 ar("Réverbération • chapelles",(16.54,3.824,3.89),(-1,-.15,-.45),1.544,145,(.38,.758,1))
 ar("Réverbération • voûte nord",(6.16,2.73,1.13),(-.25,-.02,1),1.49,38,(1,.721,.462))
 ar("Retour sur la pierre", (14.53,-3.29,3.84),(-.57,-.89,-.63),2.317,97,(.53,.707,1))
 cam("Les Gros Piliers",(7.38,-3.46,1.363),(14.145,2.309,2.74),19,.026)
 cam("Le tapis de terre cuite",(11.74,2.63,1.428),(8.86,-4.52,1.348),16.3,.002)
 cam("Clair de l'oculus",(6.346,3.912,1.32),(5.6,2.519,6.146),21)
 cam("Le déambulatoire",(5.82,7.94,1.498),(11.03,6.856,2.387),20.5,.052)

def miniature():
 # Statue vue en 2023, son enfant, le manteau, le globe et le dais à lancettes.
 m=Batch();p=V((8.83,11.59))
 m.lathe(p,[(.523,.001),(.523,.092),(.445,.172),(.436,.211),(.318,.217),(.318,.836),(.448,.849),(.496,.883),(.516,.943),(.506,.966)],pale,8,pi/8)
 for i in range(8):
  a=p+unit(i*pi/4+pi/8)*.413
  t=p+unit((i+1)*pi/4+pi/8)*.413
  m.lathe(a,[(.053,.214),(.045,.237),(.031,.239),(.031,.617),(.046,.668),(.047,.698)],gran,24)
  f=Wall(m,a,t)
  arch=[(x+.5*f.L,z+.683)for x,z in gothic(f.L-.03,.145)]
  f.pr([*arch,(f.L-.015,.881),(.015,.881)],-.010,.116,gran)
  m.wire([f.at(x,-.019,z)for x,z in arch],.018,pale)
 m.lathe(p,[(.329,.959),(.334,1.016),(.326,1.048)],gold,8,pi/8)
 m.lathe(p,[(.299*cos(t),1.042+.305*sin(t))for t in np.linspace(0,1.561,19)],blue,64)
 def star(x,v,w,l,ma):
  path=[]
  for j,a in enumerate(angles(16)):
   f=.26 if j%2 else 1 if j%4==0 else .688
   path.append(x+l*f*(cos(a)*v+sin(a)*w))
  m.beam([path,[q-w.cross(v)*.002 for q in path]],ma)
 for j in range(3):
  t=.392*j+.15
  for a in angles(13,j*pi/13):
   U=vv(unit(a),0);e=cos(t)*U+sin(t)*Z
   tangent=vv(unit(a+pi/2),0)
   star(vv(p,1.042)+.303*e,tangent,e.cross(tangent),.034,gold)
 root=vv(p,1.244)
 def drape(x,scale,mat):
  def point(f,a):
   r=.303-.154*f+.021*cos(a*7)*(1-f)+.006*sin(a*21+f*.715)
   return x+V((r*cos(a),r*.761*sin(a),1.119*f+.026*sin(5*a+.396)*(1-f)))*scale
  rows=[[point(f,a)for a in angles(120)]for f in np.linspace(0,1,22)]
  rows+=[[x+V((.065*cos(a),.058*sin(a),1.20))*scale for a in angles(120)]]
  m.beam(rows,mat)
  for f in (.011,.051):
   m.wire([point(f,a)for a in np.linspace(0,tau,121)],.0049*scale,gold)
  for i in range(7):
   if scale<.9:break
   f=.102+i*.127
   for a in angles(12,pi/12*(i%2)):
    tang=(point(f,a+.015)-point(f,a-.015)).normalized()
    star(point(f,a)+.005*vv(unit(a),0),tang,Z,.026,blue)
 def head(o,S,infant):
  def loc(t):return o+V(t)*S
  def oval(t,size,ma=dark):m.ball(loc(t),[S*a for a in size],ma)
  oval((0,0,-.108),(.041,.044,.09))
  oval((0,0,0),(.073,.072,.099))
  oval((0,-.033,-.026),(.060,.048,.065))
  oval((-.005,-.078,-.014),(.013,.014,.027))
  oval((0,-.074,-.042),(.018,.006,.0039))
  for sign in [-1,1]:
   oval((.025*sign,-.074,.002),(.014,.004,.004))
   if not infant:
    for k in range(3):
     pts=[(.010,-.015,.092),(.058,.009,.068),(.071,.004,.038)]
     pts +=[(.071+j*.004+.006*sin(j),.021+.011*cos(j)+.003*j,-j*.016+.024) for j in range(19)]
     m.wire([loc((sign*x,y+.016*k,z))for x,y,z in pts],.011*S,dark,12)
  m.lathe(o.xy,[(r*S,o.z+z*S)for r,z in [(.069,.054),(.072,.059),(.071,.065),(.069,.075),(.070,.082)]],gold,32)
  if infant:
   for a in angles(8):
    m.ball(o+S*vv(.068*unit(a),.082),(.009,.007,.012),gold,12)
 drape(root,1,gold)
 head(root+V((-.014,-.038,1.281)),1.18,False)
 child=root+V((-.145,-.118,.79))
 drape(child,.277,gold)
 head(child+V((0,-.01,.373)),.65,True)
 def arms(o,points,rad=.043):
  ps=[o+V(q)for q in points]
  m.wire(ps,rad,gold,16)
  a=ps[-1]+V((0,-rad*.6,.014))
  m.ball(a,(rad*.61,rad*.926,rad*.533),dark)
  for j in range(4):
   m.ball(a+V(((j-1.5)*.212*rad,-rad*.825,0)),(.123*rad,rad*.40,.21*rad),dark,10,6)
 arms(root,[(.095,0,1.105),(.157,0,1.041),(.168,-.049,.962),(.15,-.19,.985)])
 arms(root,[(-.095,0,1.113),(-.157,-.089,.961),(-.229,-.121,.834)])
 arms(child,[(.021,0,.306),(.054,-.008,.27),(.056,-.05,.274)],.025)
 arms(child,[(-.025,0,.299),(-.06,-.017,.274),(-.068,-.059,.314)],.021)
 m.ball(child+V((.054,-.068,.312)),(.029,.029,.029),blue)
 ar('Reflet sur l’or',(8.08,10.08,3.21),(1,1.52,-.941),.741,32,(1,.837,.61))
 m.finish('Statue votive • interprétation de la Vierge à l’Enfant',smooth=True)
 cam("Le globe étoilé",(8.767,8.905,1.467),(8.804,11.52,1.789),29,.015)


def save():
 b.context.view_layer.update()
 for i,a in enumerate(cams,1):s.timeline_markers.new(a.name,frame=i).camera=a
 s.camera=cams[4];s.frame_set(5);s.frame_end=len(cams)
 s.render.engine="CYCLES";s.cycles.samples=128;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.012
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.render.resolution_x=3840;s.render.resolution_y=2560;s.view_settings.exposure=.22
 s.world.color=(.083,.104,.141)
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.clip_start=.03;sp.clip_end=700
   sp.region_3d.view_perspective="CAMERA";sp.shading.color_type='MATERIAL'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(WD/'Profondeurs.blend'),compress=True)
if __name__=='__main__':
 salle()
 descente()
 crypte()
 miniature()
 save()
