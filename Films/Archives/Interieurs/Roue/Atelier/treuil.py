"""Charpenterie de la grande roue. Toutes les pièces sont en mètres."""
from taille import *
from math import tau,atan2
from mathutils import Matrix
Y=7.95
Z=2.03
R=3.
X=.93
L=1.34
N=120
def p(x,r=0,a=0):return V((x,Y-r*sin(a),Z+r*cos(a)))
def veinure():return 'chene'+str(alea.choice([0,1,2,3,4,4,5,5,7]))
class Bois(Taille):
    """Le fil du bois suit chaque pièce, y compris dans un maillage groupé."""
    def __init__(self):
        super().__init__()
        self.fil=[]
    def volume(self,lits,m,l=False,types=None):
        centre=lambda u:sum((V(x) for x in u),V())/len(u)
        o=centre(lits[0]);u=(centre(lits[-1])-o).normalized()
        v=u.orthogonal().normalized()
        M=Matrix([u,v,u.cross(v)])
        d=V((alea.random()*11,alea.random()*3,alea.random()*3))
        self.fil.extend(M@(V(a)-o)+d for lit in lits for a in lit)
        super().volume(lits,m,l,types)
    def poutre(self,a,b,large,prof,mat=None,n=(1,0,0),brut=0):
        a,b=V(a),V(b)
        u=(b-a).normalized()
        g=(V(n)-u*V(n).dot(u)).normalized()
        assert g.length>.9
        h=u.cross(g)
        v=[]
        nb=max(5,int((a-b).length*7)) if brut else 1
        for i in range(nb+1):
            pt=a.lerp(b,i/nb)
            v.append([pt+g*(j*large*.5+alea.uniform(-brut,brut))+h*(k*prof*.5+alea.uniform(-brut,brut))
                      for j,k in ((1,1),(-1,1),(-1,-1),(1,-1))])
        self.volume(v,mat or veinure())
    def cercle(self,x,d,r,s,a,b,nb=10,mat=None):
        self.volume([[p(x,r,k),p(x+d,r,k),p(x+d,s,k),p(x,s,k)]
                     for k in (a+(b-a)*j/nb for j in range(nb+1))],mat or veinure())

def clou(t,pt,axe,r=.014,m='fer'):
    v=V(axe).normalized()
    t.axe(pt-v*.008,pt+v*.004,r*1.16,m,10)
    t.axe(pt+v*.002,pt+v*.009,r*.81,m,6)
def jante(c,m):
    a,b=X-L/2,X+L/2
    t=Bois();boulons=Taille();crans=Bois()
    for i in range(N):
        pas=tau/N;u=i*pas
        f=pas*.5-.00112
        r=R+alea.uniform(-.003,.003)
        t.volume([[p(x,r,u-f),p(x,r,u+f),p(x,r-.052,u+f),p(x,r-.052,u-f)] for x in (a,b)],veinure())
        for x in (a+.058,b-.058):
            clou(boulons,p(x,r+.009,u),p(0,1,u)-p(0),.0109,'rouille' if i%3 else 'fer')
        if i%2==0:
            for x in (a+.187,b-.187):
                clou(boulons,p(x,r+.001,u),p(0,1,u)-p(0),.008,'tar')
            # Les tasseaux sont pris entre les deux joues.
            crans.volume([[p(x,d,u+w) for d,w in [(2.954,-.012),(2.954,.012),(2.89,.011),(2.882,.008),(2.882,-.008),(2.89,-.011)]]
                        for x in (a+.135,b-.135)],veinure())
    t.fin(c,m,'Tambour • 120 planches jointives',.0031)
    crans.fin(c,m,'Tambour • 60 tasseaux de marche',.004)
    t=Bois()
    for j,x in enumerate([a,b-.136]):
        for i in range(16):
            u=i*tau/16
            t.cercle(x,.136,2.816,2.951,u+.00045,u+tau/16-.00045)
            t.cercle(x-.004,.144,1.482,1.579,u+.00083,u+tau/16-.00083)
    t.fin(c,m,'Joues • jantes et cercles de liaison en segments',.004)
    fers=Bois()
    for x in [a+.019,b-.097]:
        for i in range(8):
            u=i*tau/8
            fers.cercle(x,.078,2.995,3.008,u,u+tau/8,24,'rouille')
            fers.cercle(x-.004,.086,3.006,3.014,u-.016,u+.016,3,'fer')
    fers.fin(c,m,'Joues • deux frettes en fer et éclisses',.0019)
    t=Bois()
    for j,x in enumerate([a+.068,b-.068]):
        sx=(-1,1)[j]
        for i in range(16):
            u=i*tau/16
            for r,s in ((.175,1.489),(1.571,2.83)):
                if i%2 and r<1:continue
                t.poutre(p(x,r,u),p(x,s,u),.117,.129 if not i%2 else .096,brut=.0029)
            for r in (1.536,2.794,2.86):
                clou(boulons,p(x+sx*(.073 if r!=2.794 else .059),r,u),(sx,0,0),.012)
            if i%2==0:
                # Brides à cheval sur la jonction d'un long rayon et de la jante.
                t.poutre(p(x+sx*.069,2.606,u),p(x+sx*.069,2.891,u),.017,.065,'rouille')
                for r in (2.633,2.711):clou(boulons,p(x+sx*.077,r,u),(sx,0,0),.011)
        # Les renforts intérieurs décalés relient les rayons par paires.
        for i in range(4):
            u=i*tau/4
            t.poutre(p(x-sx*.084,1.472,u),p(x-sx*.084,1.472,u+pi/2),.068,.082,brut=.0015)
            for v in [u,u+pi/2]:
                clou(boulons,p(x-sx*.12,1.44,v),(-sx,0,0))
    t.fin(c,m,'Rayonnage • deux flancs de seize rayons alternés',.0051)
    boulons.fin(c,m,'Clous forgés et chevilles des jantes',.00085)
    arbre=Bois()
    arbre.axe(p(-1.122),p(2.179),.231,'chene1',12)
    arbre.axe(p(-.87),p(.198),.278,'chene0',32)
    for x in (-.906,.189):arbre.axe(p(x),p(x+.037),.322,'rouille',40)
    for x in (.32,1.55):
        arbre.axe(p(x-.103),p(x+.087),.279,'chene6',12)
        arbre.axe(p(x-.115),p(x-.091),.29,'fer',24)
    arbre.fin(c,m,'Arbre, moyeux et bobine du câble',.005)
    support(c,m)

