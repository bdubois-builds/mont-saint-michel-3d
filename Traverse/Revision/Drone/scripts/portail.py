"""Collatéraux de la nef et pignon des anciennes infirmeries. Repère du projet en mètres."""
from math import atan2, cos, sin, pi, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Vector

# Repère de Construction/repere.py avec l'altitude NGF conservée.
ANGLE = atan2(.102, .994) + .162
C, S = cos(ANGLE), sin(ANGLE)
ORIGINE = np.array([-14 + 13.43*C + 29.4*S, 26.96 + 13.43*S - 29.4*C, 0])
ROT = np.array([[C, -S, 0], [S, C, 0], [0, 0, 1]])
PORTAIL = 'Portail sud de l’abbatiale • trumeau et archivoltes'
MASQUE = 'Nef • dégagement des trois baies'
SUD = 'Reprise • parement et glacis du collatéral sud'
PIGNON = 'Reprise • pignon cintré des anciennes infirmeries'
SCAN = ('Abbatiale', 'Tribunes et bâtiments monastiques')
FENETRES = (-26.7125, -20.9875)


def masque(objets):
    """Retrait réversible des faces du relief masquant les verres, sans réindexer le relevé."""
    g = bpy.data.node_groups.new(MASQUE, 'GeometryNodeTree')
    for sens in ('INPUT', 'OUTPUT'):
        g.interface.new_socket(name='Géométrie', in_out=sens, socket_type='NodeSocketGeometry')
    entree = g.nodes.new('NodeGroupInput')
    entree.location = (-410, 0)
    attr = g.nodes.new('GeometryNodeInputNamedAttribute')
    attr.location = (-410, -150)
    attr.data_type = 'BOOLEAN'
    attr.inputs['Name'].default_value = MASQUE
    retr = g.nodes.new('GeometryNodeDeleteGeometry')
    retr.location = (-130, 0)
    retr.domain = 'FACE'
    retr.mode = 'ALL'
    sortie = g.nodes.new('NodeGroupOutput')
    sortie.location = (160, 0)
    g.links.new(entree.outputs[0], retr.inputs['Geometry'])
    g.links.new(attr.outputs['Attribute'], retr.inputs['Selection'])
    g.links.new(retr.outputs[0], sortie.inputs[0])
    bilan = {}
    for nom in (*SCAN, PORTAIL):
        o = objets[nom]
        m = o.data
        mat = np.array(o.matrix_world)
        p = np.empty((len(m.polygons), 3), np.float32)
        m.polygons.foreach_get('center', p.ravel())
        x, y, z = ((p @ mat[:3,:3].T + mat[:3,3] - ORIGINE) @ ROT).T
        if nom in SCAN:
            # .007 est une baie du bas-côté nord, en retrait de la galerie.
            nord = ((x > -16.22) & (x < -14.32) & (y > 9.70) &
                    (y < 10.74) & (z > 83.20) & (z < 86.28))
            sud = ((x > -29.78) & (x < -19.35) & (y > -12.43) &
                   (y < -9.65) & (z > 81.60) & (z < 88.56))
            # Lambeau en suspension entre la rive du pignon et le collatéral.
            rive = ((x > -36.36) & (x < -34.75) & (y > -11.86) &
                    (y < -10.08) & (z > 86.60) & (z < 91.04))
            retirer = nord | sud | rive
            bilan[nom] = dict(nord=int(nord.sum()), sud=int(sud.sum()), rive=int(rive.sum()))
        else:
            # Deux assises du soubassement traversaient le bas de la baie .001.
            # Retirer les blocs entiers, sur la seule épaisseur du parement.
            retirer = ((x > -29.918) & (x < -21.66) & (y > -10.128) &
                       (y < -10.083) & (z > 81.704) & (z < 82.508))
            bilan[nom] = dict(sud=int(retirer.sum()))
        a = m.attributes.new(MASQUE, 'BOOLEAN', 'FACE')
        a.data.foreach_set('value', np.ascontiguousarray(retirer))
        m.update()
        mod = o.modifiers.new(MASQUE, 'NODES')
        mod.node_group = g
        if nom == PORTAIL:
            o.modifiers.move(len(o.modifiers)-1, 0)
    return bilan


