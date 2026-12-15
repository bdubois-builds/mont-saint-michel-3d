"""Avant-porte du Châtelet, dans le repère local de La Traversée (m).

La coupe du relevé Drones-Center distingue un premier arc très plat, une
arrière-voussure haute et le chemin de ronde. Les claveaux, la profondeur des
joints et les reprises en pied sont interprétés. Voir mesure_avantporte.py.
Aucun objet ni matériau existant n’est modifié. Le dessin des pierres est
indépendant des catalogues photographiques.
"""
from math import sqrt, asin, sin, cos
import random

CENTRE = 49.85
NU = 34.485
PENTE = -.012
OUVERTURE = 3.35
SOMMET = 53.805
FLECHE = .502
ARRIERE = 55.675
MUR = 'Avant-porte • courtine et passage'
PIERRES = 'Avant-porte • claveaux et piédroits'
SOMMETS = 'Avant-porte • assises du parapet'
CRENEAUX = ((45.22,45.55), (47.09,47.67), (49.02,49.56), (51.02,51.62))

def profil(fleche):
    rayon = ((OUVERTURE/2)**2 + fleche**2) / (2*fleche)
    return rayon, asin(OUVERTURE / (2*rayon))

def point(x, retrait, z):
    # Axe de la face mesuré dans le repère projet. Les retraits positifs
    # partent de la face de l’arc vers l'intérieur de la barbacane.
    return x, NU + PENTE*(x-CENTRE) - retrait, z

def arc(sommet, fleche, t, deport=0):
    r, angle = profil(fleche)
    return (CENTRE + (r+deport)*sin(t*angle),
            sommet - r + (r+deport)*cos(t*angle))