def support(c,m):
    mont=Bois();fer=Taille()
    x=2.676
    for k in (-1,1):
        y=Y+1.394*k
        mont.poutre((x,y,-1.387),(x,y,2.225),.245,.175,'chene3',brut=.011)
        mont.poutre((x,Y+.325*k,-.91),(x,Y+1.07*k,-.38),.157,.136,'chene1',brut=.008)
        for z in (-.38,2.178):clou(fer,V((x+.132,y,z)),(1,0,0),.03)
    for z in (-.404,2.193):
        mont.poutre((x,Y-1.5,z),(x,Y+1.5,z),.298,.284,'chene1',brut=.019)
    # Poteau massif, joues latérales, assemblages évidés et frette de palier.
    mont.poutre((x,Y,-1.478),(x,Y,2.109),.369,.432,'chene2',brut=.012)
    for k in (-1,1):
        y=Y+k*.286
        mont.poutre((x-.046,y,-.552),(x-.046,y,2.097),.365,.151,'chene0',brut=.015)
        for z in (.148,1.741,1.916):
            clou(fer,V((x+.152,y,z)),(1,0,0),.026)
    for z in (.288,1.74):
        fer.pose(x+.166,x+.203,Y-.041,Y+.041,z-.107,z+.113,'ombre')
    for dy in (.185,.36,-.342,-.228):
        fer.pose(x+.135,x+.163,Y+dy-.017,Y+dy+.017,2.121,2.27,'fer')
    mont.axe(p(2.13),p(x-.082),.142,'fer',24)
    mont.poutre((x-.256,Y,1.22),(x-.256,Y,1.948),.272,.416,'chene6')
    fer.pose(2.235,2.50,Y-.233,Y+.233,1.758,1.923,'fer')
    # À l'ouest, la tête de l'arbre porte sur la maçonnerie.
    mont.axe(p(-1.47),p(-1.01),.157,'fer',28)
    mont.poutre((-1.054,Y,-1.42),(-1.054,Y,1.81),.252,.397,'chene3',brut=.009)
    fer.pose(-1.27,-.906,Y-.217,Y+.217,1.789,1.875,'fer')
    mont.fin(c,m,'Bâti • traverse haute, poteaux et semelles',.009)
    fer.fin(c,m,'Paliers • liens, mortaises et têtes forgées',.0028)

def cable(c,m):
    # Neuf tours continus. La tangence haute suit la corde vers la baie du poulain.
    path=[]
    for i in range(1081):
        u=i/1080;ang=9*tau*(u-1)
        path.append((p(-.79+.897*u,.333,ang),p(0,1,ang)-p(0)))
    for i in range(1,311):
        u=i/310
        path.append((V((.107-.107*u,Y-(Y-1.31)*u,Z+.333-.095*4*u*(1-u)-.037*u)),V((0,0,1))))
    for i in range(1,21):
        u=i*1.195/20
        path.append((V((0,1.31-.313*sin(u),Z+.296+.313*(cos(u)-1))),V((0,-sin(u),cos(u)))))
    for i in range(1,87):
        path.append((path[-1][0]+V((0,-.0081,-.02051)),path[-1][1]))
    t=Taille()
    for k in range(3):
        rings=[];s=0
        for j,(pt,n) in enumerate(path):
            if j:s+=(pt-path[j-1][0]).length
            tangent=(path[min(j+1,len(path)-1)][0]-path[max(0,j-1)][0]).normalized()
            lat=tangent.cross(n).normalized();n=lat.cross(tangent)
            u=tau*(k/3+s/.287)
            r=cos(u)*lat+sin(u)*n
            d=pt+.02325*r
            b=tangent.cross(r)
            rings.append([d+.0277*(cos(a*tau/9)*r+sin(a*tau/9)*b) for a in range(9)])
        t.volume(rings,'chanvre',True)
    o=t.fin(c,m,'Chanvre • trois torons continus sur neuf tours')
    o['Longueur sur axe (m)']=s
    t=Bois()
    for x,r in ((-.279,.30),(-.23,.258),(.225,.301)):
        t.axe((x,1.31,Z-.017),(.278 if x>0 else -.224 if x<-.26 else .226,1.31,Z-.017),r,'chene3',48)
    t.axe((-.875,1.31,Z-.017),(.875,1.31,Z-.017),.076,'fer',24)
    t.fin(c,m,'Renvoi du câble vers le plan incliné',.003)
