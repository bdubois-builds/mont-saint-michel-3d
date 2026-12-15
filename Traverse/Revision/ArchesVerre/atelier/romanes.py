"""Nef romane. Reprises amovibles en mètres, repères locaux des travées d'origine."""
from math import pi, sin, cos
from random import Random
import bmesh
import bpy
from mathutils import Vector

TRAVEE = 'Tripartition • arcade, tribune et fenêtre haute'
DOUBLEAU = 'Doubleau • bas-côté'
NOM = 'Nef romane • parements des arcs'
PIERRE, CHAUX, CLAIR, OMBRE, OCRE = range(5)


def nuance(source, nom, facteur):
    """Conserver le grain, la patine et les normales du granite de la nef."""
    m = source.copy()
    m.name = 'Nef romane • '+nom
    arbre = m.node_tree
    bs = next(n for n in arbre.nodes if n.type=='BSDF_PRINCIPLED')
    couleur = bs.inputs['Base Color']
    pigment = arbre.nodes.new('ShaderNodeMixRGB')
    pigment.location = bs.location.x-265,bs.location.y+272
    pigment.label = nom
    pigment.blend_type = 'MULTIPLY'
    pigment.inputs[0].default_value = 1.
    pigment.inputs[2].default_value = (*facteur,1.)
    arbre.links.new(couleur.links[0].from_socket,pigment.inputs[1])
    arbre.links.new(pigment.outputs[0],couleur)
    m.diffuse_color = (*[a*b for a,b in zip(source.diffuse_color,facteur)],1.)
    return m


