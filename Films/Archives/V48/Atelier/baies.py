"""Volumes percés, clés de voûte et cadres dans les repères des maçonneries conservées."""
from pierre import *
from shapely import Polygon,box,constrained_delaunay_triangles,orient_polygons,get_parts,union_all
from math import acos
# Repères V35, Arches-Exterieures, Facades, V47. La seconde coordonnée croît vers l'extérieur.
L=Repere((34.25,-16.06),(34.75,-15.1939745962))
B=Repere((-46.5,-27.32),(-45.5,-27.585))
H=Repere((-44.,-25.50),(-43.,-25.61))
J=Repere((-43.24714,-25.74378),(-42.24714,-25.4846132))
U=Repere((-48.56038,-25.80218),(-47.56038,-25.6182497))
V=Repere((-53.83,-26.8),(-52.83,-27.06))
S=Repere((41.20,-5.1),(48.5,-6.46))
class Gaultier(Repere):
    # Le premier axe est l'abscisse dans le master. Le fruit est mesuré suivant -Y.
    def __call__(self,x,d,h):return x,-30.045+.055*(x+15)-d,h
    def uv(self,x,y):return x,-30.045+.055*(x+15)-y
G=Gaultier((-15,-30.045),(-14,-29.99))
VERRE='Logis V35 • Vitre en retrait'
PATINE='Arcs-boutants • pierre grise et lichens des glacis'
ECHELLE[PATINE]=.467
R.seed(485117)
def cote(d,u,z):return d(u,z)if callable(d)else d
def paroi(o,F,forme,arriere,nu,m=M_MOELLON,tableau=None):
    """Solide orienté dans le plan longitudinal. Les évidements traversent le mur."""
    def point(v,d):
        u,z=v;return F(u,cote(d,u,z),z)
    assert forme.is_valid and not forme.is_empty
    for p in get_parts(orient_polygons(forme)):
        if p.geom_type!='Polygon' or p.area<1e-8:continue
        for tri in constrained_delaunay_triangles(p).geoms:
            vs=list(tri.exterior.coords)[:-1]
            for d,s in [(nu,1),(arriere,-1)]:
                o.face([point(v,d)for v in vs],m,vers=(F.s*s,-F.c*s,0))
        for ring in (p.exterior,*p.interiors):
            for a,b in zip(ring.coords, list(ring.coords)[1:]):
                o.face([point(a,arriere),point(b,arriere),point(b,nu),point(a,nu)],tableau or m)
def rectangle(x,z,w,h):
    return box(x-w*.5,z,x+w*.5,z+h)
def voute(x,r,b,s,h,segments=32):
    # Deux arcs de cercle dont la jonction est à la clef, ou une anse surbaissée.
    def f(a):
        if h-s<=r:
            return x-r*cos(a*pi),s+(h-s)*sin(a*pi)
        rad=(r*r+(h-s)**2)/(2*r)
        t=acos((rad-r)/rad)*min(a,1-a)*2
        return x+(-1 if a<.5 else 1)*(rad*cos(t)-rad+r),s+rad*sin(t)
    return Polygon([(x-r,b),(x+r,b)]+[f(j/segments)for j in range(segments,-1,-1)])
def mur(o,F,a,b,z,Z,jours,d0,d1,m=M_MOELLON):
    paroi(o,F,box(a,z,b,Z).difference(union_all(jours)),d0,d1,m)
def vitre(o,F,x,r,b,s,h,d,pas=.16):
    p=voute(x,r,b,s,h)
    paroi(o,F,p,d-.051,d,VERRE)
    for u in np.arange(x-r+pas,x+r-.025,pas):
        j=p.intersection(box(u-.012,b-.01,u+.012,h+.1))
        if j.area>.001:paroi(o,F,j,d-.005,d+.027,M_FER)
    for z in np.arange(b+.282,h-.018,.282):
        j=p.intersection(box(x-r-.01,z-.012,x+r+.01,z+.012))
        if j.area>.001:paroi(o,F,j,d+.026,d+.045,M_FER)
def encadrer(o,F,x,b,w,h,d,l=.12):
    for a in [x-w/2-l,x+w/2]:
        n=max(1,round(h/.286))
        for j in range(n):
            F.dalle(o,a,a+l,d-.168,d+alea(.036,.049),b+h*j/n+.002,b+h*(j+1)/n-.002,un(PIERRES),.008)
    for z,v in [(b-.95*l,.108),(b+h,.058)]:
        F.dalle(o,x-w/2-l*1.24,x+w/2+l*1.24,d-.159,d+v,z,z+l*.953,TAILLE,.009)
def chainage(o,F,u,d,a,b,k=1):
    n=max(1,round((b-a)/.321))
    for j in range(n):
        z=a+(b-a)*j/n;w=alea(.295,.427)+.124*(j%2)
        F.dalle(o,min(u,u+w*k),max(u,u+w*k),d-.094,d+alea(.033,.068),z+.003,z+(b-a)/n-.003,un(PIERRES),.009)
def sommier(o,F,x,r,b,s,d,largeur):
    for i in [-1,1]:
        y=x+i*r;t=y+i*largeur
        n=round((s-b)/.271)
        for j in range(n):
            z=b+(s-b)*j/n
            F.dalle(o,min(y,t),max(y,t),d-.261,d+.072,z+.003,z+(s-b)/n-.002,un(PIERRES),.009)
def cintre(o,F,x,r,s,f,d,l,n):
    for i in range(n):
        a,b=(i+.014)*pi/n,(i+.986)*pi/n
        def p(t,offset):return x+(r+offset)*cos(t),s+(f+offset)*sin(t)
        P=Polygon([p(a,0),p(a,l),p(b,l),p(b,0)])
        paroi(o,F,P,d-.236,d+(.123 if i==n//2 else .071),un(PIERRES))
def longrine(o,F,u0,u1,d0,d1,z0,z1,t,mat):
    F.bloc(o,u0,u1,d0,d1,lambda u,v:z0+(v-d0)*(z1-z0)/(d1-d0)-t,lambda u,v:z0+(v-d0)*(z1-z0)/(d1-d0),mat)

