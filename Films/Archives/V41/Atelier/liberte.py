"""Fond de la cour de la Liberté. Aucun déplacement de la terrasse haute V28."""
import bpy, bmesh, numpy as np
from random import Random
from shapely import Polygon, box, orient_polygons

O=np.array([112.,-93.])
N=np.array([[.64,np.sqrt(1-.64**2)],[np.sqrt(1-.64**2),-.64]])
NOM='V41 • Liberté • fond de cour'
MATERIAUX='V25 • Dalles de schiste • Sud • arêtes'

def appliquer(s,col):
    # Profil lu à 7,71 m sur les faces intérieures du socle « Pavés et marches ».
    # Prolongement de 25 mm sous les parements. Réserve au sud-ouest pour le rocher.
    profil=[(-1.51,-3.37),(2.86,-3.37),(2.94,-2),(3.05,-.7),(3.07,.3),(2.96,.85),
            (2.79,1.36),(2.62,1.74),(2.4,2.01),(2.05,2.36),(1.64,2.68),(1.14,2.92),
            (.51,3.04),(.15,3.05),(-.17,3.05),(-.89,2.85),(-1.5,2.43),(-2.01,1.83),
            (-2.29,1.11),(-2.42,.49),(-2.57,-2.28),(-2.26,-2.37),(-1.93,-2.67),(-1.79,-3.09)]
    limite=Polygon(profil).buffer(.025,join_style=2)
    assert limite.is_valid and not s.objects.get(NOM)
    mats=list(s.objects[MATERIAUX].data.materials)
    assert mats
    rng=Random(4141)
    V=[];F=[];M=[];dalles=0
    # 142 échos du sol, médianes de bande 7,72 m et 7,71 m. Pente locale ajustée.
    def volume(p,bas,haut,mat):
        pts=np.asarray(orient_polygons(p,exterior_cw=True).exterior.coords)[:-1]
        xy=O+pts@N
        z=-.006714*pts[:,0]-.010403*pts[:,1]
        i=len(V);n=len(pts)
        V.extend(np.c_[xy,z+bas].tolist());V.extend(np.c_[xy,z+haut].tolist())
        F.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
        for a in range(n):
            b=(a+1)%n;F.append((i+a,i+b,i+b+n,i+a+n))
        M.extend([mat]*(n+2))
    volume(limite,5.900,7.696,0)
    # La découpe du pavement est une restitution. Le lit de pose ferme les joints.
    rangs=15;pas=6.75/rangs
    for j in range(rangs):
        v=-3.48+pas*j;u=-3.52+rng.uniform(0,.37)
        while u<3.12:
            end=u+rng.uniform(.49,.81)
            g=limite.intersection(box(u+.004,v+.004,end-.004,v+pas-.004))
            for p in getattr(g,'geoms',[g]):
                if p.geom_type=='Polygon' and p.area>.002 and not p.buffer(-.012).is_empty:
                    dalles+=1;volume(p,7.696,7.708535+rng.uniform(-.001,.001),rng.randrange(len(mats)))
            u=end
    me=bpy.data.meshes.new(NOM);me.from_pydata(V,[],F);me.update()
    assert not me.validate()
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.asarray(M,dtype='i'))
    o=bpy.data.objects.new(NOM,me);col.objects.link(o)
    o['Source']='IGN LiDAR HD 0367_6847 • 142 échos du fond, bandes 21 et 22'
    o['Hypothèse']='Calepinage du fond de cour et épaisseur du remplissage sous le pavement'
    b=bmesh.new();b.from_mesh(me)
    assert all(e.is_contiguous and e.is_manifold for e in b.edges)
    assert b.calc_volume(signed=True)>0
    b.free()
    return dict(objet=NOM,aire_m2=round(limite.area,3),dalles=dalles,niveau_origine=7.708535)
