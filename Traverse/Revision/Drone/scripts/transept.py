"""Transept nord, du toit de la galerie au jour du comble.

Cotes du maître Traverse-150-lancette, repère de Construction/repere.py en
mètres NGF. Les centres des sept baies sont ceux des vitrages en place.
"""
from math import acos, atan2, cos, pi, sin
from random import Random

import bpy
from mathutils import Vector

NOM = 'Transept nord • remplage, boudins et descentes'
PAREMENT = 'Transept nord • parement et porte du chemin de ronde'
BRAS = 'Bras nord • quatre lancettes et trois oculi'
TOITS = 'Bras du transept • couvertures, balustrades et pignons'
ANGLE = atan2(.102, .994) + .162
C, S = cos(ANGLE), sin(ANGLE)
AXE = -6.549997


def monde(x, y, z):
    return (C*(x+13.43)-S*(y-29.4)-14, S*(x+13.43)+C*(y-29.4)+26.96, z)


def nord(p):
    return (p.y-26.96)*C-(p.x+14)*S+29.4


def patine(mat, comble):
    """La texture PBR et les UV du maître restent en place sur les deux zones."""
    m = mat.copy()
    m.name = 'Bras nord • ' + ('pignon et lichens clairs' if comble else 'granite de la galerie')
    # Les colonies s'élargissent sur le pignon exposé. Le pigment clair des
    # taches du comble se rapproche du gris ivoire des photos 030 et 033.
    nodes = {n.label: n for n in m.node_tree.nodes}
    nodes['Colonies de lichens'].inputs['Scale'].default_value = 6.95 if comble else 9.7
    clair = nodes['Lichen clair'].inputs
    clair['From Min'].default_value = .566 if comble else .587
    clair['From Max'].default_value = .589 if comble else .621
    clair['To Max'].default_value = .84 if comble else .69
    nodes['Éclaircies'].inputs[2].default_value = (.55, .56, .515, 1.)
    nodes['Ocres'].inputs[2].default_value = (.31, .222, .068, 1.)
    nodes['Humidité du parement'].inputs[0].default_value = .77 if comble else .86
    return m


