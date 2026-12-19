"""Maçonnerie de la façade sud. x suit la nef, d est positif au sud, z est l'altitude NGF."""
from blocs import *
from repere import local
class Sud(Lot):
    def __init__(self,voie=None):
        super().__init__('toit')
        self.contact=voie or (lambda x,z,d:(x,-d,z))
    def anneaux(self,sections,mat):
        super().anneaux([[self.contact(*p)for p in boucle] for boucle in sections],mat)
def assises(a,b,hauteur):
    nb=max(1,round((b-a)/hauteur))
    h=[R.uniform(.79,1.19)for _ in range(nb)];z=a
    for j,q in enumerate(h):
        Z=b if j==nb-1 else z+q*(b-a)/sum(h)
        yield z,Z
        z=Z
def nuance_pied():
    return R.choice(['ter3','ter4','ter6','bas','ter6','ter7','ter8','ter8','ter1','ter3','ter2'])
def pierre(lot,x,X,z,Z,g,d,mat=None,creux=.005):
    if min(X-x,Z-z)<.027:return
    j=creux*R.uniform(.76,1.22)
    p=R.uniform(.004,.012);r=R.uniform(.002,.016)
    rough=R.uniform(.004,.009)
    a,b,c,h=x+j,X-j,z+j,Z-j
    e=min(.031,(Z-z)*.15,(X-x)*.15)*R.uniform(.39,1.27)
    # Arêtes irrégulières et angles abattus, sans modifier les lits.
    q=[(a+e,c),(b-e*.89,c),(b,c+e*.75),(b,h-e*1.12),(b-e*.63,h),
       (a+e*.77,h),(a,h-e),(a,c+e*.92)]
    lot.panneau(q,g,decal(d,p-.007),mat or ton(),rough,r)
def mur(lot,x,X,z,Z,d,h=.273,pas=.46,prof=1.21,f=ton):
    if min(X-x,Z-z)<.005:return
    lot.bloc(x,X,z,Z,decal(d,-prof),decal(d,-.014),'mortier')
    for a,b in assises(z,Z,h):
        for u,w in coupe(x,X,pas*R.uniform(.82,1.15),.142):
            pierre(lot,u,w,a,b,decal(d,-.147),d,f(),.0049)
def peau(x,z):
    return 19.207-.0204*(x+35)+.0346*max(69.14-z,0)-.0043*max(z-73.,0)
def pente(x,z):
    return 23.898+.2023*(x+35)-.3636*(z-60.)
def talus(x,z):return 29+(53.114+.5633*(x+35)-z)/1.384
def cote(x,d):return 53.114+.5633*(x+35)-1.384*(d-29)
def pied(x,z):return min(60.044,cote(x,z))
def forme(a,b,w,h,t):
    return (a+w*cos(t),b+h*sin(t))
def arc(x,r,b,h,t,ogive=.31):
    # Deux arcs de cercle brisés. Leurs centres sont décalés dans le plan de naissance.
    q=math.cos(t)
    k=ogive
    phi=math.acos(k/(1.+k))
    alpha=(t if t<pi*.5 else pi-t)*phi/(pi*.5)
    return (x+(1 if q>=0 else -1)*r*((1+k)*cos(alpha)-k),b+h*sin(alpha)/sin(phi))
def cintre(lot,x,r,b,h,e,d,prof,mat=rive,k=.31,nb=12,haut=None,debord=.025):
    def point(i,ext):
        return arc(x,r+(e if ext else 0),b,h+(e if ext else 0),pi*i/nb,k)
    for i in range(nb):
        u,v=point(i,True),point(i+1,True)
        def contour(j):
            return [point(i+j,False),point(i+j,True),point(i+1-j,True),point(i+1-j,False)]
        lot.panneau(contour(0.),decal(d,-prof),decal(d,-.02),'mortier')
        lot.panneau(contour(.019),decal(d,-prof+.021),decal(d,debord+R.uniform(-.003,.005)),mat(),.006,.009)
        if haut is not None:
            q=[v,u,(u[0],haut),(v[0],haut)]
            lot.panneau(q,decal(d,-prof),decal(d,-.014),'mortier')
            lot.panneau(q,decal(d,-.072),d,ton(),.004,.005)
def panneau(x,r,a,b,h,k=.31):
    return [(x-r,a),(x+r,a)]+[arc(x,r,b,h,j*pi/14,k)for j in range(15)]

