"""Parements et embrasures. Le repère des murs place le fond en +Y."""
from taille import *
from math import sqrt,atan,atan2
from dataclasses import dataclass

@dataclass
class Baie:
    x:float
    r:float
    bas:float
    naissance:float
    fleche:float=0.
    genre:str='jour'
    brise:float=0.
    @property
    def pic(self):
        return self.naissance+self.fleche
    def demi(self,z):
        if z<=self.naissance:return self.r
        h=min(1,(z-self.naissance)/self.fleche)
        return self.r*max(.0001,sqrt(max(.0,(1+self.brise)**2-h*h*(1+2*self.brise)))-self.brise)
    def haut(self,u):
        a=min(1,abs(u)/self.r)
        return self.naissance+self.fleche*sqrt(max(0,(1-a)*(1+a+2*self.brise)/(1+2*self.brise)))

def parement(t,a,b,z0,z1,y,prof,baies=(),petit=True):
    # Appareil de maçonnerie hétérogène. Les pierres ont un contour
    # irrégulier, avec arêtes brisées et une légère variation de fruit.
    def bandes(z,act):
        return [a]+[k for w in sorted(act,key=lambda w:w.x) for k in (w.x-w.demi(z),w.x+w.demi(z))]+[b]
    zs=[z0]
    while zs[-1]<z1-.005:
        v=zs[-1]+alea.uniform(*((.156,.266) if petit else (.283,.391)))
        zs.append(v if v<z1-.136 else z1)
    # Les lits de mortier restent continus jusque dans les tableaux.
    for j,(z,h) in enumerate(zip(zs,zs[1:])):
        coup={z,h}
        for w in baies:
            for u in (w.bas,w.naissance,w.pic):
                if z+.00001<u<h-.00001:coup.add(u)
            for k in range(1,14):
                u=w.haut(k*w.r/14)
                if z<u<h:coup.add(u)
        for u,v in zip(sorted(coup),sorted(coup)[1:]):
            if v-u<.000005:continue
            act=[w for w in baies if w.bas<(u+v)/2<w.pic]
            l=bandes(u,act);r=bandes(v,act)
            for k in range(0,len(l),2):
                t.volume([[(d[k],y+.009,q),(d[k+1],y+.009,q),(d[k+1],y+prof,q),(d[k],y+prof,q)]
                         for d,q in [(l,u),(r,v)]],'joint')
        # Le parement s'arrête au droit des blocs du cintre.
        act=[w for w in baies if w.bas<h-.014 and w.pic>z+.014]
        p=bandes(max(z+.007,z0),act)
        for l,r in zip(p[::2],p[1::2]):
            g=l
            while r-g>.036:
                dim=alea.uniform(*((.219,.533) if petit else (.426,.767)))
                d=g+dim if r-g-dim>.14 else r
                hr=h-z
                joint=alea.uniform(.005,.011) if petit else .005
                m=alea.choice(['bloc1','bloc2','bloc3','bloc3','bloc4','bloc5','bloc0','bloc2','bloc4','bloc3']) if petit else bloc()
                u,v=g+joint,d-joint
                k=alea.uniform(.012,.041) if petit else .014
                k=min(k,(v-u)*.37,hr*.19)
                t0=z+joint;t1=h-joint
                edges=[(u+k,t0),(v-k,t0),(v,t0+k),(v,t1-k),(v-k,t1),(u+k,t1),(u,t1-k),(u,t0+k)]
                dep=y-alea.uniform(.001,.016)
                t.volume([[(x,y+.018,zz) for x,zz in edges],[(x+alea.uniform(-.006,.006),dep+.006,zz+alea.uniform(-.005,.005)) for x,zz in edges],
                          [(x+(.007 if x<(u+v)/2 else -.007),dep+alea.uniform(-.004,.003),zz+(.007 if zz<(t0+t1)/2 else -.007)) for x,zz in edges]],m)
                g=d

def couronne(t,w,depth,large=.17):
    # Décalage de l'intrados sur le nu de la maçonnerie pour lire les claveaux de profil.
    w=Baie(w.x,w.r-.032,w.bas,w.naissance,max(0,w.fleche-.032),w.genre,w.brise)
    a=w.x;r=w.r
    b=w.bas;h=w.naissance
    n=max(1,round((h-b)/.30))
    for s in (-1,1):
        for k in range(n):
            x0=a+s*r;x1=a+s*(r+large+alea.uniform(-.033,.009))
            t.pose(min(x0,x1),max(x0,x1),alea.uniform(-.044,-.032),depth,b+(h-b)*k/n+.004,b+(h-b)*(k+1)/n-.004,bloc())
    if w.fleche<.0001:
        t.pose(a-r-large,a+r+large,-.046,depth,h,h+.168,'bloc3');return
    n=2*int((r+w.fleche)*2.1)+3
    for i in range(n):
        lits=[]
        for j in range(6):
            f=(i+.012+.976*j/5)/n
            u=-cos(f*pi) if w.fleche>.45 else 2*f-1
            z=w.haut(u*r)
            theta=atan2(z-h,u*r)
            xo=a+u*r+large*cos(theta);zo=z+large*sin(theta)
            lits.append([(a+u*r,-.049,z),(a+u*r,depth,z),(xo,depth,zo),(xo,-.049,zo)])
        t.volume(lits,alea.choice(['bloc2','bloc3','bloc4','pierre','bloc5']))


