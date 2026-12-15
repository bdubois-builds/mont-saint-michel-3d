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
        return [a]+[k for w in act for k in (w.x-w.demi(z),w.x+w.demi(z))]+[b]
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
    a=w.x;r=w.r
    b=w.bas;h=w.naissance
    n=max(1,round((h-b)/.30))
    for s in (-1,1):
        for k in range(n):
            x0=a+s*r;x1=a+s*(r+large+alea.uniform(-.028,.007))
            t.pose(min(x0,x1),max(x0,x1),-.039,depth,b+(h-b)*k/n+.004,b+(h-b)*(k+1)/n-.004,bloc())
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

# Quatre jours hauts et un jour bas en retour. Vitrage modeste, sans rosace.
JOURS=[Baie(1.23,.681,.76,3.29,.28),Baie(4.78,.545,1.93,3.775,.14),
       Baie(9.31,.562,1.98,3.81,.127),Baie(13.815,.54,2.01,3.72,.133)]
PASSAGES=[Baie(15.655,.496,-.03,1.98,.177,'porte'),Baie(17.963,.507,-.03,1.964,.306,'porte'),
          Baie(19.614,.441,-.04,1.945,.115,'porte'),Baie(22.80,.42,-.03,1.95,.16,'porte')]
NICHE=[Baie(-x,1.427,-.02,2.396,1.815,'niche',.625) for x in (14.98,9.53,4.648)]
OUEST=[Baie(-2.265,.568,-.032,1.94,.21,'porte'),Baie(2.282,.567,-.032,1.94,.21,'porte')]
def vitrage(t,f,g,w):
    x=w.x;r=w.r;z=w.bas;h=w.naissance
    # Retour de baie ébrasé, puis vitrage en fond de tableau.
    for s in (-1,1):
        n=round((h-z)/.284)
        for k in range(n):
            a=z+(h-z)*k/n;b=z+(h-z)*(k+1)/n
            t.volume([[(x+s*u,d,a),(x+s*(r+.028),d,a),(x+s*(r+.028),d,b),(x+s*u,d,b)] for d,u in ((.015,r-.004),(.79,r-.173))],'joint')
            t.volume([[(x+s*u,d,a+.006),(x+s*(r+.011),d,a+.006),(x+s*(r+.011),d,b-.006),(x+s*u,d,b-.006)] for d,u in ((.009,r-.016),(.79,r-.186))],['bloc1','bloc2','bloc4','bloc3','bloc2'][k%5])
    t.pose(x-r-.081,x+r+.081,-.082,.855,z-.134,z+.004,'pierre')
    a=r-.172
    for u in (-a,a):
        f.pose(x+u-.026,x+u+.026,.747,.82,z,h+.009,'meneau')
    n=4
    for i in range(1,n):
        u=x-a+2*a*i/n
        f.pose(u-.006,u+.006,.764,.807,z,h,'meneau')
    for i in range(round((h-z)/.292)+1):
        k=z+(h-z)*i/round((h-z)/.292)
        f.pose(x-a,x+a,.762,.796,k-.007,k+.007,'meneau')
    for i in range(13):
        u=-r+2*r*i/13;v=-r+2*r*(i+1)/13
        t.volume([[(x+u,y,h-.004),(x+v,y,h-.004),(x+v,y,w.haut(v)+.001),(x+u,y,w.haut(u)+.001)] for y in (.774,.854)],'bloc2')
    g.pose(x-r,x+r,.806,.818,z-.005,h+.004,'verre')

def porte(t,f,w,d):
    x=w.x;r=w.r
    # Porte de chêne à lames verticales et pentures.
    t.pose(x-r,x+r,d,d+.064,w.bas,w.pic+.005,'bois')
    for k in range(7):
        u=x-r+2*r*k/7
        t.pose(u+.004,u+2*r/7-.004,d-.029,d+.003,w.bas,w.pic+.003,'bois')
    for z in (.245,1.621):
        f.pose(x-r,x+r*.72,d-.056,d-.027,z-.028,z+.028,'fer')
        for j in range(5):
            a=x-r*.875+.33*r*j
            f.axe((a,d-.067,z),(a,d-.049,z),.017,'rouille')
    f.axe((x+r*.61,d-.082,.97),(x+r*.61,d-.03,.97),.031,'fer')
    for j in range(16):
        def q(a):return (x+r*.61+.063*cos(a),d-.085,.917+.063*sin(a))
        f.axe(q(j*pi/8),q((j+1)*pi/8),.008,'fer')

def finir(t,c,m,nom,p=(0,N,0),angle=0):
    o=t.fin(c,m,nom)
    o.location=p;o.rotation_euler.z=angle
    return o

