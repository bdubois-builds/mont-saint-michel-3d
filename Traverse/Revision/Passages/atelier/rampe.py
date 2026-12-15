"""Main courante du Grand Degré extérieur, sur la rive ouest de la visite.

L'option de dégager l'axe de circulation est celle du modèle de départ.
Le tracé est ajusté sur les redans et les volées du modèle. Les ferrures
et le profil des retours sont interprétés. Le tracé médian visible sur
certaines photos du monument ne convient pas à la caméra du film.
"""
from math import pi, cos, sin
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy

AVANT='Main courante   ·   Grand Degré extérieur, contre le mur oue'
MURS=['Murets, terrasses et garde-corps','Pavés et marches • réseau public']
NOM='Montée • fers du Châtelet'
X=V((1,0,0))
Z=V((0,0,1))
# Axes des volées et paliers, en mètres. Les points de changement de pente
# et les décrochements du mur ne coïncident pas. Garder les accès latéraux.
LIGNES=[
    ([(48.792,60.86,40.812),(48.665,54.98,43.545),
      (48.595,54.35,43.661),(48.58,53.435,43.784),
      (48.494,49.325,45.84),(48.921,48.61,46.195),
      (48.919,47.635,46.683),(48.906,46.706,46.874),
      (48.558,46.17,46.973),(48.551,45.93,47.022),
      (48.503,43.88,48.093)],
     [60.43,59.,57.6,56.2,55.23,54.04,52.62,51.23,49.68,48.31,47.04,45.837,44.33]),
    ([(48.466,42.32,48.444),(48.402,38.63,50.348),(48.37,38.04,50.443)],
     [41.89,40.69,39.55,38.454]),
]