class Taille:
    def __init__(self):
        self.v, self.f, self.mat, self.debut = [], [], [], []

    def prisme(self, pol, bas, haut, m=0, vertical=False):
        """Extruder un profil simple en x/z ou, pour les assises, en plan."""
        assert haut>bas
        aire=sum(x*y1-x1*y for (x,y),(x1,y1) in zip(pol,pol[1:]+pol[:1]))
        # x/retrait est un plan indirect car les profondeurs croissent
        # vers le sud. Dans x/z, le produit vectoriel pointe vers le sud.
        if (aire>0) == vertical:
            pol=pol[::-1]
        i,n=len(self.v),len(pol)
        self.debut.append(i)
        for h in (bas,haut):
            for x,y in pol:
                self.v.append(point(x,y,h) if vertical else point(x,h,y))
        self.f.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
        for j in range(n):
            k=(j+1)%n
            self.f.append((i+j,i+k,i+k+n,i+j+n))
        self.mat.extend([m]*(n+2))

    def bloc(self,x0,x1,y0,y1,z0,z1,m=0):
        self.prisme([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)

def dessin():
    corps,pierres,dalles = Taille(),Taille(),Taille()
    rng=random.Random(3449)
    a,b=CENTRE-OUVERTURE/2,CENTRE+OUVERTURE/2
    l,r=44.49,52.965
    # Deux arcs sous la même courtine. Le second, plus haut, se lit au retour.
    # Les trois grands créneaux et le plus étroit côté église ont des joues
    # légèrement ébrasées. Les dalles de couronnement sont posées séparément.
    merlons=[]
    x=l
    for u,v in CRENEAUX:
        merlons.append((x,u))
        x=v
    merlons.append((x,r))
    for arriere in (False,True):
        sommet,fleche=(ARRIERE,.605) if arriere else (SOMMET,FLECHE)
        pol=[(l,52.95),(a,52.95)]
        pol.extend(arc(sommet,fleche,j/24) for j in range(-24,25))
        pol.extend([(b,53.015),(r,53.015)])
        if arriere:
            # Petit retrait des tableaux du revers pour éviter les faces
            # exactement superposées aux jonctions des deux voussures.
            pol[0:2]=[(l+.006,52.957),(a-.009,52.957)]
            pol[-2:]=[(b+.009,53.024),(r-.006,53.024)]
            pol.extend([(r-.006,56.443),(l+.006,56.443)])
            corps.prisme(pol,.264,1.005)
        else:
            pol.append((r,57.842))
            for u,v in reversed(CRENEAUX):
                pol.extend([(v,57.842),(v-.013,57.43),(u+.013,57.43),(u,57.842)])
            pol.append((l,57.842))
            corps.prisme(pol,0.,.268)
    # Doublage du parapet en arrière du nu de la courtine.
    corps.bloc(l+.005,r-.005,.26,.51,56.421,57.425)
    for u,v in merlons:
        corps.bloc(u+.004,v-.004,.261,.508,57.412,57.836)
        n=max(1,round((v-u)/.70))
        for j in range(n):
            x0=u+(v-u)*j/n
            x1=u+(v-u)*(j+1)/n
            dalles.bloc(x0+.001,x1-.001,-.021,.535,57.829,
                         57.934+(x0-CENTRE)*.006+rng.uniform(-.004,.004),1)
    for u,v in CRENEAUX:
        dalles.bloc(u+.005,v-.005,-.012,.521,57.418,57.492,1)
    # Les rampes de service reviennent derrière les joues. Les retours
    # suivent les limites latérales de la grille de visite d'origine. Les
    # débords de la maçonnerie n'apparaissent qu'au-dessus de 2 m.
    # Paillasse pleine derrière les deux retours.
    corps.prisme([(l+.01,-.005),(46.05,-.005),(46.42,.60),
                  (46.78,.61),(47.42,.095),(47.47,-.005),(a-.002,-.005),
                  (a-.002,1.025),(l+.01,1.025)],49.67,52.98,0,True)
    corps.prisme([(b-.025,-.032),(r-.012,-.10),(r-.012,.978),
                  (52.84,.978),(52.31,.116),(51.665,.117),
                  (51.81,.98),(b-.025,.98)],49.33,53.048,0,True)
    # Ébrasement sous la courtine, du côté de la desserte occidentale.
    # Biseaux interprétés entre le nu de l’ouvrage et la voie en contrebas.
    corps.prisme([(45.985,52.34),(46.10,52.34),(46.26,52.55),
                  (46.46,52.63),(46.72,52.662),(46.98,52.635),
                  (47.21,52.555),(47.398,52.36),(47.50,52.36),
                  (47.50,53.024),(45.985,53.024)],-.002,.507)
    # Blocage inférieur de la pile orientale, visible depuis la voie basse.
    corps.prisme([(52.62,-.055),(52.963,-.10),(52.963,.465),(52.88,.465)],
                  43.78,49.41,0,True)
    # Tête du retour oriental, biseau vers la montée. La joue de la rampe
    # est légèrement à l’extérieur du tableau et remonte vers la porte.
    i=len(corps.v)
    corps.bloc(51.69,52.33,-.99,.018,49.18,53.33)
    for k in range(i,len(corps.v)):
        x,y,z=corps.v[k]
        if z>53:
            corps.v[k]=(x,y,z-.77*max(0,y-34.46))
    i=len(corps.v)
    corps.bloc(47.785,48.075,-1.011,.045,49.32,52.67)
    for k in range(i,len(corps.v)):
        x,y,z=corps.v[k]
        if z>52:
            corps.v[k]=(x,y,z-.95*(y-34.51))
    # Arc appareillé. Les extrémités de chaque bloc sont radiales et le
    # joint de 5 à 7 mm laisse voir le mortier de l'arc continu en retrait.
    n=17
    for j in range(n):
        d=-1+2*j/n+.0017
        e=-1+2*(j+1)/n-.0017
        relief=.240 if j==n//2 else rng.uniform(.208,.221)
        q=[arc(SOMMET,FLECHE,t,-.016) for t in [d,(d+e)/2,e]]
        q.extend(arc(SOMMET,FLECHE,t,relief) for t in [e,(d+e)/2,d])
        pierres.prisme(q,rng.uniform(-.039,-.023),.256,1)
    for j in range(15):
        u=-1+2*j/15+.0017
        v=-1+2*(j+1)/15-.0017
        q=[arc(ARRIERE,.605,k,-.01) for k in (u,(u+v)/2,v)]
        q.extend(arc(ARRIERE,.605,k,.212) for k in (v,(u+v)/2,u))
        pierres.prisme(q,.274,rng.uniform(1.016,1.025),1)
    for cote,x in [(-1,a),(1,b)]:
        for j in range(10):
            z=50.266+j*.303
            gros=.268 if j%2 else .347
            u,v=sorted((x-.035*cote,x+gros*cote))
            if cote==1:
                # Les carreaux de l’angle ne touchent pas la rampe latérale.
                pierres.bloc(u,v,-.064,.038,z+.003,z+.299,1)
            else:
                pierres.bloc(u,v,-.041,.105,z+.003,z+.299,1)
    return {MUR:corps,PIERRES:pierres,SOMMETS:dalles}

def materiau(source, nom, ton):
    """Garder les cartes de relief et de rugosité, patine locale plus froide."""
    import bpy
    m=bpy.data.materials[source].copy()
    m.name=nom
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    s=bs.inputs['Base Color']
    amont=s.links[0].from_socket
    op=t.nodes.new('ShaderNodeMixRGB')
    op.label='Granit de la porte, ombre et lichen'
    op.location=(bs.location.x-228,bs.location.y+210)
    op.blend_type='MULTIPLY'
    op.inputs[0].default_value=1.
    op.inputs[2].default_value=(*ton,1.)
    t.links.new(amont,op.inputs[1])
    t.links.new(op.outputs[0],s)
    for n in t.nodes:
        if n.label=='Lichen clair' and n.type=='MAP_RANGE':
            n.inputs[1].default_value=.573
            n.inputs[2].default_value=.624
        if n.label=='Lichen ocre' and n.type=='MAP_RANGE':
            n.inputs[4].default_value=.23
    return m

def appliquer():
    import bpy
    from mathutils import Vector
    ouvrage=dessin()
    if any(k in bpy.data.objects for k in ouvrage):
        raise ValueError("Avant-porte déjà présente")
    mats=[materiau('Village  •  Moellons et joints de sable','Avant-porte • granit sous la pluie',(.78,.84,.92)),
          materiau('Village  •  Pierre taillée','Avant-porte • taille des claveaux',(.85,.90,.98))]
    groupe=bpy.data.collections.new('Barbacane • avant-porte')
    bpy.context.scene.collection.children.link(groupe)
    bilan={}
    for nom,g in ouvrage.items():
        m=bpy.data.meshes.new(nom)
        m.from_pydata(g.v,[],g.f)
        m.update()
        assert not m.validate(),nom
        for mat in mats:
            m.materials.append(mat)
        uvs=m.uv_layers.new(name='UVMap')
        # Projection métrique sur chaque face, en préservant le fil
        # horizontal des assises sur l’ensemble du mur.
        for f,ind in zip(m.polygons,g.mat):
            f.material_index=ind
            n=f.normal
            u=Vector((1,0,0)) if abs(n.z)>.99 else Vector((0,0,1)).cross(n).normalized()
            v=n.cross(u).normalized()
            for i in f.loop_indices:
                p=m.vertices[m.loops[i].vertex_index].co
                uvs.data[i].uv=(p.dot(u),p.dot(v))
        o=bpy.data.objects.new(nom,m)
        o['msm_source']='Drones-Center, 2022 • CMN. Photographies AlSepPhoenix, Prolineserver et Tanya Dedyukhina. Voir le carnet, p. 9 et 10.'
        groupe.objects.link(o)
        m.calc_loop_triangles()
        bilan[nom]={'volumes':len(g.debut),'triangles':len(m.loop_triangles)}
    return dict(objets=list(bilan),geometrie=bilan,ouverture_m=OUVERTURE,
                axe_m=[CENTRE,NU],clef_intrados_m=SOMMET-.016,
                arriere_voussure_m=ARRIERE-.01,creneaux=len(CRENEAUX),
                claveaux_face=17,claveaux_revers=15)