class Remplage:
    """Profilés à bouts fermés. Chaque pierre du remplage a deux lits de pose."""
    def __init__(self):
        self.verts, self.faces, self.indices = [], [], []
        self.rand = Random(1203)
        self.pierres = 0

    def bloc(self, sections, mat):
        n = len(sections[0])
        p, q, r = (Vector(v) for v in sections[0][:3])
        inverse = (q-p).cross(r-p).dot(Vector(sections[1][0])-p) < 0.

        def face(ids):
            self.faces.append(ids[::-1] if inverse else ids)
            self.indices.append(mat)

        for k, coupe in enumerate(sections):
            a = len(self.verts)
            self.verts.extend(monde(*v) for v in coupe)
            if k == 0:
                face(list(range(a, a+n))[::-1])
            else:
                for i in range(n):
                    u, v = a+i, a+(i+1)%n
                    face([u-n, v-n, v, u])
        face(list(range(a, a+n)))
        if mat < 3:
            self.pierres += 1

    def parallelepipede(self, x, X, y, Y, z, Z, mat):
        self.bloc([[(x,y,h),(X,y,h),(X,Y,h),(x,Y,h)] for h in (z,Z)], mat)

    def moulure(self, ligne, profil, mat, subdivisions=1):
        self.bloc([[ligne(i/subdivisions, a, y) for a, y in profil]
                   for i in range(subdivisions+1)], mat)

    def taille(self):
        return self.rand.choice((0,1,1,1,1,1,2))

    def chanfrein(self, largeur):
        # Joints en retrait sur le fond plein du remplage à y=19,89–19,93.
        y = 19.949+self.rand.uniform(-.002,.002)
        return [(.039,19.863), (largeur,19.863), (largeur,y-.013),
                (largeur-.012,y), (.078,y), (.039,y-.05)]

    def oculus(self, x, z, rayon, nb):
        for i in range(nb):
            def anneau(t, a, y):
                angle = 2*pi*(i+t)/nb + (.5-t)*.006/rayon
                return x+(rayon+a)*cos(angle), y, z+(rayon+a)*sin(angle)
            self.moulure(anneau, self.chanfrein(.111), self.taille(), 4)

    def lancette(self, x):
        # Ogive à deux centres. Le lit des deux dernières pierres est vertical
        # à la clef. Le départ des piédroits reste au-dessus de l'appui incliné.
        w, h = .706, 1.048
        r = (h*h+w*w)/(2*w)
        for sens in (-1,1):
            for j in range(15):
                def jambage(t, a, y):
                    return x+sens*(w+a), y, 87.311+(j+t)*5.004/15+(.5-t)*.006
                self.moulure(jambage, self.chanfrein(.120), self.taille())
            for j in range(6):
                def ogive(t, a, y):
                    angle = acos((r-w)/(r+a))*(j+t)/6+(.5-t)*.006/r
                    return x+sens*((r+a)*cos(angle)-r+w), y, 92.315+(r+a)*sin(angle)
                self.moulure(ogive, self.chanfrein(.120), self.taille(), 4)

    def rouleaux(self):
        # Cannelures entre les deux boudins du grand arc. Les lits suivent
        # ceux des claveaux de bras_nord.py et s'engagent dans les ressauts.
        for rayon, y, nb in ((3.993,20.059,48),(4.126,20.124,53)):
            profil = [(rayon-.049,y-.053),(rayon+.049,y-.053)]
            profil += [(rayon+.049*cos(i*pi/8),y+.059*sin(i*pi/8)) for i in range(9)]
            for i in range(nb):
                def arc(t, r, Y):
                    theta = (i+t)*pi/nb+(.5-t)*.0012
                    return AXE+r*cos(theta), Y, 92+(r+.233)*sin(theta)
                self.moulure(arc, profil, self.taille(), 3)
            for sens in (-1,1):
                for i in range(15):
                    def fut(t, r, Y):
                        return AXE+sens*r, Y, 87.27+(i+t)*4.604/15+(.5-t)*.005
                    self.moulure(fut, profil, self.taille())

    def appuis(self):
        # Encadrement du jour de comble et ressaut central sous l'appui du
        # meneau. Le jour rectangulaire du maître reste dégagé.
        x = -7.458
        for a,b in ((x-.247,x-.138),(x+.138,x+.247)):
            for z in (97.817,98.12):
                self.parallelepipede(a,b,20.037,20.154,z,z+.298,1)
        for z in (97.708,98.423):
            self.parallelepipede(x-.29,x+.29,20.037,20.176,z,z+.106,2)
        for z,Z,w,y in ((86.21,86.34,.504,20.32), (86.33,86.74,.407,20.25),
                        (86.73,86.812,.439,20.29), (86.8,86.911,.48,20.326)):
            self.parallelepipede(AXE-w,AXE+w,19.9,y,z,Z,2)

    def pied(self):
        # Le front s'arrêtait à 84,54 m au-dessus du toit (83,7 à 84,3 m).
        # Retour des trois assises les plus basses jusqu'aux ardoises, en
        # décalant la semelle selon la pente de la couverture.
        for x,X,y,z,Z in [
            (-13.49,-11.79,20.046,84.,84.57), (-11.85,-10.89,20.14,83.89,84.48),
            (-10.98,-7.35,19.97,83.83,84.54),(-7.35,-4.56,19.97,83.65,84.54),
            (-4.56,-2.11,19.97,83.49,84.54),(-2.21,-1.25,20.14,83.39,84.48),
            (-1.34,-1.04,20.046,83.96,84.57),(-1.12,-.36,19.52,84.18,84.45)]:
            self.parallelepipede(x,X,19.17,y-.023,z,Z+.017,0)
            n = round((Z-z)/.295)
            for i in range(n):
                p = x
                while p < X:
                    q = p+self.rand.uniform(.44,.73)
                    if q > X-.25:
                        q = X
                    self.parallelepipede(p+.005,q-.005,y-.058,y+self.rand.uniform(-.004,.005),
                                         z+i*(Z-z)/n+.005,z+(i+1)*(Z-z)/n-.005,0)
                    p = q

    def pluvial(self, x, pied):
        # Les deux descentes de la photo 033, leurs colliers et boîtes à eau.
        y = 20.369

        def tube(z, Z, rayon, haut=None):
            self.bloc([[(x+r*cos(i*pi/8),y+r*sin(i*pi/8),h) for i in range(16)]
                       for r,h in ((rayon,z),(haut or rayon,Z))], 3)

        tube(pied+.02,93.14,.064)
        tube(pied,pied+.304,.083)
        tube(93.10,93.36,.072,.131)
        tube(93.345,93.407,.145)
        self.parallelepipede(x-.122,x+.122,19.958,y,93.31,93.392,3)
        for z in (85.32,87.22,89.25,91.23,93.02):
            tube(z,z+.051,.076)
            self.parallelepipede(x-.034,x+.034,19.976,y,z+.006,z+.045,3)


