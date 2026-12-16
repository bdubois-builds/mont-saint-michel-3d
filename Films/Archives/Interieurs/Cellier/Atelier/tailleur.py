"""Maçonnerie, profils en plein cintre et passages traversants. Toutes les cotes sont en mètres."""
import bpy,bmesh,math,random
from mathutils import Vector as V
from math import pi,cos,sin,sqrt,atan2,ceil,tau
import shapely as shp
from shapely import Polygon,box as rect
alea=random.Random(1877)
uni=alea.uniform
def nuances(m):
    if m in ('granit','arc','pave','moellon','fin','terre'):
        t=alea.triangular(.618,1.315,.932)
        if alea.random()<.041:t*=.745
        b=uni(-.087,.086)
        if m=='terre':return (t*(1+b),t*(1+b*2.11),t*(1+b*2.13),1)
        return (t*(1+b),t*(1+b*.04),t*(1-b),1)
    t=uni(.71,1.09) if m=='bois' else uni(.925,1.06)
    return (t,t,t,1)
def composants(p):
    if p.is_empty:return
    if isinstance(p,Polygon):
        if p.area>.000058:yield p
    elif hasattr(p,'geoms'):
        for k in p.geoms:yield from composants(k)
def cintre(c,z,r,bas=-.15,n=44):
    return Polygon([(c-r,bas),(c+r,bas)]+[(c+r*cos(pi*i/n),z+r*sin(pi*i/n)) for i in range(n+1)])
