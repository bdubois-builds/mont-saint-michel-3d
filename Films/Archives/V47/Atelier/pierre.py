"""Construction métrique en repères tangents. Les vifs sont biseautés dans la géométrie."""
from maille import *
from math import sin,cos,pi,hypot,atan2,sqrt,ceil
import numpy as np
from random import Random
from pathlib import Path
D=Path(__file__).resolve().parents[1]
COL='V47 • Terrasses des logis et versant du Poulain'
R=Random(4709);alea=R.uniform;un=R.choice
TAILLE="Châtelet  •  Assises et encorbellement"
ECHELLE[TAILLE]=.541
TERRE='V46 • Humus';GRAVE='V46 • Grave ocre et sable'
FEUILLES=['V46 • Feuillage '+str(j) for j in range(8)]
SCHISTES=['V46 • Schiste '+str(j)for j in range(6)]
PIERRES=[TAILLE,M_TAILLE,TAILLE,'V46 • Granit de la margelle']
class Repere:
 def __init__(self,A,B):
    self.a,self.b=A
    x=B[0]-A[0];y=B[1]-A[1];self.L=hypot(x,y)
    self.c=x/self.L;self.s=y/self.L
 def __call__(self,u,d,z):
    return self.a+u*self.c+d*self.s,self.b+u*self.s-d*self.c,z
 def uv(self,x,y):
    return (x-self.a)*self.c+(y-self.b)*self.s,(x-self.a)*self.s-(y-self.b)*self.c
 def volume(self,m,P,lo,hi,mat):
    def coin(l,u,d):return self(u,d,l(u,d)if callable(l)else l)
    m.prisme([coin(lo,u,d)for u,d in P],[coin(hi,u,d)for u,d in P],mat)
 def bloc(self,m,a,b,c,d,lo,hi,mat=M_MOELLON):
    self.volume(m,[(a,c),(b,c),(b,d),(a,d)],lo,hi,mat)
 def dalle(self,m,a,b,c,d,lo,hi,mat=TAILLE,k=.012):
    def tour(l,t):
        return [self(x,y,(l(x,y)if callable(l)else l)+h)for x,y,h in [(a+t,c+t,0),(b-t,c+t,0),(b-t,d-t,0),(a+t,d-t,0)]]
    P=tour(lo,0);S=tour(hi,0);Q=[(x,y,h-k)for x,y,h in S];T=tour(hi,k)
    m.prisme(P,Q,mat,False);m.prisme(Q,T,mat,False)
    m.face(P,mat,vers=(0,0,-1));m.face(T,mat,vers=(0,0,1))
 def chaperon(self,m,a,b,c,d,h,largeur=.71,ep=.14):
    n=max(1,round((b-a)/largeur));arr=np.linspace(a,b,n+1)
    for i in range(1,n):arr[i]+=alea(-.085,.085)
    for x,y in zip(arr,arr[1:]):
        self.dalle(m,x+.002,y-.002,c,d,(lambda u,v:h(u,v)-ep)if callable(h)else h-ep,h,un(PIERRES),.013)
 def parement(self,m,a,b,y,lo,hi,module=.225,largeur=.47):
    # Parement à lits irréguliers, sans superposition de deux voiles.
    h=lo
    while h<hi-.012:
        H=min(h+module*alea(.76,1.26),hi)
        if H>hi-.105:H=hi
        x=a
        while x<b-.017:
            X=min(x+largeur*alea(.54,1.56),b)
            if b-X<.17:X=b
            t=alea(.014,.051);k=alea(.008,.026)
            M=un(PIERRES)
            def ring(d,r):
                return [self(u,d,z)for u,z in [(x+r,h+r),(X-r,h+r),(X-r,H-r),(x+r,H-r)]]
            P=ring(y-.022,.005);Q=ring(y+t-.014,.006);T=ring(y+t,k)
            m.prisme(P,Q,M,False);m.prisme(Q,T,M,False)
            m.face(T,M,vers=(self.s,-self.c,0))
            x=X
        h=H
 def baguette(self,m,A,B,r,R,mat=M_FER,n=6):
    tige(m,self(*A),self(*B),r,R,mat,n)
O=Repere((-58.36,-31.88),(-36.74,-37.01))
E=Repere((37.,-22.),(47.85,-6.5))
MONDE=Repere((0,0),(1,0))
def tige(o,P,Q,r,R,m=M_BOIS,n=6):
    a,b=Vector(P),Vector(Q);axe=(b-a).normalized()
    i=axe.orthogonal().normalized();j=axe.cross(i)
    def ring(c,k):return [c+k*(i*cos(t*2*pi/n)+j*sin(t*2*pi/n))for t in range(n)]
    o.prisme(ring(a,r),ring(b,R),m,n!=3)
def terminer(col,mailles):
 # Éliminer les faces internes exactement communes entre mailles jointives.
 pris={};ret=[set()for o in mailles]
 for j,o in enumerate(mailles):
    assert len(o.f),o.nom
    for i,t in enumerate(o.f):
        cle=tuple(sorted(tuple(round(r*10000)for r in o.v[l])for l in t))
        if cle in pris:
            k,l=pris.pop(cle);ret[j].add(i);ret[k].add(l)
        else:pris[cle]=j,i
 resultat=[]
 for o,r in zip(mailles,ret):
    if r:
        v=Maille(o.nom)
        for i,t in enumerate(o.f):
            if i not in r:v.face([o.v[j] for j in t],o.mats[o.m[i]],[o.uv[j]for j in t])
        o=v
    b=o.objet(col);b['source']='IGN LiDAR HD 0367-6847 • bandes 21 et 22. Cotes locales et photos dans le carnet V47.'
    b['etude']='Escaliers, appareillage et végétation interprétés à partir du relief et des vues extérieures.'
    if TAILLE in o.mats:
        at=b.data.attributes.new('MSM • assise','FLOAT','FACE')
        at.data.foreach_set('value',np.array([.991+.081*sin(43.4*f.center.z+3.32*f.center.x+f.center.y*2.46)for f in b.data.polygons],'f'))
    resultat.append([b.name,len(b.data.vertices),len(b.data.polygons)])
 return resultat
