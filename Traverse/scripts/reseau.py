"""Un seul repère, y compris dans les salles superposées."""
from pathlib import Path
from types import SimpleNamespace
from math import hypot,atan2,ceil
import numpy as np
from espace import *
from etage import etage
import grille,bourg_nav as b,degre_nav as g,crypte_nav as q
D=Path(__file__).resolve().parent
a=np.load(D/'parvis.npz')['a']
def terrasse(x,y):
 i=round((x+72)/.08);j=round((y+13.2)/.08)
 if i<0 or j<0 or j>=426 or i>=466:return
 t=int(a[j,i])
 if t!=32767:return BASE+.001*t,'Parvis de l’Ouest'
def haut(x,y,z):
 u,v=eglise(x,y)
 if -37.18<u< -34.30 and abs(v-W)<.59:
  h= .054 if -36.385<u< -35.627 else -.026 if u<=-36.385 else 0.
  return BASE+h,'Portail occidental'
 if -35.93<u<-34.355 and .57<abs(v-W)<1.385:return
 if -10.28<v< -8.18 and abs(u-S)<1.57:
  if (abs(u-S)<.325 and v<-8.975) or abs(u-S)>.725:return
  return BASE,'Portail du Saut-Gaultier'
 if abs(u-N) < (.675 if 10.48<=v<=17.94 else .441) and 8.84<v<20.95:
  return BASE+nord(v),'Passage du cloître'
 if u< -35.66:return terrasse(u,v)
 h=grille.hauteur(u,v)
 if h is not None:
  return BASE+h,grille.nom(SimpleNamespace(x=x,y=y))
 uv=local(x,y)
 t=etage(*uv)
 if t is not None:return t[0]+78.36,t[1]
def sol(x,y,z):
 if z<65.55:
  t=b.sol(x,y,z)
  if t:return t
 if 77.93<z<83:
  t=haut(x,y,z)
  if t and abs(t[0]-z)<=.245:return t
 if 69.<z<78.60:
  t=q.sol(x,y,z)
  if t:return t
 if z>53.35:
  t=g.sol(x,y,z)
  if t and abs(t[0]-z)<=.245:return t
def lieux():
 import json
 depart=json.loads((D/'parcours.json').read_text())['depart']
 for j,r in b.POINTS.items():depart[j]['xyz']=r
 for n,(x,y,az,el,name) in grille.POINTS.items():
  a=math.radians(az)+ANG
  depart.append(dict(xyz=nef(x,y,grille.hauteur(x,y)),name=name,direction=(math.cos(a),math.sin(a),math.tan(math.radians(el)))))
 extra=[(nef(-39.58,W,-.04),'Portail occidental',0,3),
        (nef(N,11.64),'Passage du cloître',90,-8),
        (q.h(22.348,1.527),'Salle des Hôtes',-2.74,12),
        (q.c(7.38,-3.46),'Crypte des Gros Piliers',40.46,9.8),
        (g.CHEMIN[1],'Châtelet',-99,16)]
 for p,name,az,el in extra:
  theta=math.radians(az)+ANG
  depart.append(dict(xyz=p,name=name,direction=(math.cos(theta),math.sin(theta),math.tan(math.radians(el)))))
 return depart
def trajets():
 # Nœuds d’un chemin piéton. L’altitude réelle est lue à chaque pas.
 t=b.CHEMIN+g.CHEMIN[:-1]+g.PARVIS[1:]+[nef(-50.12,W,-.09),nef(-61.64,W,-.96)]
 n=[nef(-35.13,W),nef(-30.42,0),nef(-1.65,0,.53),nef(-9.91,0,.53),nef(-9.91,6.93,.53),nef(N,6.93),nef(N,20.95,-DZ)]
 c=[abbaye(12.58,-7.265),abbaye(12.58,3.49),abbaye(19.11,3.49)]
 sud=[g.CHEMIN[-2],g.CHEMIN[-1],nef(S+.63,-7.20),nef(S+.63,0)]
 return t+n+c+q.CHEMIN,sud
def route(pts,step=.026,tolerer=False):
 z=pts[0][2]
 last=sol(*pts[0]);n=0
 for p,q in zip(pts,pts[1:]):
  dist=hypot(p[0]-q[0],p[1]-q[1]);count=ceil(dist/step)
  for i in range(1,count+1):
   t=i/count
   x=p[0]*(1-t)+q[0]*t;y=p[1]*(1-t)+q[1]*t
   sol1=sol(x,y,z)
   if not sol1:
    msg=(p,q,(x,y,z),eglise(x,y),local(x,y),last)
    if not tolerer:raise ValueError(msg)
    if n==0:print('IMPASSE',tuple(round(a,3)for a in (*eglise(x,y),*local(x,y),z)),last,flush=True)
    n+=1;z=p[2]*(1-t)+q[2]*t
    continue
   n=0;last=sol1
   z=sol1[0]
   yield(x,y,z,sol1[1])
if __name__=='__main__':
 import sys
 lines=[]
 for i,t in enumerate(trajets()):
  print('Trajet',i,sum(hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(t,t[1:])),flush=True)
  for test in (t,t[::-1]):
   r=list(route(test,tolerer='verifier' not in sys.argv))
   print("mesures",len(r),"ressaut max",max(abs(p[2]-q[2])for p,q in zip(r,r[1:])))
   lines.extend(r)
 for i,r in enumerate(lieux()):
  if sol(*r['xyz'])is None:raise ValueError((i,r))
 print("départs",len(lieux()))
 np.savez_compressed('trajet.npz',xyz=np.array([q[:3]for q in lines]),nom=[q[3] for q in lines])
