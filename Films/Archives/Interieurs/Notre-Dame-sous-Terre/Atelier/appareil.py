"""Parements et lits de pose. Tailles disposées selon l’extrados de chaque baie."""
from tailleur import *
class Corps:
    def __init__(self):self.liste=[]
    def lot(self,nom,g='Murs',bev=0):
        p=Pierres(nom);self.liste.append((p,g,bev));return p
def pierre(p,poly,mp,d,m,bosse=.012):
    if poly.interiors or poly.area<.007 or len(poly.exterior.coords)>9 or poly.minimum_clearance<.031:
        p.extrusion(poly,mp,d+uni(-.003,.003),d+.076,m)
        return
    g=[V(a) for a in list(shp.orient_polygons(poly).exterior.coords)[:-1]]
    c=V(poly.centroid.coords[0]);bords=[];r=uni(-bosse*.79,bosse*.63)
    for i,u in enumerate(g):
        w=g[(i+1)%len(g)]
        v=g[i-1]
        h=uni(.012,.054)
        bords.extend((u.lerp(v,min(.26,h/(v-u).length)),u.lerp(w,min(.25,h/(w-u).length))))
        if (w-u).length>.294:bords.append(u.lerp(w,uni(.31,.67)))
    def contour(k,z,ecart):
        return [mp(*p.lerp(c,k+uni(-.008,.008)),d+z+uni(-ecart,ecart)) for p in bords]
    p.prisme([contour(.009,.072,.002),contour(.018,r+.009,.004),contour(.079,r-.003,.005),contour(.236,r-.007,.006)],m)
def mur(p,mp,q,h=.221,w=.394,m='moellon',d=0,t=.241,jeu=.009,bosse=.014):
    if q.is_empty:return
    if t:p.extrusion(q,mp,d+.0035,d+t,'joint')
    x,z,X,Z=q.bounds
    zs=pas(z,Z,h,.226)
    for j,(a,b) in enumerate(zip(zs,zs[1:])):
        xs=pas(x,X,w*uni(.75,1.24),.291)
        for f,l in zip(xs,xs[1:]):
            e=jeu*.5
            # Accord des joints d’assise et décrochement des joints verticaux.
            forme=Polygon([(f+e,a+e+uni(-.009,.014)),(l-e,a+e+uni(-.009,.014)),
                           (l-e-uni(-.005,.038),b-e+uni(-.011,.009)),(f+e+uni(-.005,.038),b-e+uni(-.011,.009))])
            for r in composants(shp.intersection(q,forme,grid_size=.0001).simplify(.002)):
                if r.area>.00065:pierre(p,r,mp,d,m,bosse)
def champ(p,mp,q,h,w,m='terre',d=-.003):
    """Lits minces pour les départs des arcs de brique et leur intrados."""
    x,z,X,Z=q.bounds
    p.extrusion(q,mp,d+.009,d+.114,'joint')
    zs=pas(z,Z,h,.072)
    for j,(a,b) in enumerate(zip(zs,zs[1:])):
        xs=pas(x,X,w*uni(.89,1.19),.156)
        for l,r in zip(xs,xs[1:]):
            k=rect(l+.004,a+.006,r-.004,b-.006)
            if not q.contains(k):k=shp.intersection(k,q,grid_size=.0001)
            p.extrusion(k,mp,d+uni(-.005,.003),d+.048,m if uni(0,1)<.74 else 'ferme')
def voussure(p,mp,c,h,r,l,prof,mat='terre',dep=-.011):
    # Les briques rayonnent sur chaque front de l'arc.
    n=int(pi*(r+l*.5)/(.059 if mat=='terre' else .191))
    for i in range(n):
        k=dep+uni(-.009,.006)
        L=l+uni(-.016,.013)
        inter=.0058 if mat=='terre' else .0033
        p.prisme([[mp(c+a*cos(t),h+a*sin(t),z) for a,z in [(r,k),(r+L,k),(r+L,prof),(r,prof)]]
            for t in progression(pi*i/n+inter/r,pi*(i+1)/n-inter/r,2 if n<50 else 1)],mat if mat!='terre' or uni(0,1)<.71 else 'ferme')
def intrados(p,mp,u,v,c,h,r,mode='terre',taille=.284):
    def arc(t,z,d):return mp(c+(r+d)*cos(t),h+(r+d)*sin(t),z)
    def bande(a,b,i,j,D,d,m,n):
        p.prisme([[arc(q,x,g) for x,g in [(a,d),(b,d),(b,D),(a,D)]] for q in progression(i,j,n)],m)
    bande(u,v,0,pi,.157,-.003 if mode=='terre' else .002,'joint',72)
    brique=mode=='terre'
    ns=pas(0,pi,(.061 if brique else .103)/r,.13)
    for i,j in zip(ns,ns[1:]):
        xs=pas(u,v,taille*uni(.84,1.13),.187)
        for a,b in zip(xs,xs[1:]):
            k=uni(-.017,-.008) if brique else uni(-.004,.009)
            m=mode if uni(0,1)<(.76 if brique else .946) else ('ferme' if brique else 'moellon')
            bande(a+.004,b-.004,i+.005/r,j-.005/r,.062,k,m,1 if brique else 2)
def niche(p,mp,c,h,r,t,m='moellon',ar='terre',l=.228,bas=0.,ferme=True):
    voussure(p,mp,c,h,r,l,.156,ar)
    intrados(p,mp,0.,t,c,h,r,ar)
    for s in (-1,1):
        f=lambda u,z,d:mp(c+s*(r+d),z,u)
        mur(p,f,rect(0,bas,t,h),.238,.397,m)
    if ferme:mur(p,mp,cintre(c,h,r+.05,bas-.032),.217,.351,m,t)
