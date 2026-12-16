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
