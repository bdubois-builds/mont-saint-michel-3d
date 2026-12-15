"""Supports du scriptorium, en mètres. Origine au centre du lit de pose.

Repères photographiques de la série merveille-salle-des-chevaliers
001 et 003 pour les assises du fût et les socles
023, 029, 033, 034 pour les profils et la diversité du décor végétal.
Les hauteurs de moulure et le dessin des feuilles sont des restitutions.
"""
from math import cos, sin, pi, tau
from random import Random

import bpy
from mathutils import Vector


class _Taille:
    """Un seul maillage par modèle de pile, avec des volumes fermés distincts."""

    def __init__(self, mats):
        self.sommets = []
        self.faces = []
        self.lisses = []
        self.indices = []
        self.materiaux = [mats[n] for n in ("colonne", "pierre", "sculpture", "joint")]

    def face(self, indices, mat, lisse):
        self.faces.append(indices)
        self.indices.append(mat)
        self.lisses.append(lisse)

    def volume(self, anneaux, mat=0, lisse=True):
        """Ferme les deux extrémités et raccorde les anneaux successifs."""
        premier = len(self.sommets)
        n = len(anneaux[0])
        self.face(tuple(reversed(range(premier, premier + n))), mat, False)
        for j, anneau in enumerate(anneaux):
            debut = len(self.sommets)
            self.sommets.extend(anneau)
            if j:
                for i in range(n):
                    a, b = debut + i, debut + (i + 1) % n
                    self.face((a - n, b - n, b, a), mat, lisse)
        self.face(tuple(range(debut, debut + n)), mat, False)

    def profil(self, bas, hauteur, rayon, sections, mat, octogonal=False):
        # Très légères irrégularités, communes aux anneaux pour des lits continus.
        n = 8 if octogonal else 80
        tours = []
        for z, r in sections:
            tour = []
            for i in range(n):
                a = tau * (i + .5 * octogonal) / n
                h = bas + z * hauteur
                k = rayon * r
                if not octogonal:
                    k *= 1 + .0015 * sin(9*a + 4*h) + .001 * cos(23*a - 8*h)
                tour.append((k * cos(a), k * sin(a), h))
            tours.append(tour)
        self.volume(tours, mat, not octogonal)

    def feuille(self, angle, r, h, z, trajet, largeur=1., nervure=0.):
        """Balayage d'une feuille ou d'une tige sur son axe courbe.

        Chaque station précise l'altitude, le rayon, le déport latéral, la
        demi-largeur et l'épaisseur. Le profil repart sous le crochet de façon
        à dégager de véritables jours entre le limbe et la corbeille.
        """
        axe = [Vector((d * r, t * r, z + p * h)) for p, d, t, _, _ in trajet]
        co, si = cos(angle), sin(angle)
        tours = []
        n = 16 if nervure else 8
        for i, centre in enumerate(axe):
            ds = (axe[min(i + 1, len(axe)-1)] - axe[max(i - 1, 0)]).normalized()
            normal = Vector((ds.z, 0., -ds.x)).normalized()
            lateral = ds.cross(normal)
            w, e = trajet[i][-2:]
            # Les creux de la gouge s'estompent sur le dos du pli.
            profondeur = nervure * (.25 + .75 * abs(ds.z))
            tour = []
            for j in range(n):
                a = tau * j / n
                # Côte centrale en relief et deux creux de gouge.
                distance = min(j, n - j, abs(j - n//2))
                creux = (.32, -.74, .24)[distance] if distance < 3 else 0.
                relief = cos(a) + (1 if cos(a) >= 0 else -1) * profondeur * creux
                q = centre + normal * (relief * e * r) + lateral * (sin(a) * w * largeur * 1.34 * r)
                tour.append((co*q.x - si*q.y, si*q.x + co*q.y, q.z))
            tours.append(tour)
        self.volume(tours, 2)

    def objet(self, collection, nom):
        mesh = bpy.data.meshes.new(nom)
        mesh.from_pydata(self.sommets, [], self.faces)
        for m in self.materiaux:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", self.indices)
        mesh.polygons.foreach_set("use_smooth", self.lisses)
        mesh.update()
        obj = bpy.data.objects.new(nom, mesh)
        collection.objects.link(obj)
        return obj


def _chapiteau(taille, bas, h, r, variante, rng):
    # Astragale, corbeille évasée, filet, petit tore et large tailloir arrondi.
    taille.profil(bas, h, r, [
        (0., .985), (.009, 1.004), (.023, 1.009), (.029, 1.047),
        (.039, 1.060), (.054, 1.068), (.067, 1.063), (.081, 1.044),
        (.09, 1.024), (.102, 1.022), (.17, 1.036), (.32, 1.064),
        (.45, 1.108), (.53, 1.162), (.59, 1.229), (.612, 1.257),
        (.62, 1.298), (.628, 1.326), (.641, 1.34), (.656, 1.342),
        (.667, 1.333), (.678, 1.31), (.686, 1.305), (.70, 1.319),
        (.705, 1.362), (.715, 1.383), (.729, 1.396), (.743, 1.397),
        (.758, 1.389), (.771, 1.367), (.78, 1.344), (.805, 1.336),
        (.825, 1.36), (.83, 1.40), (.832, 1.562), (.839, 1.596),
        (.854, 1.626), (.876, 1.643), (.902, 1.65), (.934, 1.648),
        (.963, 1.63), (.987, 1.60), (1., 1.561),
    ], 2)

    # Les corbeilles ne sont pas identiques. Les unes ont de grandes feuilles
    # à lobes ronds, les autres des crochets découpés sur deux registres.
    style = variante % 3
    nombre = (11, 10, 11)[style]
    phase = rng.uniform(0, tau / nombre)
    for i in range(nombre):
        a = phase + tau * (i + rng.uniform(-.017, .017)) / nombre
        biais = rng.uniform(-.031, .031)
        largeur = rng.uniform(.93, 1.07) * (1., 1.1, .9)[style]
        # Nervure maîtresse et bouton supérieur recourbé.
        taille.feuille(a, r, h, bas, [
            (.057, .978, 0., .115, .039), (.115, 1.013, 0., .092, .049),
            (.21, 1.076, biais*.2, .077, .061), (.34, 1.106, biais*.6, .062, .066),
            (.44, 1.181, biais, .063, .071), (.51, 1.263, biais, .087, .056),
            (.548, 1.34, biais, .096, .055), (.55, 1.396, biais, .092, .062),
            (.524, 1.444, biais, .071, .052), (.49, 1.444, biais, .053, .041),
            (.466, 1.413, biais, .048, .036), (.464, 1.38, biais, .034, .025),
            (.482, 1.37, biais, .02, .015),
        ], largeur, .52)

        # Corolle intermédiaire décalée d’un demi-pas. Les feuilles épaisses
        # de l'étage inférieur s'ouvrent alternativement de part et d'autre.
        aa = a + pi / nombre
        if style != 2:
            taille.feuille(aa, r, h, bas, [
                (.074, .962, .0, .13, .052), (.24, 1.072, .0, .055, .049),
                (.36, 1.144, .0, .059, .056), (.408, 1.218, .0, .081, .057),
                (.445, 1.306, .0, .089, .062), (.432, 1.38, .0, .086, .056),
                (.393, 1.421, .0, .076, .061), (.347, 1.409, .0, .07, .048),
                (.327, 1.361, .0, .051, .031), (.343, 1.319, .0, .027, .026),
            ], largeur, .57)
        for signe in (-1, 1):
            # Lobes latéraux du bouquet haut, divergents sous le filet.
            s = signe * largeur
            taille.feuille(a, r, h, bas, [
                (.364, 1.113, .03*s+biais, .041, .043),
                (.425, 1.163, .072*s+biais, .05, .051),
                (.49, 1.234, .133*s+biais, .072, .045),
                (.54, 1.298, .183*s+biais, .092, .049),
                (.559, 1.35, .205*s+biais, .087, .055),
                (.548, 1.403, .205*s+biais, .077, .052),
                (.515, 1.429, .195*s+biais, .056, .041),
                (.48, 1.403, .18*s+biais, .042, .03),
                (.478, 1.362, .17*s+biais, .025, .018),
            ], largeur, .42)

            # Deux branches basses disposées en éventail. Au lieu de plaquer
            # le décor sur le tambour, les pointes reviennent en sous-face.
            e = rng.uniform(-.027, .027) + (.01, .047, -.021)[style]
            v = (.018, .045, .0)[style] + rng.uniform(-.025, .025)
            taille.feuille(a, r, h, bas, [
                (.087, .978, .02*s, .066, .036), (.16, 1.051, .044*s, .064, .042),
                (.22, 1.099, .105*s, .046, .046), (.273+e, 1.146, .175*s, .052, .045),
                (.309+e, 1.203, .228*s, .076, .052),
                (.318+e, 1.27+v, .255*s, .088, .061),
                (.299+e, 1.331+v, .253*s, .083, .057),
                (.267+e, 1.357+v, .238*s, .067, .049),
                (.235+e, 1.339+v, .222*s, .049, .039),
                (.221+e, 1.301+v, .209*s, .045, .03),
                (.23+e, 1.276+v, .20*s, .025, .019),
            ], largeur, .45)
            if style != 2:
                taille.feuille(a, r, h, bas, [
                    (.215, 1.085, .083*s, .043, .036),
                    (.247+e, 1.152, .118*s, .059, .045),
                    (.248+e, 1.215, .119*s, .068, .049),
                    (.227+e, 1.259, .107*s, .061, .045),
                    (.198+e, 1.269, .091*s, .042, .031),
                    (.183+e, 1.246, .077*s, .021, .017),
                ], largeur, .35)
            if style == 0:
                taille.feuille(aa, r, h, bas, [
                    (.274, 1.063, .005*s, .047, .032),
                    (.333, 1.132, .055*s, .061, .038),
                    (.376, 1.197, .108*s, .058, .042),
                    (.406, 1.252, .145*s, .067, .047),
                    (.42, 1.32, .151*s, .063, .049),
                    (.397, 1.37, .141*s, .049, .041),
                    (.368, 1.365, .128*s, .033, .023),
                ], largeur, .47)
            if style == 1:
                taille.feuille(a, r, h, bas, [
                    (.31, 1.135, .152*s, .04, .026),
                    (.365, 1.176, .217*s, .052, .035),
                    (.406, 1.242, .275*s, .061, .046),
                    (.414, 1.301, .306*s, .052, .04),
                    (.393, 1.337, .32*s, .033, .026),
                    (.374, 1.323, .326*s, .014, .013),
                ], largeur, .45)


def construire(collection, mats, hauteur=3.74, rayon=.42, variante=0):
    """Pile libre, sans parent, de z = 0 jusqu'au lit d'attente du tailloir."""
    r = rayon
    rng = Random(1277 + variante)
    taille = _Taille(mats)
    socle = min(1.59 * r, .16 * hauteur)
    couronne = min(1.79 * r, .19 * hauteur)
    fut = hauteur - socle - couronne

    taille.profil(0., socle, r, [
        (0., 1.401), (.017, 1.43), (.368, 1.43), (.405, 1.399),
        (.462, 1.323), (.479, 1.31), (.608, 1.31), (.62, 1.30),
    ], 1, octogonal=True)
    taille.profil(0., socle, r, [
        (.619, 1.193), (.637, 1.217), (.66, 1.231), (.694, 1.225),
        (.721, 1.198), (.749, 1.148), (.762, 1.113), (.774, 1.079),
        (.792, 1.057), (.817, 1.045), (.848, 1.047), (.865, 1.079),
        (.89, 1.098), (.913, 1.088), (.94, 1.051), (.964, 1.009),
        (1., .998),
    ], 0)
    # Les tambours inférieurs sont plus grands. L'assise du col est basse.
    lits = [0.] + [x + rng.uniform(-.016, .016) for x in (.29,.535,.74,.915)] + [1.]
    jeu = min(.019, .047 * r)
    for i, (p, q) in enumerate(zip(lits, lits[1:])):
        bas = socle + p * fut
        haut = socle + q * fut
        if i:
            taille.profil(bas - .55*jeu, jeu * 1.1, r, [(0., .994), (1., .994)], 3)
            bas += jeu / 2
        if q < 1.:
            haut -= jeu / 2
        taille.profil(bas, haut - bas, r, [
            (0., .993), (.006, .998), (.014, 1.), (.026, 1.),
            (.974, 1.), (.986, 1.), (.994, .998), (1., .993),
        ], 0)

    _chapiteau(taille, hauteur - couronne, couronne, r, variante, rng)
    return [taille.objet(collection, f"Chevaliers • Pile à crochets {variante + 1:02d}")]


def corbeille(collection, mats, hauteur=.38, rayon=.145, variante=0):
    """Chapiteau seul, sur le même modèle, pour un support engagé."""
    taille = _Taille(mats)
    _chapiteau(taille, 0., hauteur, rayon, variante, Random(1277 + variante))
    return taille.objet(collection, f"Chevaliers • Corbeille {variante + 1:02d}")
