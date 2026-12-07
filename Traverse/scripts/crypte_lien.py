"""Repères et raccord à la porte sud du réfectoire."""
from math import cos,sin,atan2
import numpy as np
AH=atan2(.102,.994)
AC=AH+.162
ZH=69.36
ZC=71.80
CH,SH=cos(AH),sin(AH)
CC,SC=cos(AC),sin(AC)
OX=-14+13.43*CC+29.4*SC
OY=26.96+13.43*SC-29.4*CC
def h(x,y,z=0):return -14+x*CH-y*SH,26.96+x*SH+y*CH,ZH+z
def c(x,y,z=0):return OX+x*CC-y*SC,OY+x*SC+y*CC,ZC+z
def ih(x,y,z):return (x+14)*CH+(y-26.96)*SH,(y-26.96)*CH-(x+14)*SH,z-ZH
def ic(x,y,z):return (x-OX)*CC+(y-OY)*SC,(y-OY)*CC-(x-OX)*SC,z-ZC
def interieur(P):
 """Volumes à réserver dans le maillage du village, hors murs extérieurs."""
 from chapelles import BAYS,U
 out=np.zeros(len(P),dtype=bool)
 idx=np.flatnonzero((P[:,0]>-1.8)&(P[:,0]<41)&(P[:,1]>-14.5)&(P[:,1]<44)&(P[:,2]>69.14)&(P[:,2]<82.66))
 if not len(idx):return out
 x,y,z=ih(*P[idx].T)
 H=(x>16.74)&(x<50.84)&(y>-1.69)&(y<8.64)&(z<8.44)
 H|=(x>17.71)&(x<31.97)&(y>-8.63)&(y<-1.22)&((x<27.0)|(y<-3.2))
 H|=(x>18.49)&(x<23.0)&(y>-14.3)&(y<-8.4)&(z>2.19)&(z<6.02)
 x,y,z=ic(*P[idx].T)
 def poly(v):
  # intersections horizontales et petit tampon pour les faces latérales
  inside=np.zeros(len(x),dtype=bool)
  near=inside.copy()
  for (a,b),(u,w)in zip(v,v[1:]+v[:1]):
   dx,dy=u-a,w-b
   if abs(dy)>1.e-6:inside^=((b>y)!=(w>y))&(x<a+dx*(y-b)/dy)
   t=np.clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy+1.e-8),0,1)
   near|=((x-a-dx*t)**2+(y-b-dy*t)**2<.25**2)
  return inside|near
 C=poly(U[1:-1])
 for bay in BAYS[1:-1]:C|=poly(bay)
 out[idx]=H|(C&(z>-.22)&(z<6.57))
 return out
def ouvrir(scene):
 """Enlever le faux fond de la porte sud. L'escalier apporte le nouvel intrados et son parement."""
 import bmesh
 o=next(a for a in scene.objects if a.name.startswith('Mur sud et chaire'))
 if o.get("descente"):return
 if o.data.users>1:o.data=o.data.copy()
 bm=bmesh.new();bm.from_mesh(o.data)
 vu=set();suppr=set()
 for a in bm.verts:
  if a in vu or a.co.x>21.912 or a.co.z>6.55:continue
  block=[a];vu.add(a)
  for v in block:
   for e in v.link_edges:
    j=e.other_vert(v)
    if j not in vu:block.append(j);vu.add(j)
  pts=np.array([tuple(v.co)for v in block])
  xa,ya,za=pts.min(0);xb,yb,zb=pts.max(0)
  fond=xb<21.912 and yb<=-1.854 and zb<6.56
  vantail=xa>=18.209 and xb<=20.011 and ya< -1.705 and zb<3.16 and yb<=-1.718
  if fond or vantail:suppr.update(block)
 assert suppr
 bmesh.ops.delete(bm,geom=list(suppr),context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
 o['descente']=True
 print('Ouverture de la porte du réfectoire',len(suppr),'sommets retirés')