def murs(c,g,m):
    t=Taille();f=Taille();gl=Taille()
    parement(t,-.33,27.18,-.19,5.35,0,.97,JOURS+PASSAGES)
    for w in JOURS:
        couronne(t,w,.176,.126);vitrage(t,f,gl,w)
    for w in PASSAGES:
        couronne(t,w,.877,.142);porte(t,f,w,.76)
    finir(t,c,m,'Nord • moellons et baies profondes')
    finir(f,g,m,'Nord • fers et châssis')
    finir(gl,g,m,'Nord • quatre vitrages clairs')
    t=Taille()
    parement(t,-16.95,.15,-.15,5.4,0,1.813,NICHE,False)
    for w in NICHE:
        couronne(t,w,1.802,.179)
        parement(t,w.x-w.r-.08,w.x+w.r+.08,-.13,4.528,1.727,.265,petit=True)
        for a in (w.x-w.r,w.x+w.r):
            t.pose(a-.105,a+.105,-.1,1.762,2.263,2.387,'pierre')
            t.pose(a-.041,a+.041,-.047,1.79,2.228,2.268,'bloc3')
        t.pose(w.x-w.r,w.x+w.r,1.67,1.787,2.263,2.387,'bloc3')
    for u,v in [(-16.912,-16.407),(-13.55,-10.93),(-8.12,-6.065),(-3.226,.046)]:
        t.pose(u,v,-.076,.068,2.269,2.389,'bloc3')
        t.pose(u,v,-.092,.079,2.365,2.392,'pierre')
    finir(t,c,m,'Sud • trois arcades aveugles et retraits',(0,S,0),pi)
    t=Taille();a=atan(.081)
    parement(t,-10.61,.14,-.275,5.35,0,.823,[Baie(-4.05,.302,.76,1.59,.231,'niche')])
    t.pose(-4.376,-3.712,.328,.84,.74,1.83,'bloc0')
    couronne(t,Baie(-4.05,.302,.76,1.59,.231,'niche'),.32,.11)
    finir(t,c,m,'Sud • mur oblique et petite niche',(16.82,S,0),pi+a)
    t=Taille()
    parement(t,-3.26,3.26,-.18,5.38,0,1.184,OUEST,False)
    f=Taille()
    for w in OUEST:
        couronne(t,w,1.17,.194)
        # Ferrures et retour de porte dans la galerie transversale.
        for signe in (-1,1):
            u=w.x+signe*(w.r-.023)
            f.pose(u-.022,u+.022,.11,.205,.002,w.naissance+.062,'fer')
            for z in (.208,1.651):
                f.axe((u,.083,z),(u,.083,z+.123),.022,'rouille')
        for j in range(18):
            u=-w.r*cos(pi*j/18);v=-w.r*cos(pi*(j+1)/18)
            f.volume([[(w.x+x,d,w.haut(x)+z) for z,d in [(-.045,.116),(-.045,.198),(.016,.198),(.016,.116)]] for x in (u,v)],'fer')
        s=1 if w.x>0 else -1
        u=w.x+s*(w.r-.027)
        for k in range(8):
            v=.155+.132*k
            f.pose(u-.025,u+.025,v+.003,v+.129,.017,1.886,'bois')
        for z in (.25,1.678):
            f.pose(u-.04,u+.04,.141,1.16,z-.024,z+.024,'fer')
        t.pose(w.x-w.r,w.x+w.r,.072,.235,.001,.034,'colonne')
    finir(f,c,m,'Ouest • huisseries et deux battants ouverts',(0,0,0),pi/2)
    finir(t,c,m,'Ouest • portes jumelles',(0,0,0),pi/2)
    t=Taille()
    # Galerie transversale en arrière des deux portes.
    parement(t,-3.59,3.59,-.18,3.49,0,.51)
    t.pose(-3.58,3.58,-2.4,.17,3.31,3.68,'bloc1')
    for x in (-3.56,3.46):t.pose(x,x+.12,-2.6,.2,-.1,3.48,'bloc2')
    finir(t,c,m,'Ouest • retour de la galerie',(-3.47,0,0),pi/2)
    t=Taille();f=Taille()
    w=Baie(-1.605,.789,-.067,2.08,.95,'porte',.29)
    parement(t,-3.61,2.87,-.3,5.42,0,.88,[w])
    couronne(t,w,.858,.234)
    # Court prolongement du passage est.
    parement(t,-3.61,2.76,-.28,4.,3.195,.54,[Baie(-2.34,.625,-.01,1.77,.53,'porte')])
    porte(t,f,Baie(-2.34,.625,-.01,1.77,.53,'porte'),3.58)
    t.pose(-3.7,2.7,.85,3.47,3.434,3.71,'bloc2')
    for x in (-3.3,1.21):t.pose(x,x+.19,.62,3.31,-.2,3.635,'bloc2')
    finir(t,c,m,'Est • passage voûté et retour',(AXES[-1],0,0),-pi/2)
    finir(f,c,m,'Est • porte au-delà de la travée',(AXES[-1],0,0),-pi/2)