def progression(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def pas(a,b,h,ecart=.12):
    n=max(1,round((b-a)/h));u=progression(a,b,n)
    for j in range(1,n):u[j]+=uni(-ecart,ecart)*(b-a)/n
    return u
def murx(x,s=1):
    return lambda a,z,d:(x+d*s,a,z)
def mury(y,s=1):
    return lambda a,z,d:(a,y+d*s,z)
def sol(a,b,d):return (a,b,d)
def ruban(x0,z0,y0=0):
    return lambda a,h,d:(x0+d,y0+a,z0+h)
class Pierres:
    def __init__(self,nom):
        self.nom=nom;self.v=[];self.f=[];self.c=[];self.indices=[];self.nb=0
    def piece(self,v,f,m,teinte=None):
        i=len(self.v);self.v.extend(v)
        self.f.extend([tuple(i+k for k in face) for face in f])
        self.indices.extend([m]*len(f))
        self.c.extend([teinte or nuances(m)]*len(v));self.nb+=1
    def prisme(self,lits,m,teinte=None,clos=False):
        n=len(lits[0]);k=len(lits);assert all(len(a)==n for a in lits)
        f=[] if clos else [list(range(n))[::-1],list(range((k-1)*n,k*n))]
        for j in range(k if clos else k-1):
            a=j*n;b=(j+1)%k*n
            f.extend([(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)])
        self.piece([p for lit in lits for p in lit],f,m,teinte)
    def bloc(self,x0,x1,y0,y1,z0,z1,m,teinte=None):
        self.prisme([[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in (z0,z1)],m,teinte)
    def barre(self,a,b,r,m,n=12):
        a=V(a);b=V(b);w=(b-a).normalized()
        u=w.orthogonal().normalized()*r;v=w.cross(u)
        self.prisme([[c+u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)] for c in (a,b)],m)
    def tore(self,o,u,v,a,b,r,m,n=20,N=6):
        u=V(u).normalized();v=V(v).normalized();normal=u.cross(v);P=V(o)
        lits=[]
        for t in progression(0,tau,n)[:-1]:
            c=P+u*(a*cos(t))+v*(b*sin(t))
            w=(u*(cos(t)/a)+v*(sin(t)/b)).normalized()
            lits.append([c+(w*cos(p)+normal*sin(p))*r for p in progression(0,tau,N)[:-1]])
        self.prisme(lits,m,clos=True)
    def extrusion(self,forme,mapper,d0,d1,m,c=None,div=0):
        for poly in composants(forme):
            poly=shp.orient_polygons(poly)
            if div:poly=poly.segmentize(div)
            if poly.interiors or div:
                pts={};faces=[];bords=[]
                def ids(r):
                    return [pts.setdefault(t,len(pts)) for t in list(r.coords)[:-1]]
                for ring in [poly.exterior,*poly.interiors]:
                    v=ids(ring);bords.extend(zip(v,v[1:]+v[:1]))
                for t in shp.constrained_delaunay_triangles(poly).geoms:
                    faces.append(ids(shp.orient_polygons(t).exterior))
                n=len(pts)
                f=[tuple(reversed(face)) for face in faces]+[tuple(k+n for k in face) for face in faces]
                f.extend((a,b,b+n,a+n) for a,b in bords)
                self.piece([mapper(*uv,d) for d in [d0,d1] for uv in pts],f,m,c)
            else:
                pts=list(poly.exterior.coords)[:-1]
                if len(pts)>2:self.prisme([[mapper(*uv,d) for uv in pts] for d in (d0,d1)],m,c)
    def finir(self,lot,palette,parent,bev=0,segments=2):
        if not self.f:return
        me=bpy.data.meshes.new('CL • '+self.nom)
        me.from_pydata(self.v,[],self.f)
        assert len(me.vertices)==len(self.c)
        slots=list(dict.fromkeys(self.indices))
        for nom in slots:me.materials.append(palette[nom])
        me.polygons.foreach_set('material_index',[slots.index(k) for k in self.indices])
        mem=me.color_attributes.new(name='assise',type='FLOAT_COLOR',domain='POINT')
        mem.data.foreach_set('color',[x for c in self.c for x in c])
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(me);bm.free()
        me.update()
        assert not me.validate(),self.nom
        ob=bpy.data.objects.new(me.name,me);lot.objects.link(ob);ob.parent=parent
        ob['Éléments']=self.nb
        if bev:
            b=ob.modifiers.new('Usure des arêtes','BEVEL');b.width=bev;b.segments=segments;b.limit_method='ANGLE'
            b.angle_limit=.38;b.harden_normals=True;b.use_clamp_overlap=False
            b.miter_outer='MITER_ARC' if bev>.007 else 'MITER_SHARP'
        return ob
def claveaux(lot,mp,c,h,r,w,d1,d2,n,m='arc',jeu=.003,pieds=None):
    """Voussoirs de section annulaire et jambages appareillés."""
    for j in range(n):
        a=pi*j/n+jeu/r;b=pi*(j+1)/n-jeu/r
        dep=d1+uni(-.004,.004);ri=r+uni(-.002,.002)
        lot.prisme([[mp(c+R*cos(t),h+R*sin(t),d) for R,d in ((ri,dep),(r+w,dep),(r+w,d2),(ri,d2))]
                    for t in progression(a,b,max(2,36//n))],m)
    if pieds!=None:
        for s in [-1,1]:
            u=pas(pieds,h,.31)
            for z,Z in zip(u,u[1:]):
                di=d1+uni(-.006,.006)
                lot.prisme([[mp(c+R*s,t,d) for R,d in ((r,di),(r+w,di),(r+w,d2),(r,d2))] for t in [z+.003,Z-.003]],m)
usure=random.Random(157)
def pare(parement,p,mp,dep,mat):
    """Écornures du granit : coupes irrégulières, épaufrures et léger fruit.
    Le chant reste engagé dans le joint continu."""
    g=list(shp.orient_polygons(p).exterior.coords)[:-1]
    if len(g)!=4 or p.minimum_clearance<.126 or p.area<.036:
        parement.extrusion(p,mp,dep+uni(-.006,.0025),dep+.056,mat)
        return
    centre=V((p.centroid.x,p.centroid.y))
    d=dep+uni(-.007,.0014)
    points=[]
    for i,a in enumerate(g):
        u=V(a);v=V(g[(i+1)%4]);n=max(3,round((v-u).length/.076))
        for j in range(n):
            z=u.lerp(v,(j+usure.uniform(-.21,.21) if j else 0)/n)
            points.append((z,not j))
    dos=[];champ=[];chanfrein=[];table=[]
    for z,coin in points:
        sens=(centre-z).normalized()
        f=usure.uniform(-.001,.002)+usure.uniform(0,.012)*coin
        e=usure.uniform(.002,.009)+.46*f
        if usure.random()<.087:e+=usure.uniform(.003,.018)
        dos.append(mp(*z,dep+.058))
        champ.append(mp(*(z+sens*f),d+usure.uniform(.008,.015)))
        chanfrein.append(mp(*(z+sens*(f+e)),d+usure.uniform(-.001,.004)))
        table.append(mp(*(z+sens*(f+e+.008)),d+usure.uniform(-.002,.001)))
    parement.prisme([dos,champ,chanfrein,table],mat)

def assises(parement,fond,mp,zone,h=.29,w=.51,mat='granit',couche=.245,jeu=.008,dep=0,pente=.008,zones=None):
    # Le joint continu et les pierres de parement sont découpés selon la même ouverture.
    if fond is not None:fond.extrusion(zone,mp,dep+.0065,dep+couche,'joint')
    x0,z0,x1,z1=zone.bounds
    bornes=zones if zones else pas(z0,z1,h,.113)
    for i,(z,Z) in enumerate(zip(bornes,bornes[1:])):
        xs=pas(x0-uni(.09,w*1.14),x1+.49,w*uni(.87,1.14),.247)
        for x,X in zip(xs,xs[1:]):
            b=rect(x+jeu,z+jeu,X-jeu,Z-jeu)
            q=shp.intersection(b,zone,grid_size=.0001).simplify(.0018)
            if q.is_empty:continue
            for p in composants(q):
                if p.area<.00155 or p.minimum_clearance<.000015:continue
                if p.area>.027:
                    a=[(u+uni(-pente,pente),v+uni(-pente*.72,pente*.72)) for u,v in list(p.exterior.coords)[:-1]]
                    k=Polygon(a)
                    if k.is_valid and not p.interiors and k.minimum_clearance>.012:p=k
                pare(parement,p,mp,dep,mat)
def taillelits(parement,fond,mp,rayon,z,a,b,m='chaux',large=.36,haut=.189,n=None):
    """Berceau continu, petits lits transversaux pris dans le badigeon."""
    def v(t,x,d):return mp((rayon+d)*cos(t),z+(rayon+d)*sin(t),x)
    def piece(lot,u,U,t,T,d,D,sub,mat,c=None):
        lot.prisme([[v(q,x,h) for x,h in ((u,d),(U,d),(U,D),(u,D))] for q in progression(t,T,sub)],mat,c)
    piece(fond,a,b,0,pi,.009,.196,104,'joint')
    lignes=pas(0,pi,haut/rayon,.082)
    for t,T in zip(lignes,lignes[1:]):
        us=pas(a,b,large*uni(.91,1.1),.29)
        for u,U in zip(us,us[1:]):
            h=uni(-.004,.006)
            mat=m
            # Lacunes de l'enduit près des naissances.
            if m=='chaux' and alea.random()<.32*max(0,1-sin(t)*1.72)**2:
                mat='granit'
            piece(parement,u+.0013,U-.0013,t+.001/rayon,T-.001/rayon,h,.047,2,mat)
def tour(lot,mp,c,h,r,couche,debut,fin,mat='arc',n=24):
    for a,b in zip(progression(0,pi,n),progression(0,pi,n)[1:]):
        lot.prisme([[mp(c+R*cos(t),h+R*sin(t),d) for R,d in ((r,debut),(r+couche,debut),(r+couche,fin),(r,fin))] for t in progression(a,b,4)],mat)