class Taille:
    def __init__(self, graine):
        self.p,self.f,self.mat,self.tons = [],[],[],[]
        self.alea = Random(graine)
        self.blocs = 0

    def volume(self, sections, k):
        """Plans de coupe successifs d'une pierre ou d'un lit de mortier."""
        base = len(self.p)
        n = len(sections[0])
        ton = self.alea.uniform(.08,.94)
        self.blocs += 1
        for section in sections:
            self.p.extend(section)
            self.tons.extend([ton]*n)
        self.f.append(tuple(range(base+n-1,base-1,-1)))
        for i in range(len(sections)-1):
            for j in range(n):
                a,b = base+j,base+(j+1)%n
                self.f.append((a,b,b+n,a+n))
            base += n
        self.f.append(tuple(range(base,base+n)))
        self.mat.extend([k]*((len(sections)-1)*n+2))

    def lit(self, x, X, profil, k):
        self.volume([[(u,y,z) for y,z in profil] for u in (x,X)],k)

    def clef(self, x, z, r, h, profil, a, b, k, pas=3):
        self.volume([[(x+(r+u)*cos(t),y,z+(h+u)*sin(t)) for u,y in profil]
                     for t in (a+(b-a)*i/pas for i in range(pas+1))],k)

    def rouleau(self, x, z, r, h, profil, n, k, joint=.012, retour=False):
        for i in range(n):
            a,b = (i*pi/n)+joint/(2*r), ((i+1)*pi/n)-joint/(2*r)
            mat = OCRE if self.alea.random()<.097 else k
            dy = self.alea.uniform(-.002,.002)
            p = [(v,-(y+dy) if retour else y+dy) for v,y in profil]
            self.clef(x,z,r,h,p,a,b,mat,3)

    def intrados(self,r,h,y,Y,n):
        """Deux rangs de claveaux et joints contrariés sur un lit de chaux continu."""
        pas = pi/n
        joint = .009/r
        milieu = (y+Y)/2
        p = [(-.011,y),(-.011,Y),(.029,Y),(.029,y)]
        self.clef(0,4.75,r,h,p,0,pi,CHAUX,3*n)
        for j,(a,b) in enumerate(((y+.004,milieu-.009),(milieu+.009,Y-.004))):
            # Demi-pierre aux retombées du rang décalé.
            bornes = [0]+[(i+.5*j)*pas for i in range(1-j,n)]+[pi]
            for u,v in zip(bornes,bornes[1:]):
                d = self.alea.uniform(.014,.017)
                profil = [(.015,a),(-d+.003,a),(-d,a+.004),(-d,b-.004),
                          (-d+.003,b),(.015,b)]
                self.clef(0,4.75,r,h,profil,u+joint,v-joint,
                          OCRE if self.alea.random()<.18 else OMBRE,3)

    def grandes_arcades(self):
        self.intrados(1.999,1.933,4.630,5.375,25)
        # Deux files concentriques en retrait, arête abattue sur chaque rouleau.
        self.rouleau(0,4.75,1.999,1.933,
            [(0,4.691),(0,4.626),(.008,4.611),(.235,4.611),(.248,4.624),(.248,4.691)],25,PIERRE,.016)
        self.rouleau(0,4.75,2.248,2.187,
            [(0,4.441),(0,4.383),(.009,4.376),(.273,4.376),(.295,4.393),(.295,4.441)],33,PIERRE,.014)
        # À la naissance des arcs, le tailloir doit porter les deux retombées.
        for s in (-1,1):
            a,b = sorted((s*2.009,s*2.546))
            self.lit(a,b,[(4.329,4.753),(5.679,4.753),(5.679,4.658),
                          (5.58,4.595),(4.421,4.595),(4.345,4.672)],CLAIR)

    def galerie(self):
        # Le bandeau inférieur présente un tore, le supérieur un listel à doucine.
        for z,profil in [(7.952,[(4.391,-.111),(4.284,-.102),(4.258,-.078),
                (4.238,-.047),(4.228,-.007),(4.232,.027),(4.251,.063),
                (4.277,.081),(4.393,.081)]),
                (11.269,[(4.401,-.103),(4.327,-.103),(4.299,-.094),(4.291,-.080),
                (4.257,-.071),(4.235,-.045),(4.234,-.025),(4.256,-.011),
                (4.217,.007),(4.217,.044),(4.406,.044)])]:
            for j in range(8):
                u = -2.609+j*.65225
                self.lit(u+.002,u+.65025,[(y,z+v) for y,v in profil],PIERRE)
        # Le remplissage en losanges de la coupe 24 est circonscrit par
        # l'intrados du rouleau et les deux petits cintres de la tribune.
        for x in (-1.197,1.197):
            self.rouleau(x,9.756,.922,.922,
                [(0,4.448),(0,4.374),(.028,4.361),(.123,4.361),(.163,4.338),
                 (.188,4.336),(.204,4.355),(.223,4.384),(.223,4.448)],13,PIERRE,.011)
            for s in (-1,1):
                self.rouleau(x+s*.436,9.756,.213,.288,
                    [(0,4.596),(0,4.522),(.015,4.508),(.121,4.508),(.144,4.521),(.144,4.596)],
                    9,PIERRE,.008)
            for i in range(-7,8):
                for j in range(2,7):
                    if (i+j)%2:
                        continue
                    u,h = i*.107,j*.108
                    contour = [(u-.101,h),(u,h-.102),(u+.101,h),(u,h+.102)]
                    if any(a*a+b*b>.751**2 or (abs(a)-.436)**2/.364**2+b*b/.442**2<1
                           for a,b in contour):
                        continue
                    self.volume([[(x+u+(a-u)*k,y,9.756+h+(b-h)*k) for a,b in contour]
                                 for k,y in ((1,4.578),(1,4.528),(.77,4.506))],PIERRE)
        # Tailloir commun aux deux demi-colonnes centrales, sans faces doublées.
        for x,w in ((-2.249,.204),(0,.349),(2.249,.204)):
            self.lit(x-w,x+w,[(4.163,9.76),(4.495,9.76),(4.495,9.586),
                         (4.218,9.586),(4.203,9.649),(4.163,9.683)],CLAIR)

    def haut(self):
        # Les arcs de décharge s'arrêtaient à 13,17 m sans piédroits.
        # Raccorder chaque extrémité à la pile et au bandeau haut.
        for s in (-1,1):
            a,b = sorted((s*2.404,s*2.704))
            self.lit(a+.004,b-.004,[(4.221,11.31),(4.472,11.31),(4.472,13.17),(4.221,13.17)],CHAUX)
            for i in range(6):
                z = 11.324+i*.279
                self.lit(a,b,[(4.20,z+.006),(4.46,z+.006),(4.46,z+.272),(4.20,z+.272)],PIERRE)
            self.lit(a-.044,b+.044,[(4.157,13.174),(4.502,13.174),(4.502,12.987),
                     (4.229,12.987),(4.214,13.021),(4.171,13.071),(4.157,13.084)],PIERRE)
        # Le vide de l'archivolte est plus grand que celui du vitrage.
        self.rouleau(0,14.791,.864,.864,
            [(0,4.407),(0,4.334),(.018,4.317),(.038,4.311),(.063,4.295),
             (.084,4.296),(.108,4.313),(.132,4.348),(.132,4.407)],13,PIERRE,.009)

    def transversal(self):
        self.intrados(1.591,2.146,-.258,.258,23)
        for retour in (False,True):
            self.rouleau(0,4.75,1.591,2.146,
                [(0,-.199),(0,-.264),(.009,-.274),(.294,-.274),(.312,-.261),(.312,-.199)],
                23,OMBRE,.018,retour)
        for s in (-1,1):
            a,b = sorted((s*1.545,s*1.943))
            self.lit(a,b,[(-.295,4.752),(.295,4.752),(.295,4.664),(.235,4.593),
                          (-.235,4.593),(-.295,4.664)],PIERRE)

    def maillage(self,nom,mats):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.p,[],self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mat)
        me.attributes.new('Patine','FLOAT','POINT').data.foreach_set('value',self.tons)
        if me.validate():
            raise ValueError('Géométrie invalide dans '+nom)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if any(not e.is_manifold for e in bm.edges):
            raise ValueError('Bloc ouvert dans '+nom)
        bm.to_mesh(me)
        bm.free()
        me.update()
        # Les matériaux d'origine sont procéduraux. UV métriques pour les retouches.
        uv = me.uv_layers.new(name='Appareil du granite')
        for f in me.polygons:
            n = f.normal
            u = n.cross(Vector((0,0,1)))
            u = u.normalized() if u.length>.001 else Vector((1,0,0))
            v = u.cross(n)
            for i in f.loop_indices:
                co = me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv = (u.dot(co),v.dot(co))
        me.shade_smooth()
        me.set_sharp_from_angle(angle=.53)
        me.update()
        return me


