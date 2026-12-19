"""Menuiserie, couvertines et appareils accessibles depuis les différents repères."""
from blocs import *
from repere import local,monde
def repere(a,b):
    # x suit la rive, z est vertical, d positif du côté du spectateur
    x,y=a;dx,dy=np.subtract(b,a);L=math.hypot(dx,dy);c=dx/L;s=dy/L
    def plan(q):
        u,z,d=q.T
        return np.c_[x+c*u+s*d,y+s*u-c*d,z]
    return plan,L
def direct(q):return q
class Equipement(dict):
    def ajouter(self,nom,lot,p=direct):
        if not lot.v:return
        cible=self.setdefault(nom,Lot('metre'))
        i=len(cible.v);cible.nb+=lot.nb
        cible.v.extend(p(np.asarray(lot.v)))
        cible.f.extend(tuple(j+i for j in f)for f in lot.f)
        cible.m.extend(lot.m)
    def rendre(self,col,mats):
        return [lot.shader(col,'V57 • '+n,mats)for n,lot in self.items()]
def hors(a,b,interdits):
    for u,v in sorted(interdits):
        if a>=b:break
        if u>a:yield a,min(u,b)
        a=max(v,a)
    if a<b:yield a,b
def parement(o,L,z,Z,baies=(),ep=.32,h=.221,pas=.432,mat=ton,nu=0.,fond='mortier',base=0.):
    # Les réservations traversent le parement, y compris le lit de pose.
    limites=[z,Z]+[i for a,b,c,d in baies for i in(c,d)if z<i<Z]
    niv=sorted(set(limites))
    for c,d in zip(niv,niv[1:]):
        trous=[(x,y)for x,y,r,t in baies if t>c+.0001 and r<d-.0001]
        for a,b in hors(base,L,trous):
            if b-a<.0001:continue
            o.bloc(a,b,c,d,nu-ep,nu-.023,fond)
            n=max(1,round((d-c)/h))
            niveaux=[c]+[c+(d-c)*(k+R.uniform(-.135,.135))/n for k in range(1,n)]+[d]
            for u,v in zip(niveaux,niveaux[1:]):
                o.rang(a,b,u,v,nu-.035,nu,pas,mat)
def bati(o,centre,z,w,h,barres=False,petits=True,n=4,peint='peinture',prof=0.):
    a=centre-w/2;b=a+w;Z=z+h
    # tableaux, appui saillant, linteau monolithe
    for x in (a-.12,b):
        for i in range(n):
            hh=h/n
            o.bloc(x,x+.12,z+i*hh+.004,z+(i+1)*hh-.004,-.32,.018,rive(),.006,.006)
    o.bloc(a-.152,b+.152,Z,Z+.146,-.32,.035,ton(),.006,.007)
    o.bloc(a-.158,b+.158,z-.125,z,-.32,.054,rive(),.011,.01)
    o.bloc(a,b,z,Z,-.295,-.252,'ombre')
    def lin(a,b,c,d,k=peint,r=.0):
        o.bloc(a,b,c,d,-.229,-.171+prof+r,k,.003)
    for u in (a,b-.049,centre-.026):lin(u,u+.049,z,Z)
    for t in (z,Z-.058):lin(a+.049,b-.049,t,t+.058)
    for u,v in [(a+.049,centre-.026),(centre+.023,b-.049)]:
        for i in range(n):
            c=z+.058+(h-.116)/n*i;d=z+.058+(h-.116)/n*(i+1)
            o.bloc(u,v,c,d,-.248,-.213,R.choice(['verre','verre','vitra1','vitra2']))
            if i and petits:lin(u,v,c-.01,c+.01,peint,-.013)
    if barres:
        for u in np.linspace(a+.058,b-.058,max(2,round(w/.125))):o.tube((u,z,-.075),(u,Z,-.075),.012,'fer')
        for t in (z+.19*h,z+.81*h):o.bloc(a,b,t-.014,t+.014,-.087,-.051,'fer',.003)
def vide(c,z,w,h):return (c-w/2-.12,c+w/2+.12,z-.125,z+h+.146)
def mur(o,a,b,z,Z,hol=(),**kwargs):
    p,L=repere(a,b);t=Lot();parement(t,L,z,Z,hol,**kwargs);return t,p