class Mur:
    """Prismes de pierre dans le plan du mur. d croît vers l'extérieur."""
    def __init__(self, est=False):
        self.est = est
        self.p = []
        self.faces = []
        self.indices = []
        self.tons = []
        self.nuances = Random(4731)
        self.alea = Random(4408)

    def taille(self, contour, derriere, devant, materiau=0):
        n = len(contour)
        i = len(self.p)
        aire = sum(contour[j-1][0]*z-contour[j-1][1]*u for j,(u,z) in enumerate(contour))
        if aire < 0:
            contour = contour[::-1]
        for d in (devant, derriere):
            for u,z in contour:
                r = d(z) if callable(d) else d
                self.p.append((r,u,z) if self.est else (u,-r,z))
        self.faces += [list(range(i, i+n)), list(reversed(range(i+n, i+2*n)))]
        for a in range(n):
            b = (a+1) % n
            self.faces.append([i+a, i+a+n, i+b+n, i+b])
        self.indices.extend([materiau]*(n+2))
        self.tons.extend([self.nuances.uniform(.18,.84)]*(2*n))

    def bloc(self, u,v,l,h,d,e,k=0):
        self.taille([(u,l),(v,l),(v,h),(u,h)], d, e, k)

    def rangee(self, u,v,l,h,d,e,k=1):
        """Joints serrés avec support continu derrière les pierres."""
        self.bloc(u,v,l,h,d,e-.019,3)
        parts = [self.alea.uniform(.72,1.28) for _ in range(max(1,round((v-u)/.57)))]
        unite = (v-u)/sum(parts)
        for largeur in parts:
            b = u + largeur*unite
            mat = k
            self.bloc(u+.003,b-.003,l+.003,h-.003,e-.031,e+self.alea.uniform(-.004,.004),mat)
            u = b

    def construire(self, nom, source, materiaux):
        m = bpy.data.meshes.new(nom)
        m.from_pydata((np.array(self.p) @ ROT.T + ORIGINE).tolist(), [], self.faces)
        for mat in materiaux:
            m.materials.append(mat)
        m.polygons.foreach_set('material_index', self.indices)
        m.attributes.new('Carrière', 'FLOAT', 'POINT').data.foreach_set('value', self.tons)
        if m.validate():
            raise ValueError(nom + ' • maillage invalide')
        m.update()
        uv = m.uv_layers.new(name='Assises et claveaux')
        for f in m.polygons:
            u = f.normal.cross(Vector((0,0,1)))
            u = u.normalized() if u.length > .001 else Vector((C,S,0))
            v = u.cross(f.normal)
            a,b = m.materials[f.material_index].get('msm_motif_metres', (1.,1.))
            for i in f.loop_indices:
                co = m.vertices[m.loops[i].vertex_index].co
                uv.data[i].uv = (u.dot(co)/a, v.dot(co)/b)
        m.update()
        ob = bpy.data.objects.new(nom, m)
        source.users_collection[0].objects.link(ob)
        return dict(objet=nom, faces=len(m.polygons), sommets=len(m.vertices))


def collaterale():
    m = Mur()
    # Le bas des tableaux reste en retrait sous la hauteur de passage.
    zarc = 85.393
    rayon = .909
    for x,u,v in zip(FENETRES, (-29.71,-23.50), (-23.50,-19.05)):
        m.rangee(u,v,81.65,81.794,10.076,10.282)
        for a,b in ((u,x-rayon),(x+rayon,v)):
            for i in range(12):
                l,h = 81.794+(zarc-81.794)*i/12, 81.794+(zarc-81.794)*(i+1)/12
                m.rangee(a,b,l,h,10.076,10.282 if i<2 else 10.47)
        # Écoinçons au plus près du plein cintre des deux fenêtres de la nef.
        for s, bord in ((-1,u),(1,v)):
            arc = [(x+s*rayon*cos(i*pi/48),zarc+rayon*sin(i*pi/48)) for i in range(25)]
            m.taille(arc+[(bord,zarc+rayon),(bord,zarc)],10.074,10.467,1)
        for i in range(8):
            m.rangee(u,v,zarc+rayon+i*.305,zarc+rayon+(i+1)*.305,10.074,10.48)

    # Le premier tableau possède déjà ses piédroits et son appui.
    x = FENETRES[1]
    for s in (-1,1):
        l,r = sorted((x+s*.894,x+s*1.12))
        m.bloc(l,r,81.79,zarc,10.114,10.284,3)
        for i in range(11):
            a,b = 81.79+i*(zarc-81.79)/11, 81.79+(i+1)*(zarc-81.79)/11
            m.bloc(l,r,a+.003,b-.003,10.153,10.292 if i<2 else 10.592,2)
    for i in range(21):
        a,b = pi*i/21, pi*(i+1)/21
        def clef(t,u):
            return [(x+r*cos(k),zarc+r*sin(k)) for r,k in ((.894,t),(.894,u),(1.12,u),(1.12,t))]
        m.taille(clef(a,b),10.113,10.555,3)
        m.taille(clef(a+.002,b-.002),10.54,10.61 if i==10 else 10.59,2)
    m.bloc(x-1.14,x+1.14,81.64,81.793,10.108,10.297,2)

    for x in (-29.4424,-23.5024):
        # Liaison avec le pied existant et glacis incliné sous la corniche.
        for i in range(19):
            l = 80.038 + .36*i
            largeur = .468 if i<6 else .49
            m.bloc(x-largeur,x+largeur,l,l+.36,10.29,11.413,3)
            m.bloc(x-largeur-.007,x+largeur+.007,l+.003,l+.357,10.32,
                   11.427+m.alea.uniform(-.003,.003),2 if i%4 else 0)
        m.bloc(x-.523,x+.523,86.878,86.989,10.31,11.485,2)
        m.bloc(x-.507,x+.507,86.989,88.095,10.35,lambda z:11.468-.755*(z-86.989),0)
    return m


