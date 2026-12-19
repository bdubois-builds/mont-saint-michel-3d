"""Plans métriques dans les axes des trois bâtiments. Toutes les hauteurs en NGF."""
import math
from itertools import combinations
def plan(a,x,y):
    return a[0]*x+a[1]*y+a[2]
def difference(a,b):
    return tuple(u-v for u,v in zip(a,b))
def clip(P,a,eps=1.e-8):
    # Demi-plan a.x <= 0. L'ordre des points est conservé.
    if not P:return []
    r=[];b=P[-1];d=plan(a,*b)
    for p in P:
        e=plan(a,*p)
        if (e>eps)!=(d>eps):
            t=d/(d-e)
            r.append((b[0]+t*(p[0]-b[0]),b[1]+t*(p[1]-b[1])))
        if e<=eps:r.append(p)
        b,d=p,e
    return [q for i,q in enumerate(r) if math.dist(q,r[i-1])>.00004]
class Profil:
    def __init__(self,o,u,v,plans,contour):
        d=math.hypot(u,v)
        self.o=o;self.c=u/d;self.s=v/d
        self.plans=plans;self.contour=contour
        self.pans=[];self.joints=[]
        for i,a in enumerate(plans):
            p=contour[:]
            for b in plans:
                if a!=b:p=clip(p,difference(a,b))
            self.pans.append(p)
            for j,b in enumerate(plans[:i]):
                q=[v for v in p if abs(plan(difference(a,b),*v))<1.e-6]
                if len(q)==2:self.joints.append((j,i,*q))
    def __call__(self,x,y,z):
        return self.o[0]+x*self.c-y*self.s,self.o[1]+x*self.s+y*self.c,z
    def local(self,x,y):
        x=x-self.o[0];y=y-self.o[1]
        return self.c*x+self.s*y,self.c*y-self.s*x
    def z(self,x,y):
        return min(plan(p,x,y)for p in self.plans)
def rect(l,r,b,t):return [(l,b),(r,b),(r,t),(l,t)]
# Les termes longitudinaux inférieurs au cm/m sont régularisés sur la Merveille.
C=Profil((-33.202,35.599),1,.102613,[(0,1.205,84.155),(0,-1.171,84.263)],rect(.155,4.774,-2.301,2.34))
R=Profil((.434,31.970),1,.102613,[(0,1.309,92.656),(0,-1.297,92.718)],rect(1.784,36.075,-5.845,5.944))
S=Profil((95.112,-4.635),.99371,-.112,[(.048,.824,16.411),(-.054,-.813,42.238),(-.915,-.080,31.138)],
    [(-6.195,13.075),(2.706,13.075),(2.706,19.630),(-6.195,19.819)])
SITES=[('Cloître',C),('Réfectoire',R),('Saint-Pierre',S)]
if __name__=='__main__':
    for n,f in SITES:
        print(n)
        for p in f.pans:print(' '.join('%.3f/%.3f (%.3f)'%(x,y,f.z(x,y))for x,y in p))