def appliquer():
    scene = bpy.context.scene
    if scene.objects.get(NOM):
        return {}
    groupes = [[o for o in scene.objects if o.type=='MESH' and o.name.startswith(n)]
               for n in (TRAVEE,DOUBLEAU)]
    if [len(g) for g in groupes]!=[8,8]:
        raise ValueError('Vérifier les quatre travées de chaque côté de la nef')
    mat = groupes[0][0].data.materials
    mats = (mat[0],mat[1],mat[3],nuance(mat[0],'intrados gris',(.76,.711,.69)),
            nuance(mat[0],'inclusions ferrugineuses',(.957,.647,.535)))
    resultat = {}
    for i,ensemble in enumerate(groupes):
        dessin = Taille(1877+i)
        if i:
            dessin.transversal()
            nom = 'Nef romane • doubleaux des collatéraux'
        else:
            dessin.grandes_arcades()
            dessin.galerie()
            dessin.haut()
            nom = NOM
        me = dessin.maillage(nom,mats)
        for o in sorted(ensemble,key=lambda x:x.name):
            ob = bpy.data.objects.new(nom,me)
            o.users_collection[0].objects.link(ob)
            ob.matrix_world = o.matrix_world.copy()
            ob['support'] = o.name
        resultat[nom] = dict(instances=len(ensemble),faces_par_instance=len(me.polygons),
                             volumes_par_instance=dessin.blocs)
    return resultat