def arrondir(points,r):
    """Congé tangent aux deux segments. La section circulaire suit la courbe."""
    interpolation=[points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        u,v=a-b,c-b
        l=min(r,u.length*.45,v.length*.45)
        i=b+u.normalized()*l
        j=b+v.normalized()*l
        for k in range(11):
            t=k/10
            interpolation.append(i*(1-t)**2+2*t*(1-t)*b+j*t*t)
    interpolation.append(points[-1])
    return interpolation

class Fers:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.lisse=[]
        self.pieces=[]

    def tube(self,points,rayons,n=12):
        if isinstance(rayons,float):rayons=[rayons]*len(points)
        assert len(points)==len(rayons)
        start=len(self.v)
        self.pieces.append(len(self.f))
        self.f.append(tuple(range(start+n-1,start-1,-1)))
        self.lisse.append(False)
        axes=[(b-a).normalized()for a,b in zip(points,points[1:])]
        u=axes[0].orthogonal().normalized()
        for j,(p,r) in enumerate(zip(points,rayons)):
            t=axes[0] if j==0 else axes[-1] if j==len(points)-1 else (axes[j-1]+axes[j]).normalized()
            u=(u-u.dot(t)*t).normalized()
            v=t.cross(u)
            for k in range(n):
                theta=k*2*pi/n
                self.v.append(p+r*(cos(theta)*u+sin(theta)*v))
            if j:
                for k in range(n):
                    a,b=start+k,start+(k+1)%n
                    self.f.append((a,b,b+n,a+n))
                    self.lisse.append(True)
                start+=n
        self.f.append(tuple(range(start,start+n)))
        self.lisse.append(False)

    def fixation(self,p,axe,platine=.040):
        # Platine biseautée et deux têtes rivées sur le nu du mur.
        u=axe.normalized()
        self.tube([p+t*u for t in (-.014,.006,.009,.012)],[platine,platine,platine-.002,platine-.005],16)
        v=Z.cross(u).normalized()
        for signe in (-1,1):
            c=p+v*signe*(platine-.012)
            self.tube([c+t*u for t in (.009,.016,.019)],[.0058,.0058,.003],8)

    def patte(self,q,sonde):
        p=q-Z*.096
        mur,normal=sonde(p)
        assert .059 < p.x-mur.x < .18,(p,mur)
        self.fixation(mur,normal)
        self.tube(arrondir([mur-X*.009,p,q-Z*.009],.042),.0095)
        self.tube([q-Z*t for t in (.037,.034,.016,.012)],[.011,.015,.015,.013])

    def objet(self,nom,mat,coll):
        m=bpy.data.meshes.new(nom)
        m.from_pydata(self.v,[],self.f)
        m.polygons.foreach_set('use_smooth',self.lisse)
        m.materials.append(mat)
        m.update()
        assert not m.validate()
        o=bpy.data.objects.new(nom,m)
        coll.objects.link(o)
        return o

def appui(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    arbres=[BVHTree.FromObject(scene.objects[k],dg)for k in MURS]
    def mur(a):
        hits=[t.ray_cast(a+X*.26,-X,.65) for t in arbres]
        p,n,_,_=min((h for h in hits if h[0]is not None),key=lambda h:h[3])
        if n.x<0:n=-n
        assert n.x>.79,(a,p,n)
        return p,n
    return mur,arbres

def sur_axe(pts,y):
    a,b=next((a,b)for a,b in zip(pts,pts[1:])if b.y<=y<=a.y)
    return a.lerp(b,(a.y-y)/(a.y-b.y))

def largeur(pts,arbres,rayon):
    # Sur la lisse seule, hors retours et scellements au contact de la pierre.
    ecarts=[]
    for a,b in zip(pts,pts[1:]):
        n=max(1,round((b-a).length/.015))
        for i in range(n):
            q=a.lerp(b,i/n)
            distance=min(t.find_nearest(q)[3]for t in arbres)
            ecarts.append(distance-rayon)
    assert min(ecarts)>.01,min(ecarts)
    return dict(sondes=len(ecarts),jeu_min_m=min(ecarts),jeu_max_m=max(ecarts))


def enfouissement(avant,arbres):
    """Échantillonner l’axe des 13 anciens tubes, indépendamment des attaches."""
    sommets=avant.data.vertices
    total=0.
    hors=0.
    profondeur=0.
    for j in range(192,400,16):
        a,b=[sum((sommets[i].co for i in range(k,k+8)),V())/8 for k in (j,j+8)]
        n=max(2,round((b-a).length/.005))
        for k in range(n):
            p=a.lerp(b,(k+.5)/n)
            d=[t.ray_cast(p+X*.42,-X,.72)[0]for t in arbres]
            dx=max((q.x-p.x for q in d if q is not None),default=-1.)
            total+=(b-a).length/n
            if dx>0:
                hors+=(b-a).length/n
                profondeur=max(profondeur,dx)
    return dict(longueur_m=total,axe_masque_depuis_escalier_m=hors,retrait_max_m=profondeur)

def controler(o,pieces,arbres):
    """Tester chaque volume et ses jonctions avec les autres pièces."""
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bm.faces.index_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(f.calc_area()>1.e-8 for f in bm.faces)
    indices=[j for j,(a,b) in enumerate(zip(pieces,pieces[1:]+[len(bm.faces)]))for _ in range(b-a)]
    t=BVHTree.FromBMesh(bm)
    connexions=set()
    for i,j in t.overlap(t):
        if i>=j:continue
        a,b=indices[i],indices[j]
        if a!=b:connexions.add((a,b))
        else:assert set(bm.faces[i].verts).intersection(bm.faces[j].verts)
    # La lisse est posée après les deux premières platines et quatre rivets.
    lisse=6
    massif={lisse}
    while True:
        joint=massif|{i for i,j in connexions if j in massif}|{j for i,j in connexions if i in massif}
        if joint==massif:break
        massif=joint
    assert len(massif)==len(pieces)
    contacts=[bm.faces[i].calc_center_median().y for arbre in arbres
              for i,_ in t.overlap(arbre) if indices[i]==lisse]
    assert contacts and max(contacts)-min(contacts)>3.
    assert all(min(abs(y-min(contacts)),abs(y-max(contacts)))<.07 for y in contacts)
    bm.free()
    return dict(pieces_liees=len(massif),contact_lisse_aux_deux_retours=True)

def appliquer():
    scene=bpy.context.scene
    avant=scene.objects[AVANT]
    assert len(avant.data.vertices)==400 and NOM not in bpy.data.collections
    g=bpy.data.collections.new(NOM)
    scene.collection.children.link(g)
    g.color_tag='COLOR_03'
    # Réemployer le fer noir de l’ouvrage. L’ancienne lisse reste éditable.
    mat=avant.data.materials[0]
    sonde,arbres=appui(scene)
    bilan=dict(objets=[],depose=avant.name,volees=[],ancien_trace=enfouissement(avant,arbres))
    for j,(points,scellements) in enumerate(LIGNES):
        metal=Fers()
        pts=[V(v)for v in points]
        radius=.022
        ligne=arrondir(pts,.084)
        infos=largeur(ligne,arbres,radius)
        extremites=[]
        for p in (pts[0],pts[-1]):
            contact,axe=sonde(p)
            extremites.append(contact-X*.025)
            metal.fixation(contact,axe,.046)
        courbe=arrondir([extremites[0]]+pts+[extremites[1]],.084)
        metal.tube(courbe,radius,16)
        for y in scellements:
            metal.patte(sur_axe(courbe,y),sonde)
        longueur=sum((b-a).length for a,b in zip(courbe,courbe[1:]))
        o=metal.objet('Montée • main courante '+('du ressaut'if j==0 else 'du palier haut'),mat,g)
        o['Scellements']=len(scellements)+2
        o['Longueur (m)']=longueur
        bilan['objets'].append(o.name)
        infos.update(longueur_m=longueur,pattes=len(scellements),retours=2,volumes=len(metal.pieces),faces=len(metal.f))
        infos.update(controler(o,metal.pieces,arbres))
        bilan['volees'].append(infos)
    avant.hide_viewport=True
    avant.hide_render=True
    bpy.context.view_layer.update()
    return bilan
