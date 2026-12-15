"""Galerie méridionale au niveau de la porte haute de la salle des Chevaliers.

La circulation et le dénivelé sont tirés du plan et de la coupe de Corroyer.
Les vues 003, 014 et 031 documentent le parement, les bancs, la ferronnerie
et le profil de la volée. Le nombre de marches et le détail des assemblages
sont restitués. Les cotes sont données en mètres dans le repère de la salle.
"""
from random import Random

import bpy
from mathutils import Vector


OUEST, EST = -23.33, -7.94
BORD, SEUIL = -17.86, 1.86
# Volée ouverte sur la salle. On arrive sur le palier ouest en montant.
SOMMET, PIED, RETOUR = -22.15, -19.54, -18.04
FOND = -19.20


def _mur(x):
    return -19.42 + (x - EST) * .116


class _Lot:
    """Un maillage par corps d’ouvrage, volumes fermés à arêtes adoucies."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.matieres = []

    def prisme(self, bas, haut, mat):
        n, k = len(bas), len(self.points)
        self.points.extend(bas)
        self.points.extend(haut)
        self.faces.append(tuple(reversed(range(k, k + n))))
        for i in range(n):
            a, b = k + i, k + (i + 1) % n
            self.faces.append((a, b, b + n, a + n))
        self.faces.append(tuple(range(k + n, k + n * 2)))
        self.matieres.extend([mat] * (n + 2))

    def bloc(self, x0, x1, y0, y1, z0, z1, mat):
        # Un lit oblique s'achève exactement dans le nu du mur sud.
        a, b = (y0(x0), y0(x1)) if callable(y0) else (y0, y0)
        def lit(z):
            return [(x0, a, z), (x1, b, z), (x1, y1, z), (x0, y1, z)]
        self.prisme(lit(z0), lit(z1), mat)

    def barre(self, debut, fin, largeur, epaisseur, mat="fer"):
        d = (fin - debut).normalized()
        u = d.cross(Vector((0, 0, 1))).normalized()
        v = d.cross(u) * (largeur / 2)
        u *= epaisseur / 2
        def lit(p):
            return [p-u-v, p+u-v, p+u+v, p-u+v]
        self.prisme(lit(debut), lit(fin), mat)

    def objet(self, collection, mats, nom, chanfrein):
        mesh = bpy.data.meshes.new(nom)
        mesh.from_pydata(self.points, [], self.faces)
        cles = list(dict.fromkeys(self.matieres))
        for cle in cles:
            mesh.materials.append(mats[cle])
        mesh.polygons.foreach_set("material_index", [cles.index(m) for m in self.matieres])
        mesh.update()
        obj = bpy.data.objects.new(nom, mesh)
        collection.objects.link(obj)
        mod = obj.modifiers.new("Arêtes adoucies", "BEVEL")
        mod.width = chanfrein
        mod.segments = 2
        mod.harden_normals = True
        return obj


def _assises(a, b, n, impair, rng):
    # Joint décalé d'un demi-module d'un rang au suivant.
    pas = (b-a) / n
    coupes = [a] + [a + (j - .5 * impair + rng.uniform(-.11, .11)) * pas
                    for j in range(1, n + impair)] + [b]
    return zip(coupes, coupes[1:])


def _galerie():
    rng = Random(1260)
    mur = _Lot()
    h = (0., .258, .499, .746, 1.015, 1.247, 1.52, 1.712)
    # Parement sombre et large bandeau de pierre claire en rive de la galerie.
    # Le retrait entre les deux paliers réserve toute la trémie et son accès.
    for a, b, devant in [(OUEST, SOMMET, BORD), (SOMMET, RETOUR, FOND), (RETOUR, EST, BORD)]:
        mur.bloc(a, b, _mur, devant-.023, .0, SEUIL-.018, "joint")
        for j, (z, t) in enumerate(zip(h, h[1:])):
            m = "pierre" if j == 6 else "colonne"
            for x0, x1 in _assises(a, b, round((b-a)/.58), j % 2, rng):
                mur.bloc(x0+.006, x1-.006, devant-.124, devant+rng.uniform(-.005,.006),
                         z+.004, t-.005, m)
        # Dalles de couronnement et pavement du chemin de ronde.
        for x0, x1 in _assises(a, b, round((b-a)/.82), 0, rng):
            mur.bloc(x0+.003, x1-.003, devant-.432, devant+.024,
                     h[-1]+.003, SEUIL, "pierre")
        # Ajuster le nombre de rangs à la largeur disponible. Le dernier
        # rang suit le biais du mur, sans dalles dépassant au travers du mur.
        divisions = [a, b] if a != RETOUR else [a, -14.84, -11.46, b]
        for x, t in zip(divisions, divisions[1:]):
            y = devant-.436
            rang = 0
            while True:
                derniere = y - _mur(t) < .75
                fond = _mur if derniere else y-.496
                for x0, x1 in _assises(x, t, round((t-x)/.766), rang % 2, rng):
                    mur.bloc(x0+.003, x1-.003, fond, y, SEUIL-.09, SEUIL, "dalle")
                if derniere:
                    break
                y -= .5
                rang += 1
    # Jouée latérale de la trémie côté est, visible en bas de l'escalier.
    for j, (z, t) in enumerate(zip(h, h[1:])):
        for y0, y1 in _assises(FOND, BORD-.1, 2, j % 2, rng):
            mur.bloc(RETOUR-.008, RETOUR+.069, y0+.005, y1-.005,
                     z+.004, t-.005, "colonne" if j < 6 else "pierre")
    return mur


def _escalier():
    vol = _Lot()
    # Dix hauteurs de 18,6 cm et neuf girons de 29 cm, palier compris en haut.
    hauteur = SEUIL / 10
    giron = (PIED - SOMMET) / 9
    rng = Random(1261)
    for i in range(9):
        x = PIED - i * giron
        niveau = (i + 1) * hauteur
        # Contremarche et nez distincts, appareil de la joue à lits alternés.
        vol.bloc(SOMMET, x-.01, FOND-.019, BORD-.018,
                 i * hauteur, niveau-.005, "joint")
        vol.bloc(x-.15, x, FOND-.013, BORD,
                 i * hauteur+.003, niveau-.081, "colonne")
        vol.bloc(x-giron+.003, x+.019, FOND-.012, BORD+.019,
                 niveau-.082, niveau, "pierre")
        vol.bloc(x-giron+.002, x-.147, BORD-.095, BORD-.001,
                 i * hauteur+.003, niveau-.083, "colonne")
        if i < 8:
            largeur = x - giron - SOMMET
            for a, b in _assises(SOMMET, x-giron, max(1, round(largeur/.58)), i % 2, rng):
                vol.bloc(a+.004, b-.004, BORD-.095, BORD+rng.uniform(-.005,.003),
                         i * hauteur+.003, niveau-.003, "colonne")
    vol.bloc(SOMMET-.031, SOMMET+.016, FOND, BORD,
             SEUIL-hauteur-.004, SEUIL-.076, "colonne")
    vol.bloc(SOMMET-.002, SOMMET+.024, FOND-.013, BORD+.02,
             SEUIL-.08, SEUIL, "pierre")
    return vol


def _ferronnerie():
    fer = _Lot()
    vertical = Vector((0, 0, 1))
    deja = set()

    def panneau(debut, fin, n, croisillons=True):
        a, b = Vector(debut), Vector(fin)
        direction = (b - a).normalized()
        decal = direction.cross(vertical).normalized() * .005
        points = [a.lerp(b, i/n) for i in range(n+1)]
        for p in points:
            cle = tuple(round(x, 3) for x in p)
            if cle in deja:
                continue
            deja.add(cle)
            x, y, z = p
            for cote, z0, z1 in ((.085,-.006,.016), (.027,.006,.953),
                                  (.041,.059,.089), (.039,.731,.759),
                                  (.041,.903,.939)):
                fer.bloc(x-cote/2, x+cote/2, y-cote/2, y+cote/2, z+z0, z+z1, "fer")
        fer.barre(a+vertical*.952-direction*.022, b+vertical*.952+direction*.022, .033, .048)
        if not croisillons:
            return
        for haut in (.087, .74):
            fer.barre(a+vertical*haut, b+vertical*haut, .018, .016)
        for p, q in zip(points, points[1:]):
            fer.barre(p+vertical*.087+decal, q+vertical*.74+decal, .016, .010)
            fer.barre(p+vertical*.74-decal, q+vertical*.087-decal, .016, .010)
            x, y, z = (p+q) * .5
            fer.bloc(x-.019, x+.019, y-.019, y+.019, z+.392, z+.435, "fer")

    # Trois côtés en retour en haut de la volée, puis la partie rectiligne
    # jusqu'au seuil. Le passage entre le palier et la galerie reste libre.
    y = BORD-.097
    panneau((OUEST+.045, y, SEUIL), (SOMMET-.06, y, SEUIL), 1)
    panneau((SOMMET-.06, y, SEUIL), (PIED-.06, y, SEUIL/10), 3, False)
    panneau((SOMMET+.23, FOND-.098, SEUIL), (RETOUR+.102, FOND-.098, SEUIL), 4)
    panneau((RETOUR+.102, FOND-.098, SEUIL), (RETOUR+.102, y, SEUIL), 1)
    panneau((RETOUR+.102, y, SEUIL), (EST-.045, y, SEUIL), 9)
    return fer


def _banc(x):
    ouvrage = _Lot()
    y = BORD+.246
    for d in (-.099, .099):
        ouvrage.bloc(x-1.08, x+1.08, y+d-.096, y+d+.096, .404, .458, "bois")
    for s in (-1, 1):
        u = x+s*.876
        ouvrage.bloc(u-.028, u+.028, y-.19, y+.19, .372, .405, "fer")
        ouvrage.bloc(u-.023, u+.023, y-.184, y+.184, .115, .135, "fer")
        for sens in (-1, 1):
            ouvrage.barre(Vector((u,y+sens*.186,.009)), Vector((u,y+sens*.142,.393)),
                          .028, .034)
            ouvrage.bloc(u-.024, u+.024, y+sens*.186-.024, y+sens*.186+.024, 0., .014, "fer")
    ouvrage.bloc(x-.878, x+.878, y-.012, y+.012, .11, .148, "fer")
    return ouvrage


def construire(collection, mats):
    """Retourne cinq objets directement en coordonnées locales de la salle."""
    lots = [
        (_galerie(), "Galerie sud • soubassement et dallage", .004),
        (_escalier(), "Galerie sud • volée occidentale", .007),
        (_ferronnerie(), "Galerie sud • balustrade et main courante", .0015),
        (_banc(-9.86), "Galerie sud • banc oriental", .003),
        (_banc(-13.71), "Galerie sud • banc central", .003),
    ]
    return [lot.objet(collection, mats, nom, arrondi) for lot, nom, arrondi in lots]