def mur(c,m,nom,a,b,base,h,pos,rotation,ep,portes=(),double=False,petit=True):
    # Position et angle définissent la face intérieure locale. Les supports
    # isolés ont un deuxième parement tourné vers la galerie parallèle.
    t=Taille()
    parement(t,a,b,base,h,0,ep,portes,petit)
    for w in portes:couronne(t,w,ep-.103 if double else ep-.006,.219 if w.r>.94 else .164)
    if double:
        u=Taille()
        dos=[Baie(-w.x,w.r,w.bas,w.naissance,w.fleche) for w in portes]
        parement(u,-b,-a,base,h,0,.067,dos,petit)
        for w in dos:couronne(u,w,.097,.203)
        k=len(t.v)
        t.v.extend([(-x,ep-y,z) for x,y,z in u.v]);t.f.extend([tuple(b+k for b in a) for a in u.f])
        t.m+=u.m;t.l+=u.l
    if abs(rotation)==pi/2:t.v=[(-x,y,z) for x,y,z in t.v]
    o=t.fin(c,m,nom,.0021)
    o.rotation_euler.z=rotation;o.location=(*pos,0)
    return o

def voute(c,m,nom,a,b,y0,y1,base,haut,petit=False):
    t=Taille();x=(a+b)/2;r=(b-a)/2;h=haut-base
    # Intrados continu et deuxième peau d'assises à joints décalés.
    def pt(angle,y,k):
        return (x-(r+k)*cos(angle),y,base+(h+k)*sin(angle))
    def tuile(r0,r1,u,v,g,d,mat,nb):
        t.volume([[pt(q,g,r0),pt(q,d,r0),pt(q,d,r1),pt(q,g,r1)] for q in (u+(v-u)*j/nb for j in range(nb+1))],mat)
    tuile(.005,.213,-.017,pi+.017,y0,y1,'joint',84)
    n=round(pi*r/(.184 if petit else .22))
    for j in range(n):
        u=j*pi/n;v=u+pi/n
        y=y0
        while y<y1-.004:
            y2=y+alea.uniform(.212,.525)
            if y2>y1-.113:y2=y1
            u0=u+alea.uniform(.002,.006);v0=v-alea.uniform(.002,.006)
            tuile(alea.uniform(-.019,-.004),.036,u0,v0,y+.006,y2-.006,bloc(),3)
            y=y2
    t.fin(c,m,nom,.0036)

def construire(c,m):
    # Le plan C'' du Saut-Gaultier est simplifié en trois berceaux alignés
    # sur la voie du modèle extérieur. Le module s'arrête derrière la petite porte.
    mur(c,m,'Ouest • vers la chapelle',-12.716,-1.95,-.259,5.61,(-5.096,0),pi/2,.317)
    mur(c,m,'Est • mur du passage',1.95,12.716,-.259,5.63,(6.084,0),-pi/2,.412,petit=True)
    mur(c,m,'Revers du treuil • grande arcade du palier',2.,12.6,-1.607,5.61,(2.08,0),-pi/2,1.514,
        [Baie(3.648,1.182,-.128,2.174,1.062),Baie(7.95,1.493,-1.584,2.345,1.235),Baie(11.436,.782,-.14,2.142,.734)],True,False)
    mur(c,m,'Côté corde • arcade et débouché',-12.6,-2.,-1.605,5.63,(-1.16,0),pi/2,1.49,
        [Baie(-10.36,1.214,-.141,2.021,1.055),Baie(-4.417,1.623,-.119,2.086,1.123)],True,False)
    mur(c,m,'Pignon sud • ouverture du poulain',-6.444,5.406,-.312,5.694,(0,2.),pi, .968,
        [Baie(-4.891,.493,.738,2.193,.538),Baie(0,.827,-.34,2.664,.8),Baie(3.894,.488,.76,2.21,.484)])
    # Retours de baie construits autour du jour, avec appuis en pierre et seuil continu.
    mur(c,m,'Mur nord • porte basse et lunette',-5.315,6.498,-.29,5.698,(0,12.6),0,.861,
        [Baie(-3.848,.654,-.11,1.63,.66),Baie(.522,.657,3.383,3.849,.65),
         Baie(4.836,.739,-.11,1.426,.704),Baie(4.836,.756,3.118,3.458,.743)])
    t=Taille();t.pose(-5.415,6.41,13.44,15.35,4.605,4.876,'joint')
    for x in [-5.107,2.08,6.04]:t.pose(x,x+.296,13.452,15.42,-.241,4.661,'bloc1')
    t.pose(-5.413,6.442,13.46,15.39,2.654,2.806,'fond')
    t.pose(-5.413,6.442,13.46,15.39,-.25,0,'sol4')
    for x,z in [(.51,3.362),(4.83,3.102)]:
        t.pose(x-.84,x+.84,12.531,13.584,z-.121,z+.02,'bloc3')
    for x,z in [(-3.89,.747),(4.89,.725)]:
        t.pose(x-.572,x+.572,1.061,2.106,z-.11,z+.04,'bloc3')
    t.fin(c,m,'Retours • appuis, seuils et couvertures',.005)
    mur(c,m,'Au-delà des portes • galerie basse',-5.455,6.54,-.29,4.91,(0,15.284),0,.248)
    voute(c,m,'Berceau • grande roue',-1.177,2.106,1.934,12.682,4.014,5.537)
    voute(c,m,'Berceau • passage oriental',3.56,6.11,1.934,12.682,3.666,4.901,True)
    voute(c,m,'Berceau • galerie ouest',-5.118,-2.62,1.934,12.682,3.322,4.565,True)
    for k,y in enumerate([6.195,9.999]):
        for x in [-3.873,4.837]:
            t=Taille()
            w=Baie(x,1.218,-.03,(3.28 if x<0 else 3.618),1.173)
            couronne(t,w,.291,.197)
            o=t.fin(c,m,'Arc doubleau • '+('ouest' if x<0 else 'est')+f' {k+1}',.0026)
            o.location.y=y-.14
