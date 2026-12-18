"""Couverture sur le déambulatoire. Les coordonnées sont en mètres.
La coupe des parements provient de la scène. Le profil du zinc est proposé.
Blender 4.5, numpy et Shapely 2.1 (GEOS >= 3.10) à la construction uniquement.
"""
from math import atan2, cos, sin, pi, hypot, ceil
import numpy as np
import shapely as sh

ANGLE=atan2(.102,.994)+.162
R=np.array([[cos(ANGLE),-sin(ANGLE)],[sin(ANGLE),cos(ANGLE)]])
CENTRE=np.array((-14.,26.96))+R@np.array((13.43+8.61,-29.4))
SOL=90.57
TABLE='Chevet • terrasse, balustrade et appuis des arcs-boutants'
def local(v):
    return (np.asarray(v)[...,:2]-CENTRE)@R

def empreintes(s):
    """Section horizontale des volumes en place, y compris les dés de l'escalier."""
    sol=[];coupes={}
    for o in s.objects:
        if o.type!='MESH' or not o.name.startswith(('Escalier de dentelle',TABLE,'Chevet • pinacles','Chevet • remplages de la terrasse','Chevet • éperon','Élévation ')):continue
        me=o.data;M=np.asarray(o.matrix_world)
        v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
        v=v@M[:3,:3].T+M[:3,3]
        if o.name==TABLE:
            sol=[v[list(p.vertices),:2] for p in me.polygons if p.material_index==1 and p.normal.z>.99]
            assert len(sol)==33 and all(abs(p.center.z-SOL)<.0001 for p in me.polygons if p.material_index==1)
        me.calc_loop_triangles()
        f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
        z=v[:,2]-(SOL+.05)
        m=z[f]>0;f=f[m.any(1)&~m.all(1)]
        if not len(f):continue
        ff=np.roll(f,-1,axis=1);t=(z[f]>0)!=(z[ff]>0)
        u=f[t];w=ff[t]
        coupes[o.name]=(v[u,:2]+(v[w,:2]-v[u,:2])*(z[u]/(z[u]-z[w]))[:,None]).reshape(-1,2,2)
    return sol,coupes

def section(sol,coupes):
    brut=sh.union_all([sh.Polygon(local(p)) for p in sol],grid_size=1e-5)
    assert brut.geom_type=='Polygon'
    pans=[];appuis=[]
    for nom,c in coupes.items():
        if not nom.startswith(('Escalier de dentelle',TABLE,'Chevet • pinacles','Chevet • remplages de la terrasse','Chevet • éperon','Élévation ')):continue
        traits=sh.multilinestrings(np.round(local(c),5))
        poly=sh.polygonize(sh.get_parts(sh.node(traits)))
        for region in poly.geoms:
            if region.area<.001:continue
            (pans if nom.startswith('Élévation ') else appuis).append(region)
    noyau=sh.box(-11,-6.53,0,6.53).union(sh.Point(0,0).buffer(6.61))
    murs=sh.union_all([noyau,*pans,*appuis],grid_size=1e-5)
    # Fermer les fentes de construction des dés avant de tracer le raccord.
    sans=brut.difference(murs).buffer(-.028,join_style=2).buffer(.028,join_style=2)
    aire=max(sh.get_parts(sans),key=lambda p:p.area)
    return aire.simplify(.002,preserve_topology=True),brut,murs

def morceaux(g,type_):
    if g.is_empty:return
    if g.geom_type==type_:yield g
    elif hasattr(g,'geoms'):
        for part in g.geoms:yield from morceaux(part,type_)

def niveau(q):
    return SOL+.009+.0036*(18.6-hypot(max(q[0],0),q[1]))

class Lot:
    def __init__(self):
        self.v=[];self.f=[];self.patine=[];self.uv=[]
    def face(self,poly,valeur,axe=(0,1)):
        ids=[]
        for x,y,z in poly:
            ids.append(len(self.v))
            a,b=R@(x,y)+CENTRE
            self.v.append((float(a),float(b),z))
            self.patine.append(valeur)
            self.uv.append((x*axe[1]-y*axe[0],x*axe[0]+y*axe[1]))
        self.f.append(tuple(ids))
    def feuille(self,p,v,axe):
        for tri in sh.constrained_delaunay_triangles(p).geoms:
            if tri.area<1e-9:continue
            a=list(sh.orient_polygons(tri).exterior.coords)[:3]
            self.face([(x,y,niveau((x,y)))for x,y in a],v,axe)
    def bord(self,a,b,profil,v,onglet=None):
        u=np.asarray(b)-np.asarray(a)
        if np.linalg.norm(u)<.004:return
        u/=np.linalg.norm(u)
        n=np.array([-u[1],u[0]])
        def anneau(p,n):return [(*(p+w*n),niveau(p+w*n)+h)for w,h in profil]
        n1,n2=onglet or (n,n)
        r=anneau(a,n1);s=anneau(b,n2)
        for i in range(1,len(profil)):
            self.face((r[i-1],s[i-1],s[i],r[i]),v,u)
        if not onglet:
            self.face(r,v,u);self.face(s[::-1],v,u)
    def relier(self,g,profil,v):
        for l in morceaux(g,'LineString'):
            a=list(l.coords)
            for p,q in zip(a,a[1:]):self.bord(p,q,profil,v)
    def objet(self,nom,mat,col):
        import bpy
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.v,[],self.f)
        assert not me.validate()
        me.materials.append(mat)
        attr=me.attributes.new('Oxydation','FLOAT','POINT')
        attr.data.foreach_set('value',np.array(self.patine,dtype='f'))
        uv=me.uv_layers.new(name='Sens du laminage')
        ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
        uv.data.foreach_set('uv',np.array(self.uv,'f')[ids].ravel())
        me.update()
        o=bpy.data.objects.new(nom,me);col.objects.link(o)
        o['origine']='Couverture • V39'
        return [len(me.vertices),len(me.polygons)]

