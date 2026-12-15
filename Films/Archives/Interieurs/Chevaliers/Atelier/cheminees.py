"""Deux cheminées du mur nord de la salle des Chevaliers.

Sources : Corroyer, fig. 63 (plan) et 65 (élévation) et photographies
merveille-salle-des-chevaliers 007, 009, 013, 018, 019, 022 et 025.
Les profils des consoles, le calepinage et la gorge intérieure sont restitués.
Les dimensions de travail sont 3,36 × 1,55 × 7,30 m.
"""
from random import Random

import bpy
from mathutils import Matrix

if __package__:
    from .chapiteaux import corbeille
else:
    from chapiteaux import corbeille


def _lit(gauche, droite, avance, fond, z):
    """Contour positif horizontal. Les avances sont comptées vers la salle."""
    return [(gauche, -avance, z), (droite, -avance, z),
            (droite, -fond, z), (gauche, -fond, z)]


class _Appareil:
    """Un seul objet par partie architecturale, un volume fermé par pierre."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.matieres = []

    def volume(self, lits, mat="colonne", dessous=None, revers=()):
        n = len(lits[0])
        k = len(self.points)
        self.faces.append(tuple(reversed(range(k, k + n))))
        self.matieres.append(dessous or mat)
        for j, lit in enumerate(lits):
            k = len(self.points)
            self.points.extend(lit)
            if j:
                for i in range(n):
                    a, b = k + i, k + (i + 1) % n
                    self.faces.append((a - n, b - n, b, a))
                    self.matieres.append("suie" if i in revers else mat)
        self.faces.append(tuple(range(k, k + n)))
        self.matieres.append(mat)

    def objet(self, collection, mats, nom, echelle, chanfrein=.003):
        mesh = bpy.data.meshes.new(nom)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.transform(Matrix.Diagonal((*echelle, 1.)))
        cles = list(dict.fromkeys(self.matieres))
        for cle in cles:
            mesh.materials.append(mats[cle])
        mesh.polygons.foreach_set("material_index", [cles.index(m) for m in self.matieres])
        mesh.update()
        objet = bpy.data.objects.new(nom, mesh)
        collection.objects.link(objet)
        if chanfrein:
            mod = objet.modifiers.new("Arêtes adoucies", 'BEVEL')
            mod.width = chanfrein
            mod.segments = 2
            mod.angle_limit = .45
            mod.harden_normals = True
        return objet


def _coupes(rng, n, decale):
    """Intervalles de pose à joints contrariés, entre 0 et 1."""
    pas = 1. / (n - .85 * decale)
    limites = [0.] + [pas * (i - .425 * decale + rng.uniform(-.14, .14))
                      for i in range(1, n)] + [1.]
    return zip(limites, limites[1:])


def _contrecoeur(rng):
    fond = _Appareil()
    hauteurs = (0., .26, .60, .94, 1.28, 1.62, 1.98, 2.33, 2.64)
    # Le contrecœur et ses pans coupés s'épaississent vers la gorge.
    def lit(z, a, b, retrait):
        h = .12 + .08 * max(z - .7, 0.) + retrait
        return _lit(a, b, h, .003, z)

    fond.volume([lit(z, -1.34, 1.34, -.018) for z in (0., .7, 2.64)], "suie")
    for i, (bas, haut) in enumerate(zip(hauteurs, hauteurs[1:])):
        for a, b in _coupes(rng, 4 + i % 2, i % 2):
            delta = rng.uniform(-.009, .009)
            gauche, droite = (a - .5) * 2.66 + .005, (b - .5) * 2.66 - .005
            fond.volume([lit(z, gauche, droite, delta) for z in (bas, haut - .009)], "suie")
        for s in (-1, 1):
            coin = [(1.04, -.085), (1.35, -.435), (1.35, -.06)]
            fond.volume([[(s*x, y, z) for x, y in coin[::s]]
                         for z in (bas, haut - .007)], "suie")
    return fond


def _piedroits():
    appui = _Appareil()
    # Le profil à deux quarts-de-rond est particulièrement lisible en 025.
    assises = [
        [(0., .715), (.177, .715), (.218, .678)],
        [(.228, .673), (.559, .673)],
        [(.570, .678), (.966, .678)],
        [(.976, .679), (1.043, .680), (1.111, .688), (1.168, .707),
         (1.213, .739), (1.251, .781), (1.275, .837), (1.286, .872),
         (1.308, .890), (1.353, .890)],
        [(1.362, .891), (1.425, .893), (1.513, .904), (1.591, .930),
         (1.659, .973), (1.714, 1.025), (1.751, 1.092), (1.775, 1.168),
         (1.793, 1.237), (1.82, 1.255), (1.888, 1.255)],
        [(1.897, 1.091), (2.39, 1.091)],
    ]
    for s in (-1, 1):
        for idx, profil in enumerate(assises):
            largeur = .35 if idx == 0 else .324
            x0, x1 = sorted((s * (1.638 - largeur), s * 1.638))
            appui.volume([_lit(x0, x1, d, 0., z) for z, d in profil])
            if idx:
                z0, d0 = assises[idx - 1][-1]
                z1, d1 = profil[0]
                appui.volume([_lit(x0 + .005, x1 - .005, min(d0, d1) - .005, .003, z)
                              for z in (z0 - .002, z1 + .002)], "joint")
        x0, x1 = sorted((s * 1.320, s * 1.632))
        appui.volume([_lit(x0, x1, 1.108, 1.080, z) for z in (1.882, 2.390)], "joint")
    return appui


def _manteau(rng):
    bande = _Appareil()
    # Neuf claveaux, dont la clé plus large en tête. L'intrados remonte de
    # neuf centimètres jusqu'à la clé, tandis que l'extrados reste horizontal.
    def voussoir(a, b, retrait):
        def bas(x):
            return 1.95 - .09 * (x / 1.64)**2 + retrait
        assise = [(x, -y, bas(x)) for x, y in
                  ((a, 1.51 - retrait), (b, 1.51 - retrait), (b, 1.095), (a, 1.095))]
        return [assise, _lit(max(-1.638, a * 1.23), min(1.638, b * 1.23),
                             1.51 - retrait, 1.095, 2.39)]

    joints = [0.145, .442, .754, 1.066, 1.638]
    limites = [-x for x in reversed(joints)] + joints
    for a, b in zip(limites, limites[1:]):
        bande.volume(voussoir(a + .005, b - .005, rng.uniform(0., .004)), dessous="suie")
        if b < limites[-1]:
            bande.volume(voussoir(b - .007, b + .007, .008), "joint", dessous="suie")

    # Moulure arrondie, avec deux retours. L'âme du conduit reste libre.
    profil = [(2.392, .0), (2.417, .0), (2.427, .009), (2.438, .029),
              (2.455, .038), (2.475, .042), (2.493, .039), (2.509, .030),
              (2.523, .013), (2.530, -.006), (2.542, -.014)]
    bande.volume([_u(z, 1.638 + d, 1.508 + d, 1.302, 1.09) for z, d in profil],
                 dessous="suie", revers=(3, 4, 5))
    bande.volume([_u(z, 1.630, 1.50, 1.311, 1.10) for z in (2.375, 2.402)], "joint")
    return bande


def _u(z, x, d, interieur, gorge):
    return [(-x, -d, z), (x, -d, z), (x, 0., z), (interieur, 0., z),
            (interieur, -gorge, z), (-interieur, -gorge, z),
            (-interieur, 0., z), (-x, 0., z)]


def _hotte(rng, variante):
    hotte = _Appareil()
    # Deux pentes. La première ramène les arêtes exactement sous les petits
    # chapiteaux. La seconde fait mourir la souche dans le formeret.
    def section(z):
        p = min(1., (z - 2.54) / 2.56)
        q = max(0., (z - 5.10) / 2.20)
        return 1.62 - .97*p - .44*q, 1.49 - .97*p - .46*q

    def noyau(z):
        x, d = section(z)
        return _u(z, x - .011, d - .011, x - .27, d - .29)

    hotte.volume([noyau(z) for z in (2.54, 5.10)], "joint",
                 dessous="suie", revers=(3, 4, 5))
    hotte.volume([_lit(-x + .011, x - .011, d - .011, .004, z)
                  for z in (5.09, 7.30) for x, d in [section(z)]],
                 "joint", dessous="suie")

    hauteurs = [2.54 + i * 2.56 / 9 for i in range(9)] + [5.10 + i * 2.20 / 8 for i in range(9)]
    for i, (bas, haut) in enumerate(zip(hauteurs, hauteurs[1:])):
        x, d = section((bas + haut) / 2)
        nombre = max(1, round(2*x / .58) + (i + variante) % 2)
        for a, b in _coupes(rng, nombre, (i + variante) % 2):
            delta = rng.uniform(-.003, .003)
            lits = []
            for z in (bas + .005, haut - .005):
                r, t = section(z)
                g = r * (2*a - 1.) + (.005 if a else 0.)
                h = r * (2*b - 1.) - (.005 if b != 1. else 0.)
                lits.append(_lit(g, h, t + delta, .86*t, z))
            hotte.volume(lits)
        for s in (-1, 1):
            for a, b in _coupes(rng, max(1, round(d / .62)), 0):
                delta = rng.uniform(-.002, .002)
                lits = []
                for z in (bas + .005, haut - .005):
                    r, t = section(z)
                    g, h = sorted((s * (r - .065), s * (r + delta)))
                    lits.append(_lit(g, h, .86*t*b - .005, .86*t*a + (.005 if a else 0.), z))
                hotte.volume(lits)
    return hotte


def construire(collection, mats, largeur=3.90, profondeur=1.6, hauteur=7.30, variante=0):
    """Crée une cheminée centrée sur x=0, dos au mur y=0, sol z=0."""
    rng = Random(1263 + variante)
    echelle = largeur / 3.36, profondeur / 1.55, hauteur / 7.30
    prefixe = f"Chevaliers • Cheminée {variante + 1} • "
    objets = [
        app.objet(collection, mats, prefixe + nom, echelle, chanfrein)
        for app, nom, chanfrein in (
            (_contrecoeur(rng), "Contrecœur", .004),
            (_piedroits(), "Piédroits et consoles", .0035),
            (_manteau(rng), "Plate-bande et moulure", .003),
            (_hotte(rng, variante), "Hotte et conduit", .003),
        )
    ]
    for i, s in enumerate((-1, 1)):
        chap = corbeille(collection, mats, hauteur=.38, rayon=.145, variante=(i + variante) % 3)
        chap.name = prefixe + ("Culot gauche" if i == 0 else "Culot droit")
        chap.data.transform(Matrix.Diagonal((*echelle, 1.)) @
                            Matrix.Translation((s * .65, -.52, 4.72)))
        objets.append(chap)
    return objets