def anciennes_infirmeries():
    m = Mur(est=True)
    # Pignon cintré sur un bandeau filant au-dessus de la porte de Saut-Gaultier.
    # La ligne du rampant suit le profil mesuré de la couverture en berceau.
    yc,zc = -14.94,85.36
    r = 3.58
    bas = 84.135
    m.bloc(-18.52,-11.36,bas,bas+.19,-35.755,lambda z:-35.641+3.4*(z-bas),2)
    m.bloc(-18.58,-11.30,bas+.187,bas+.29,-35.70,-34.953,2)
    for i in range(4):
        l,h = bas+.29+i*(zc-bas-.29)/4,bas+.29+(i+1)*(zc-bas-.29)/4
        m.rangee(-18.52,-11.36,l,h,-35.697,-35.021)
    # Couronnement en pierre du berceau. Le jour de comble du relevé
    # reçoit un tableau maçonné, un fond sombre et une grille de fer.
    for i in range(36):
        a,b = i*pi/36, (i+1)*pi/36
        def arc(t,rayon):
            return yc+rayon*cos(t),zc+rayon*sin(t)
        m.taille([arc(a,r-.04),arc(b,r-.04),arc(b,r+.132),arc(a,r+.132)],-35.773,-34.988,3)
        a,b = a+.0009,b-.0009
        m.taille([arc(a,r-.04),arc(b,r-.04),arc(b,r+.148),arc(a,r+.148)],-35.732,-34.956,2)
    # Assises sous la courbe, interrompues à hauteur du petit jour.
    for i in range(16):
        l,h = zc+r*i/16,zc+r*(i+1)/16
        def largeur(z):
            return sqrt(max(.0,r*r-(z-zc)**2))
        # Le sommet est taillé d'un seul tenant, sous les claveaux.
        dl,dh = largeur(l),largeur(h)
        rive = yc+dl
        if i==15:
            m.taille([(yc-dl,l),(yc+dl,l)]+[arc(k*pi/72,r) for k in range(28,45)],-35.757,-35.016)
            continue
        if i in (4,5,6,7):
            intervalles = [(yc-dl,-16.62),( -16.146,rive)]
        else:
            intervalles = [(yc-dl,rive)]
        for a,b in intervalles:
            gauche,droite = max(yc-dh,a),min(yc+dh,b)
            m.taille([(a,l),(b,l),(droite,h),(gauche,h)],-35.715,-35.016,1)
    l,h = zc+r*4/16,zc+r*8/16
    a,b = -16.62,-16.146
    m.bloc(a,b,l,h,-35.127,-35.054,4)
    for u,v in ((a-.125,a),(b,b+.125)):
        m.bloc(u,v,l,h,-35.126,-34.938,2)
    for u,v in ((l-.12,l),(h,h+.13)):
        m.bloc(a-.135,b+.135,u,v,-35.126,-34.92,2)
    for u in (a+.135,b-.135):
        m.bloc(u-.014,u+.014,l,h,-35.051,-35.009,5)
    m.bloc(a,b,l+.45,l+.48,-35.039,-34.999,5)
    return m


def appliquer():
    objets = bpy.context.scene.objects
    if objets.get(SUD):
        return {}
    portail = objets[PORTAIL]
    degre = portail.data.materials
    balcon = objets['Balustrade du chemin de ronde'].data.materials
    granit = objets['Bras du transept • couvertures, balustrades et pignons'].data.materials
    pierres = (granit[0], balcon[1], balcon[0], degre[4], degre[5], degre[6])
    return dict(retraits=masque(objets), collatéral=collaterale().construire(SUD, portail, pierres),
                pignon=anciennes_infirmeries().construire(PIGNON, portail, pierres))