def lais():
    # Plats des flancs et raccord en éventail. Le même rayon délimite
    # les deux lés voisins. Les largeurs se resserrent au rond-point.
    for signe in (-1,1):
        for j in range(14):
            x,y=-8.79*j/14,-8.79*(j+1)/14
            yield (x,0),(y,0),(0,signe),(0,signe),j>0
    angles=np.linspace(-pi/2,pi/2,61)
    for i,(u,v) in enumerate(zip(angles,angles[1:])):
        yield (0,0),(0,0),(cos(u),sin(u)),(cos(v),sin(v)),True

def tracer(sol,coupes):
    aire,brut,obstacles=section(sol,coupes)
    assert 290<aire.area<370 and len(aire.interiors)>=9
    utile=aire.buffer(-.098,join_style=2)
    assert utile.geom_type=='Polygon'
    feuilles,plis,solins=Lot(),Lot(),Lot()
    joint=[(-.019,-.005),(-.015,.026),(-.019,.029),(-.019,.033),(-.015,.037),(.013,.037),(.017,.033),(.017,.029),(.013,.026),(.018,-.005)]
    ourlet=[(-.016,-.003),(-.012,.004),(.006,.008),(.011,.005),(.012,-.003)]
    # Les lèvres horizontales recouvrent la naissance du panneau voisin.
    longueur=0;surface=0;count=0
    rng=np.random.default_rng(3905)
    for i,(a,b,u,v,arete) in enumerate(lais()):
        def coupe(t):
            return np.array(a)+np.array(u)*t,np.array(b)+np.array(v)*t
        def ligne(p,d):
            return sh.LineString([p,np.array(p)+np.array(d)*20])
        if arete:
            g=ligne(a,u).intersection(utile);longueur+=g.length
            plis.relier(g,joint,1.07)
        if i==87:
            g=ligne(b,v).intersection(utile);longueur+=g.length
            plis.relier(g,joint,1.07)
        axe=np.array(u,float)+np.array(v);axe/=np.linalg.norm(axe)
        coef=rng.uniform(.918,1.083)
        t=5.3+rng.uniform(-.12,.12)+(i%2)*.46
        for h in range(6):
            fin=t+2.65
            p,q=coupe(t);w,z=coupe(fin)
            pan=sh.Polygon([p,q,z,w]).intersection(aire)
            for morceau in morceaux(pan,'Polygon'):
                if morceau.area<1e-7:continue
                feuilles.feuille(morceau,coef*rng.uniform(.953,1.047),axe)
                surface+=morceau.area;count+=1
            plis.relier(sh.LineString([w,z]).intersection(utile),ourlet,.865)
            t=fin
    assert abs(surface-aire.area)<.001,(surface,aire.area)
    # Recouvrement horizontal, pli, relevé et réglet sous le parement.
    # Tous les anneaux sont orientés avec l'air libre à gauche du tracé.
    profil=[(-.027,.127),(.005,.127),(.021,.116),(.025,.103),(.017,.098),(.024,.041),(.05,.014),(.121,.009),(.128,.004),(.128,-.005)]
    for ring in sh.get_rings(sh.orient_polygons(aire)):
        # Même bissectrice aux deux extrémités contiguës. Les quatre
        # profils des dés se rejoignent sans bouts tronqués ni superpositions.
        points=np.array(ring.coords)
        u=np.diff(points,axis=0)
        u/=np.linalg.norm(u,axis=1)[:,None]
        n=np.stack((-u[:,1],u[:,0]),axis=1)
        v=n+np.roll(n,1,axis=0)
        rayon=np.linalg.norm(v,axis=1)[:,None]
        v/=np.maximum(.5*rayon**2,.42*rayon+1e-10)
        for i,(a,b) in enumerate(zip(points,points[1:])):
            if max(a[0],b[0])<-8.78:continue
            solins.bord(a,b,profil,.876,(v[i],v[(i+1)%len(v)]))
    stats=dict(assise=SOL,aire_brute=round(brut.area,3),aire_nette=round(aire.area,3),
        surface_traitee=round(surface,3),appuis_isoles=len(aire.interiors),
        feuilles=count,longueur_joints_m=round(longueur,3),pente=0.0036)
    return {'Bacs à patine variable':feuilles,'Joints debout et agrafures':plis,'Relevés et solins':solins},stats

