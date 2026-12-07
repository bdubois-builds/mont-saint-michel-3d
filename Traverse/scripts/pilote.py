"""Déplacement à hauteur de visiteur. La même fonction de collision s'applique en mode libre et guidé."""
from math import hypot,atan2,ceil,pi,sin,cos,exp
from time import monotonic
import numpy as np
import reseau
from espace import eglise
class Moteur:
 def debut(self,n=22):
  self.lieux=reseau.lieux()
  self.message='';self.fin=0
  self.cache={}
  self.chemin=np.load(reseau.D/'guide.npz')['chemin']
  self.zone_ids=list(range(len(self.lieux)))
  self.guide=0;self.sens=1;self.suivant=0;self.prior=None
  self.pressed=set()
  self.yeux=1.63
  self.vitesse=False
  self.jump(n)
 def note(self,txt):
  self.message=txt;self.fin=monotonic()+4.7
 def jump(self,n):
  self.pressed.clear()
  self.guide=0;self.prior=None;self.selection=n
  pos=self.lieux[n]
  self.x,self.y,self.z=pos['xyz']
  self.z,self.nom=reseau.sol(self.x,self.y,self.z)
  self.alt=self.z
  a,b,c=pos['direction']
  self.yaw=atan2(a,b);self.pitch=atan2(c,hypot(a,b))
  self.message=''
 def essayer(self,x,y):
  data=reseau.sol(x,y,self.z)
  if not data or abs(data[0]-self.z)>.2451:return False
  self.x=x;self.y=y;self.z,self.nom=data
  return True
 def par(self,dx,dy,libre):
  n=max(1,ceil(hypot(dx,dy)/.02701));dx/=n;dy/=n
  for i in range(n):
   x,y=self.x,self.y
   if self.essayer(x+dx,y+dy):continue
   if not libre:return False
   opts=[(dx,0.),(0.,dy)]
   if abs(dy)>abs(dx):opts.reverse()
   if not any(self.essayer(x+a,y+b) for a,b in opts if abs(a)+abs(b)>.000001):return False
  return True
 def suivre(self,k):
  if self.guide==k:self.guide=0;return
  vec=self.chemin-[self.x,self.y,self.z]
  d=(vec*vec).sum(1)
  j=int(np.argmin(d))
  if self.prior is not None and d[self.prior]<.0045:j=self.prior
  if d[j]>2.25:
   self.note('Rejoignez le tracé doré  ·  %.1f m'%d[j]**.5);return
  self.guide=k;self.suivant=j;self.message=''
 def auto(self,pas,dt,look=True):
  k=self.guide
  if not k:return
  size=len(self.chemin)
  while pas>.00001:
   i=self.suivant
   if i<0 or i>=size:
    self.guide=0;self.note('Arrivée dans la crypte' if k>0 else 'Retour sur la baie');break
   x,y,z=self.chemin[i];dx=x-self.x;dy=y-self.y;l=hypot(dx,dy)
   if l>1.e-6:
    t=min(1.,pas/l)
    if not self.par(dx*t,dy*t,False):
     self.note('Passage fermé  ·  rejoignez le tracé doré')
     self.guide=0;return
    pas-=l
    if t<1:break
   self.prior=i;self.suivant=i+k
  if look:
   j=min(size-1,max(0,self.suivant+43*k))
   x,y,z=self.chemin[j]
   d=hypot(x-self.x,y-self.y)
   if d>.09:
    turn=(atan2(x-self.x,y-self.y)-self.yaw+pi)%(2*pi)-pi
    self.yaw+=min(1.76*dt,max(-1.76*dt,turn*(1-exp(-dt*5))))
    goal=atan2(z-self.z,d)*.77+.052
    self.pitch+=(goal-self.pitch)*(1-exp(-dt*3.66))
 def tick(self,dt,look=True):
  dt=min(dt,.14)
  pas=dt*(3.51 if self.vitesse else 1.42)
  if self.guide:self.auto(pas,dt,look)
  elif self.pressed:
   keys=self.pressed
   x=int(bool(keys&{'D','RIGHT_ARROW'}))-int(bool(keys&{'Q','A','LEFT_ARROW'}))
   y=int(bool(keys&{'Z','W','UP_ARROW'}))-int(bool(keys&{'S','DOWN_ARROW'}))
   if x or y:
    k=pas/hypot(x,y)
    self.par(k*(y*sin(self.yaw)+x*cos(self.yaw)),k*(y*cos(self.yaw)-x*sin(self.yaw)),True)
  self.alt+=(self.z-self.alt)*(1-exp(-(15 if self.vitesse else 11.2)*dt))
  if monotonic()>self.fin:self.message=''
if __name__=='__main__':
 m=Moteur();m.debut()
 for i in m.zone_ids:m.jump(i)
 m.jump(10)
 for k in (1,-1):
  m.suivre(k)
  m.vitesse=True
  for i in range(20000):
   m.tick([.073,.01667,.027][i%3])
   if not m.guide:break
  expected=m.chemin[-1 if k==1 else 0,:2]
  dist=hypot(m.x-expected[0],m.y-expected[1])
  print(i,m.x,m.y,m.z,m.nom,m.message,dist)
  assert dist<.001
 print('Visite guidée complète dans les deux sens')