def appliquer():
    scene = bpy.context.scene
    if scene.objects.get(NOM):
        return {}
    bas, mur, toit = [scene.objects[n] for n in (PAREMENT, BRAS, TOITS)]
    zinc = bpy.data.materials['Pluvial • zinc oxydé']
    g = Remplage()
    for x in (-9.080497,-7.393497,-5.706497,-4.019497):
        g.lancette(x)
    g.oculus(AXE,95.041,1.010,24)
    for sens in (-1,1):
        g.oculus(AXE+sens*1.936,94.320,.659,18)
    g.rouleaux()
    g.appuis()
    g.pied()
    g.pluvial(-12.35,84.01)
    g.pluvial(-1.747,83.81)

    granit = bas.data.materials[0]
    humide = patine(granit,False)
    comble = patine(granit,True)
    cle = bas.data.materials[2]
    me = bpy.data.meshes.new(NOM)
    me.from_pydata(g.verts,[],g.faces)
    for mat in (humide,cle,comble,zinc):
        me.materials.append(mat)
    me.polygons.foreach_set('material_index',g.indices)
    if me.validate():
        raise ValueError('Remplage du bras nord non valide')
    me.update()
    uv = me.uv_layers.new(name='Taille en mètres')
    for f in me.polygons:
        u = f.normal.cross(Vector((0,0,1)))
        u = u.normalized() if u.length>.001 else Vector((C,S,0))
        v = u.cross(f.normal)
        a,b = me.materials[f.material_index].get('msm_motif_metres',(1.,1.))
        for j in f.loop_indices:
            p = me.vertices[me.loops[j].vertex_index].co
            uv.data[j].uv = (p.dot(u)/a,p.dot(v)/b)
    me.update()
    obj = bpy.data.objects.new(NOM,me)
    bas.users_collection[0].objects.link(obj)

    # Réserver le granite blond procédural au remplage extérieur. La sculpture
    # intérieure, les vitrages, les fers, le jour et les autres toits gardent
    # leurs matériaux d'origine. Les grandes faces du pignon ont déjà des UV.
    bas.data.materials[0] = humide
    comptes = []
    for ob, anciens, mat, limite in ((mur,(0,3),cle,19.846),
                                     (mur,(1,),bas.data.materials[1],19.846),
                                     (toit,(0,),comble,19.21)):
        mm = ob.data
        idx = len(mm.materials)
        points = [nord(ob.matrix_world @ v.co) > limite for v in mm.vertices]
        selection = [f for f in mm.polygons if f.material_index in anciens and
                     all(points[k] for k in f.vertices)]
        if not selection:
            raise ValueError('Parement introuvable sur '+ob.name)
        mm.materials.append(mat)
        for f in selection:
            f.material_index = idx
        mm.update()
        comptes.append(len(selection))
    return dict(objet=NOM, pierres=g.pierres, faces=len(me.polygons),
                sommets=len(me.vertices), remplage=comptes[0], joints=comptes[1], pignon=comptes[2],
                descentes=2, oculi=3, lancettes=4)
