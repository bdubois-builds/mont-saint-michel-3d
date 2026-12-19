"""Ajustements robustes préparatoires au dessin des sections."""
import numpy as np
from repere import D,local
g=np.load(D/'ign.npz')
ng=g['feat']
points=local(g['xyz'][ng[:,1]==1]*.01)
from scipy.optimize import least_squares
def fit(S,k,val,ang=22.5):
 pts=points[S,:2];z=points[S,2]
 def fun(q):
  a=np.arange(k)*np.pi*2/k+np.deg2rad(q[2]+ang)
  uv=np.c_[np.cos(a),np.sin(a)]
  return ((pts-q[:2])@uv.T).max(1)-q[3]-q[4]*(z-z.mean())
 f=least_squares(fun,[.15,-.07,1,val,-.06],loss='cauchy',f_scale=.04)
 print(len(z),round(z.mean(),3),f.x.round(4),'med',round(np.median(abs(f.fun)),3))
y=points[:,2];r=np.linalg.norm(points[:,:2]-[.16,-.10],axis=1)
for a,b,rad in [(136,151,.5),(140,150,.6),(139.9,146,.8),(145,151,.6),(130.7,133,1.6),(129,129.25,2.4)]:
 s=(y>a)&(y<b)
 if a<=136 and b>144:s&=(r<1.45-.055*(y-136))
 if a==129:s&=(r<2.8)&(r>2.3)
 fit(s,8,rad)
for a,b in [(115.07,115.4),(115.4,116.0),(116.,116.68),(116.60,125.48),(117,121),(121.,125.5)]:
 A=points[(y>=a)&(y<b)]
 def fun(q):
  da,db,ang,r1,r2,s=q;rot=ang*np.pi/180
  x,y=(A[:,:2]-[da,db]).T
  return np.maximum(abs(x*np.cos(rot)+y*np.sin(rot))-r1,abs(y*np.cos(rot)-x*np.sin(rot))-r2)+s*(A[:,2]-a)
 f=least_squares(fun,[.10,-.065,.3,6.4-.38*(a-115),5.5-.38*(a-115),.38],loss='cauchy',f_scale=.044)
 print(a,len(A),f.x.round(4),'med',round(np.median(abs(f.fun)),3))
for a,b in [(128.35,129.38),(133.17,134.4),(137.6,140),(154.,155.15)]:
 A=points[(y>=a)&(y<b)]
 x,h=(A[:,:2]-[.156,-.10]).T
 k=(x+1j*h);u=abs(k);ang=np.rad2deg(np.angle(k))
 print('angles',a,np.round(np.c_[np.round(u,2),ang,A[:,2]][np.argsort(-u)[:12]],2).T)
print('bands')
for j in sorted(set(ng[.01*g['xyz'][:,2]>115,2])):
 q=local(.01*g['xyz'][(ng[:,0]==6)&(ng[:,1]==1)&(ng[:,2]==j)])
 for a,b in [(115,120),(136.,149),(154.,155.05),(157,162)]:
    A=q[(q[:,2]>a)&(q[:,2]<b)]
    if len(A): print(int(j),a,len(A),A.mean(0).round(3),A.max(0).round(3))
