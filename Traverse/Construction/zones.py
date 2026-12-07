import numpy as np
from collections import Counter
import sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
import reseau as net
from espace import *
import lueurs
def zones():
 b=net.b
 j,i=np.where(b.tiles>0)
 ps=[]
 for x,y,t in zip(i,j,b.tiles[j,i]):
  a=b.blocks[t];i,k,l=np.where(a>0)
  h=(a[i,k,l]&65535)*.001
  u=b.x0+b.pas*(x*b.N+l)
  v=b.y0+b.pas*(y*b.N+k)
  good=((u<43.86)|(u>52.26)|(v<17.36)|(v>21.36))
  near=np.nonzero(~good)[0]
  for a1 in near:good[a1]=b.sol(u[a1],v[a1],h[a1])is not None
  ps.append(np.column_stack([u[good],v[good],h[good]]))
 yield 'Village',np.vstack(ps)
 q=net.q
 k,j,i=np.where(q.heights<32767)
 yield 'Fondations', np.array(q.h(q.x0+i*q.d,q.y0+j*q.d,.001*q.heights[k,j,i])).T
 for name,a,x0,y0,step in [('Terrasse',net.a,-72,-13.2,.08),('Abbatiale',net.grille.z,net.grille.left,net.grille.bottom,net.grille.pitch)]:
  j,i=np.where(a<32767)
  x,y=x0+i*step,y0+j*step;z=a[j,i]*.001
  ok=~(((abs(x-N)<1.8)&(y>8.7)&(y<21.15))|((abs(x-S)<1.8)&(y<-8.0)&(y>-10.5))|((abs(y-W)<1.73)&(x>-37.38)&(x<-34.25)))
  yield name,np.array(nef(x[ok],y[ok],z[ok])).T
 ps=[]
 for x in np.arange(-13.,50,.09):
  for y in np.arange(-11.,11,.09):
   t=net.etage(x,y)
   if t:ps.append(abbaye(x,y,t[0]))
 yield 'Merveille',np.array(ps)
 ps=[]
 for j,(x0,x1,y0,y1)in enumerate([(-37.4,-34.16,W-1.85,W+1.85),(N-1.82,N+1.82,8.62,21.2),(S-1.82,S+1.82,-10.53,-7.94)]):
  for x in np.arange(x0,x1,.035):
   for y in np.arange(y0,y1,.035):
    X,Y,z=nef(x,y,nord(y) if j==1 else 0)
    t=net.sol(X,Y,z)
    if t:ps.append((X,Y,t[0]))
 yield "Seuils",np.array(ps)
 d=net.g
 ps=[]
 for a,b,h,H,n,name in d.PATCH:
  ax,ay,bx,by=map(np.array,(*a,*b))
  K=max(2,int(max(d.dist(ax,bx),d.dist(ay,by))/.082))
  L=max(2,int(max(d.dist(ax,ay),d.dist(bx,by))/.082))
  for j in np.linspace(.003,.997,K):
   for i in np.linspace(.018,.982,L):
    XY=(ax*(1-j)+bx*j)*(1-i)+(ay*(1-j)+by*j)*i
    x,y,z=d.world(XY,h+(H-h)*j)
    t=d.sol(x,y,z)
    if t:ps.append((x,y,t[0]))
 yield "Montée",np.array(ps)
def etendre(P,labels):
 arrays=[P]
 for name,a in zones():
  arrays.append(a);labels.extend([name]*len(a))
  print(name,len(a),flush=True)
 return np.vstack(arrays)
