"""Couvertures du bourg, V59. Géométrie en mètres dans le repère du film.

Levé sur les mailles évaluées à l'image de référence. Les versants, jouées,
égouts, faîtages et joints debout du modèle restent en place. Chaque élément
d'ardoise suit son propre versant et revient jusqu'au support par ses chants.

Lecture des vues R342, R346, R348, R350, R355, R360, R365, R366, R368, R371,
R382, R400 et des photogrammes P227, P229 et P235. Nuances et calepinage
interprétés. Aucun fragment photographique projeté sur le modèle.
"""
import math
import random
import re
from collections import defaultdict

import numpy as np
import shapely as geos
from shapely.affinity import affine_transform

# Le chœur de Saint-Pierre, le chevet et les appentis du côté de la sente
# ont fait l'objet de campagnes dédiées. On garde leurs parentés V49 et V58.
ANNEXES = {
    'Maison de l’Artichaut   ·   galerie sur rue': 'Artichaut',
    'L’Avancée • Porte et corps de garde': 'Avancée',
    'Mairie • galerie haute, couvertures et lucarne': 'Mairie',
    'Halle de la cour du Boulevard   ·   charpente et appentis': 'Halle',
    'Saint-Pierre • Nef, bas-côtés et portail': 'Saint-Pierre, nef',
    'Saint-Pierre • Clocher à bâtière et horloge': 'Saint-Pierre, clocher',
    'V41 • L06 • Ardoises du verger': 'Verger',
    'Auvent   ·   013 • auvent d’ardoise': 'Auvent 013',
    'L02 • La Nouvelle Terrasse • versant ouest': 'Terrasse ouest L02',
    'L02 • Couverture basse de cour': 'Cour L02',
}
NUANCES = ('Ardoise', 'Fumée', 'Gris bleu', 'Graphite', 'Acier', 'Lilas', 'Gris fer')
TONS = (0,) * 10 + (1, 1, 2, 2, 2, 3, 4, 4, 5, 6)
CHEMINEES = 'Souches de cheminée • bourg'


def ident(nom):
    return nom[:3] if re.match(r'^\d{3}\s{2,}\S', nom) else ANNEXES.get(nom)


def morceaux(obj):
    """Itère aussi les polygones des collections mixtes à la jonction de deux pans."""
    if obj.is_empty:
        return
    if obj.geom_type == 'Polygon':
        if obj.area > .000025:
            yield obj
    elif obj.geom_type in ('GeometryCollection', 'MultiPolygon'):
        for p in obj.geoms:
            yield from morceaux(p)


class Pan:
    """Projection affine XY vers le rampant, u horizontal, v vers le faîte."""

    def __init__(self, code, points):
        self.code = code
        self.o = points.mean(axis=0)
        n = np.linalg.svd(points-self.o, full_matrices=False)[2][-1]
        if n[2] < 0:
            n = -n  # sur une joue sur deux de lucarne le sens de la maille est inversé
        self.n = n
        self.erreur = float(np.abs((points-self.o) @ n).max())
        u = np.array([-n[1], n[0], 0.])
        self.u = u / np.linalg.norm(u)
        self.v = np.cross(n, self.u)
        self.sol = geos.Polygon(points[:, :2]).buffer(0)
        self.z = np.array([-n[0], -n[1], self.o @ n]) / n[2]
        self.reserves = []

    def local(self):
        pose = self.sol
        if self.reserves:
            pose = pose.difference(geos.union_all(self.reserves))
        u = self.u[:2]
        v = self.v[:2] + self.v[2]*self.z[:2]
        return affine_transform(pose, (*u, *v, -u @ self.o[:2], -v @ self.o[:2]))

    def monde(self, x, y, h):
        # Une élévation verticale garde la projection exacte, jusque dans les noues.
        return (self.o[0] + x*self.u[0] + y*self.v[0],
                self.o[1] + x*self.u[1] + y*self.v[1],
                self.o[2] + y*self.v[2] + h/self.n[2])


def bande(cadre, dz, mini, maxi):
    """Partie du rectangle où le dénivelé affine entre deux toits est dans l'intervalle."""
    x, y, X, Y = cadre
    pts = [(x, y), (X, y), (X, Y), (x, Y)]
    a, b, c = dz
    for bord, sens in [(mini, 1), (maxi, -1)]:
        if len(pts) < 3:
            return geos.Polygon()
        p = pts[-1]
        dp = (p[0]*a + p[1]*b + c - bord)*sens
        reste = []
        for q in pts:
            dq = (q[0]*a + q[1]*b + c - bord)*sens
            if (dp < 0) != (dq < 0):
                t = dp/(dp-dq)
                reste.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
            if dq >= 0:
                reste.append(q)
            dp, p = dq, q
        pts = reste
    return geos.Polygon(pts).buffer(0) if len(pts) > 2 else geos.Polygon()


def joints(pans, deja):
    """Arbitrer les surfaces communes aux deux versants avant le calepinage."""
    index = geos.STRtree([p.sol for p in pans])
    rencontres = 0
    for i, p in enumerate(pans):
        for j in index.query(p.sol):
            if j >= i:
                continue
            q = pans[j]
            commun = p.sol.intersection(q.sol)
            if commun.area < .000025:
                continue
            dz = q.z - p.z
            # Une peau commune ne reçoit qu'un seul pureau. Priorité à la V30.
            if geos.get_coordinates(commun).size and np.max(
                    np.abs(geos.get_coordinates(commun) @ dz[:2] + dz[2])) < .002:
                (q if p.code in deja else p).reserves.append(commun)
                rencontres += 1
                continue
            for bas, haut, diff in ((p, q, dz), (q, p, -dz)):
                # Conserver la sous-couverture sous les saillies. Dégager seulement
                # la zone où l'épaisseur nouvelle rencontrerait l'autre versant.
                marge = .016/bas.n[2] + .002
                masque = bande(commun.bounds, diff, 0., marge)
                if not masque.is_empty:
                    recoupe = commun.intersection(masque)
                    if recoupe.area > .000025:
                        bas.reserves.append(recoupe)
                        rencontres += 1
    return rencontres


def repertorier(releves, deja, plis, protections):
    pans = []
    fiches = {}
    for nom, doc in sorted(releves.items()):
        code = ident(nom)
        if not code:
            continue
        fiche = fiches[code] = dict(source=nom, pans=0, zinc_m2=0., ardoise_m2=0.,
                                   joints_debout=(code in plis or 'Zinc • plis des joints' in doc['mat']),
                                   pureau_V30=code in deja,
                                   lucarnes_sens_retabli=0, hors_plan_m2=0.)
        lot = []
        for _, m, aire, nz, sommets in doc['faces']:
            mat = doc['mat'][m]
            if mat.startswith('Zinc • patine des toits') and nz > 0:
                fiche['zinc_m2'] += aire
                continue
            if 'ardoise' not in mat.lower() or not .28 < abs(nz) < .99:
                continue
            x = np.asarray(sommets)
            # Les planches de rive du générateur d'origine font 28 cm de large.
            longueur = np.linalg.norm(x - np.roll(x, 1, axis=0), axis=1).max()
            if aire < .295*longueur or (nz < 0 and (not code.isdecimal() or abs(nz+.6977) > .002)):
                continue
            pan = Pan(code, x)
            if pan.erreur > .001:
                # Conserver la texture du support sur les remplis non plans de la nef.
                fiche['hors_plan_m2'] += aire
                continue
            if pan.sol.area < .001:
                continue
            fiche['lucarnes_sens_retabli'] += int(nz < 0)
            for voisin in lot:
                if (np.max(np.abs((x - voisin.o) @ voisin.n)) < .001
                        and voisin.n @ pan.n > .999999 and voisin.sol.distance(pan.sol) < .01):
                    voisin.sol = geos.union(voisin.sol, pan.sol, grid_size=.0001)
                    break
            else:
                lot.append(pan)
        for pan in lot:
            fiche['ardoise_m2'] += float(pan.sol.area / pan.n[2])
            # V57 : demi-croupe 080, retour 043 et auvent 039. V38 et V49 :
            # pans du logis des Fanils et de Saint-Pierre déjà taillés.
            for nuage in protections.get(code, ()):
                pres = nuage[np.abs((nuage-pan.o) @ pan.n) < .035]
                x, y, X, Y = pan.sol.bounds
                pres = pres[(pres[:, 0] > x-.45) & (pres[:, 0] < X+.45) &
                            (pres[:, 1] > y-.45) & (pres[:, 1] < Y+.45)]
                if len(pres) < 3:
                    continue
                # Garder les décrochements réels de l'ouvrage V38. Une enveloppe
                # convexe relierait ses deux ailes et priverait le fond de cour
                # d'ardoises. Aucun pont au-delà de la diagonale d'une plaque.
                points = geos.MultiPoint(np.unique(np.round(pres[:, :2], 4), axis=0))
                triangles = geos.get_parts(geos.delaunay_triangles(points))
                if triangles.size:
                    coords = geos.get_coordinates(triangles).reshape(-1, 4, 2)
                    longueurs = np.linalg.norm(np.diff(coords, axis=1), axis=2)
                    proches = triangles[longueurs.max(axis=1) < .45]
                    if proches.size:
                        masque = geos.coverage_union_all(proches).buffer(.006)
                        if masque.area > .0001:
                            pan.reserves.append(masque)
        fiche['pans'] = len(lot)
        pans.extend(lot)
    contacts = joints(pans, deja)
    return fiches, pans, contacts


class Taille:
    def __init__(self):
        self.vertices = []
        self.facettes = []
        self.indices = []
        self.pieces = 0
        self.aire = 0.
        self.miettes = 0

    def face(self, indices, ton):
        self.facettes.append(indices)
        self.indices.append(ton)

    def ardoise(self, pan, q, haut, pas, ep, ton):
        # Le chef de tête s'appuie sur le support. Les chants et le chef de
        # base ferment la peau visible sans doubler la sous-face de la volige.
        q = [a for a, b in zip(q, q[-1:]+q[:-1]) if math.dist(a, b) > .00045]
        if len(q) < 3:
            self.miettes += 1
            return
        aire = .5*sum(x*b-a*y for (x, y), (a, b) in zip(q, q[1:]+q[:1]))
        if abs(aire) < .00008:
            self.miettes += 1
            return
        if aire < 0:
            q.reverse()
        p = self.vertices
        haut_ids, bas_ids = [], []
        for x, y in q:
            h = ep*(haut-y)/pas
            bas_ids.append(len(p))
            p.append(pan.monde(x, y, 0.))
            if h > .00008:
                p.append(pan.monde(x, y, h))
            haut_ids.append(len(p)-1)
        if haut_ids == bas_ids:
            del p[bas_ids[0]:]
            self.miettes += 1
            return
        self.face(haut_ids, ton)
        for i in range(len(q)):
            a, b = haut_ids[i-1], haut_ids[i]
            c, d = bas_ids[i-1], bas_ids[i]
            if a != c or b != d:
                self.face([b, a] + ([c] if a != c else []) + ([d] if b != d else []), 3)
        self.pieces += 1
        self.aire += abs(aire)

    def versant(self, pan, pose, rng, largeur, pas):
        # Les quatre chants sont taillés sur les limites réelles du pan, y
        # compris autour des retraits. Le nombre entier de lits évite une
        # dernière rangée réduite à quelques millimètres sous le faîtage.
        for forme in morceaux(pose):
            x, y, X, Y = forme.bounds
            if Y-y < .03 or X-x < .03:
                continue
            n = max(1, round((Y-y)/pas))
            h = (Y-y)/n
            col = np.arange(-1, math.ceil((X-x)/largeur))
            j = np.arange(n)
            minx = x + (col[None, :] + (j[:, None] % 2)*.5) * largeur
            miny = np.broadcast_to((y+j*h)[:, None], minx.shape).ravel()
            minx = minx.ravel()
            minx = minx+.00125
            maxx = minx+largeur-.0025
            maxy = miny+h
            miny = miny+.0011
            boites = geos.box(minx, miny, maxx, maxy)
            geos.prepare(forme)
            pleines = geos.covers(forme, boites)
            limites = (~pleines) & geos.intersects(forme, boites)
            for i in np.flatnonzero(pleines):
                a, b, c, d = map(float, (minx[i], miny[i], maxx[i], maxy[i]))
                self.ardoise(pan, [(a,b), (c,b), (c,d), (a,d)], d, h,
                             rng.uniform(.009, .0128), rng.choice(TONS))
            for i, coupe in zip(np.flatnonzero(limites), geos.intersection(boites[limites], forme)):
                ep, ton = rng.uniform(.009, .0128), rng.choice(TONS)
                for morceau in morceaux(coupe):
                    # Une réserve entièrement incluse dans une cellule est rare
                    # mais ne doit jamais être bouchée par un n-gone Blender.
                    if morceau.interiors:
                        parties = morceaux(geos.constrained_delaunay_triangles(morceau))
                    else:
                        parties = (morceau,)
                    for morceau_local in parties:
                        q = list(morceau_local.exterior.coords)[:-1]
                        self.ardoise(pan, q, float(maxy[i]), h, ep, ton)

    def livrer(self, coll, nom, mats, source):
        import bpy
        if not self.facettes:
            return
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.vertices, [], self.facettes)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', np.asarray(self.indices, dtype=np.int32))
        if me.validate():
            raise ValueError('Maillage de couverture à revoir sur '+source)
        me.update()
        obj = bpy.data.objects.new(nom, me)
        obj['Support V58'] = source
        obj['Ouvrage'] = 'Détails extérieurs restitués, sans modification des supports liés'
        if self.pieces:
            obj['Ardoises taillées'] = self.pieces
        coll.objects.link(obj)


def tailler(releves, deja, plis, protections, livrer):
    fiches, pans, contacts = repertorier(releves, deja, plis, protections)
    groupes = defaultdict(list)
    for pan in pans:
        groupes[pan.code].append(pan)
    for code, fiche in fiches.items():
        if code in deja or not groupes[code]:
            continue
        taille = Taille()
        rng = random.Random('Ardoisiers du Mont V59 '+code)
        largeur = rng.uniform(.226, .235)
        pas = rng.uniform(.139, .145)
        if code == 'Auvent 013':
            largeur, pas = .192, .112
        net = 0.
        for pan in groupes[code]:
            zone = pan.local().buffer(-.009, join_style='mitre')
            net += zone.area
            taille.versant(pan, zone, rng, largeur, pas)
        fiche.update(surface_utile_m2=net, surface_posee_m2=taille.aire,
                     largeur_mm=round(1000*largeur), pureau_cible_mm=round(1000*pas),
                     ardoises=taille.pieces, chutes_ecartees=taille.miettes,
                     faces=len(taille.facettes))
        if taille.aire > net + .005:
            raise ValueError('Dépassement de surface sur '+code)
        if taille.pieces:
            livrer(taille, code, fiche['source'])
    for fiche in fiches.values():
        for k in list(fiche):
            if k.endswith('_m2'):
                fiche[k] = round(fiche[k], 3)
    maisons = [f for code, f in fiches.items() if code.isdecimal()]
    def cumul(champ):
        return round(sum(f.get(champ, 0) for f in fiches.values()), 3)
    return dict(maisons=len(maisons), annexes=len(fiches)-len(maisons),
                annexes_ardoise_V59=sum(bool(f.get('ardoises')) for k, f in fiches.items()
                                        if not k.isdecimal()),
                maisons_ardoise_V59=sum(bool(f.get('ardoises')) for f in maisons),
                maisons_ardoise_V30=sum(f['pureau_V30'] for f in maisons),
                maisons_zinc_seul=sum(not f['pans'] and f['zinc_m2'] > 0 for f in maisons),
                maisons_zinc_et_ardoise=sum(f['pans'] > 0 and f['zinc_m2'] > 0 for f in maisons),
                maisons_sans_couverture=[f['source'] for f in maisons if
                    not (f.get('ardoises') or f['pureau_V30'] or (f['zinc_m2'] and f['joints_debout']))],
                zinc_sans_joints=[f['source'] for f in maisons if f['zinc_m2'] and not f['joints_debout']],
                versants_recenses=len(pans), raccords_decoupes=contacts,
                ardoises=cumul('ardoises'), faces=cumul('faces'),
                surface_utile_m2=cumul('surface_utile_m2'), surface_posee_m2=cumul('surface_posee_m2'),
                zinc_m2=cumul('zinc_m2'), pans_hors_plan_conserves_m2=cumul('hors_plan_m2'),
                details=fiches)


def nuage(obj):
    mat = np.asarray(obj.matrix_world)
    xyz = np.empty(3*len(obj.data.vertices), np.float32)
    obj.data.vertices.foreach_get('co', xyz)
    return xyz.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3]


def lever(scene, dg):
    releves, deja, plis = {}, set(), set()
    protections = defaultdict(list)
    for obj in scene.objects:
        if obj.hide_render or obj.type != 'MESH':
            continue
        nom = obj.name
        if nom.startswith('V30 • ') and 'Pureau à joints croisés' in nom:
            deja.add(nom.split(' • ')[1])
        elif nom.startswith('Joints debout • '):
            plis.add(nom.split(' • ')[1][:3])
        elif nom.startswith('V57 • Bourg • ') and nom.endswith(' • Couverture'):
            protections[nom.split(' • ')[2]].append(nuage(obj))
        elif nom == 'Les Fanils • Ardoises de la croupe':
            protections['107'].append(nuage(obj))
        elif nom.startswith(('V49 • 09 · Saint-Pierre', 'V49 • 10 · Saint-Pierre',
                             'V49 • 11 · Saint-Pierre')):
            protections['Saint-Pierre, nef'].append(nuage(obj))
        if not ident(nom):
            continue
        e = obj.evaluated_get(dg)
        xyz = nuage(e)
        mat = [a.material.name if a.material else '' for a in e.material_slots]
        faces = []
        for f in e.data.polygons:
            m = f.material_index
            if not ('ardoise' in mat[m].lower() or mat[m].startswith('Zinc • patine')):
                continue
            if f.area < .05:
                continue
            p = xyz[list(f.vertices)]
            q = p - p[0]
            n = np.cross(q, np.roll(q, -1, axis=0)).sum(axis=0)
            a = np.linalg.norm(n)/2
            if a > .05 and abs(n[2]) > .24*a:
                faces.append((f.index, m, float(a), float(n[2]/(2*a)), p))
        releves[nom] = dict(mat=mat, faces=faces)
    return releves, deja, plis, protections


def lichen(m):
    """Patine dispersée sur quelques pans, en coordonnées métriques continues."""
    p = m.copy()
    p.name = 'V59 • Schiste piqué • ' + m.name.split(' • ')[-1]
    t = p.node_tree
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    pos = next(n for n in t.nodes if n.bl_idname == 'ShaderNodeNewGeometry').outputs['Position']
    def noeud(typ, titre, x, y):
        n = t.nodes.new('ShaderNode'+typ)
        n.label, n.location = titre, (x, y)
        return n
    bruit = noeud('TexNoise', 'Colonies sur les ardoises', -710, -1200)
    t.links.new(pos, bruit.inputs['Vector'])
    bruit.inputs['Scale'].default_value = 5.4
    bruit.inputs['Detail'].default_value = 6
    bruit.inputs['Roughness'].default_value = .68
    poids = noeud('MapRange', 'Frange du lichen', -424, -1190)
    poids.clamp = True
    t.links.new(bruit.outputs['Fac'], poids.inputs['Value'])
    poids.inputs['From Min'].default_value = .602
    poids.inputs['From Max'].default_value = .66
    poids.inputs['To Max'].default_value = .60
    cuivre = noeud('MixRGB', 'Ocre et gris ardoise', 80, -1180)
    t.links.new(poids.outputs['Result'], cuivre.inputs[0])
    t.links.new(bs.inputs['Base Color'].links[0].from_socket, cuivre.inputs[1])
    cuivre.inputs[2].default_value = (.296, .169, .031, 1.)
    t.links.new(cuivre.outputs[0], bs.inputs['Base Color'])
    return p


def argile(nom, base, ton):
    m = base.copy()
    m.name = 'V59 • '+nom
    t = m.node_tree
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    n = t.nodes.new('ShaderNodeMixRGB')
    n.location = (50, -1170)
    n.inputs[0].default_value = .78
    t.links.new(bs.inputs['Base Color'].links[0].from_socket, n.inputs[1])
    m.diffuse_color = n.inputs[2].default_value = (*ton, 1.)
    t.links.new(n.outputs[0], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .81
    return m


def souches(obj, coll, table, budget):
    """Augmenter les souches présentes sans déplacer, supprimer ni ajouter de conduits."""
    xyz = nuage(obj)
    mats = [a.material.name for a in obj.material_slots]
    mitrons, futs = [], []
    for f in obj.data.polygons:
        if len(f.vertices) != 4:
            continue
        mat = mats[f.material_index]
        if mat not in ('Silhouette • mitrons de terre cuite', 'Silhouette • brique des souches'):
            continue
        q = xyz[list(f.vertices)]
        if np.ptp(q[:, 2]) > .0001:
            continue
        if np.cross(q[1]-q[0], q[3]-q[0])[2] < 0:
            q = q[::-1]
        # Les prismes de la série Silhouette n'ont qu'une face horizontale.
        (mitrons if 'mitrons' in mat else futs).append(q)
    t = Taille()
    def contour(q):
        v = list(range(len(t.vertices), len(t.vertices)+4))
        t.vertices.extend(q)
        return v

    def raccord(a, b, m):
        for j in range(4):
            t.face([a[j-1], a[j], b[j], b[j-1]], m)

    for q in mitrons:
        o = q.mean(axis=0)
        def bague(k, dz):
            return contour(o + (q-o)*k + [0, 0, dz])
        a = bague(.997, -.007)
        b = bague(1.078, .025)
        c = bague(1.032, .039)
        d = bague(.77, .039)
        e = bague(.74, .001)
        raccord(a, b, 0)
        raccord(b, c, 1)
        raccord(c, d, 1)
        raccord(d, e, 2)
        t.face(e, 2)
    rng = random.Random(590133)
    # Deux longueurs de brique alternent aux angles de chaque assise.
    cotes = []
    for q in futs:
        for j in range(4):
            p = q[j-1]
            L = np.linalg.norm(q[j]-p)
            if L < .25:
                continue
            u = (q[j]-p)/L
            cotes.append((p, u, np.array([u[1], -u[0], 0.]), L, j))
    maxi = sum(math.ceil(L/.229)+1 for _, _, _, L, _ in cotes)
    lits = min(14, max(0, (budget-len(t.facettes))//max(1, 5*maxi)))
    briques = 0
    for p, u, n, L, j in cotes:
        for rang in range(lits):
            y = .073*(rang+1)
            debut = -.1145 * ((j+rang) % 2)
            while debut < L:
                a, b = max(0, debut)+.004, min(L, debut+.229)-.004
                debut += .229
                if b-a < .035:
                    continue
                ep = rng.uniform(.005, .009)
                def brique(r, z):
                    return contour([p+u*k+n*prof-[0, 0, z] for k, prof in
                                    ((a, 0), (a, r), (b, r), (b, 0))])
                bas = brique(ep, y)
                haut = brique(ep, y-.064)
                m = rng.choice((1, 3, 3, 3, 4, 4, 5, 5))
                for i in range(1, 4):
                    t.face([bas[i-1], bas[i], haut[i], haut[i-1]], m)
                t.face(haut, m)
                t.face(bas[::-1], m)
                briques += 1
    ref = table['Rouille']
    tons = [argile('Terre cuite', ref, (.302, .113, .052)),
            argile('Brique rousse', ref, (.213, .084, .053)),
            table['Noir'],
            argile('Brique grisée', ref, (.152, .077, .057)),
            argile('Brique rose', ref, (.209, .097, .073)),
            argile('Brique cuite', ref, (.136, .061, .041))]
    t.livrer(coll, 'V59 • Bourg • Mitrons et assises de couronnement', tons, obj.name)
    return dict(futs_brique=len(futs), assises=lits, briques=briques,
                mitrons=len(mitrons), faces=len(t.facettes))


def construire(s, coll):
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    releves, deja, plis, protections = lever(s, dg)
    table = {m.name.removeprefix('Rue 30 • '): m for m in bpy.data.materials if m.name.startswith('Rue 30 • ')}
    schistes = [table[n] for n in NUANCES]
    anciens = [lichen(m) for m in schistes]
    def livrer(taille, code, source):
        # Interprétation de l'exposition par bâti. Les bandes de lichen
        # traversent les joints sans se répéter à chaque ardoise.
        patine = code in ('Mairie', 'Artichaut', 'Saint-Pierre, nef', 'Saint-Pierre, clocher')
        patine |= code.isdecimal() and int(code) % 5 in (1, 2)
        taille.livrer(coll, 'V59 • '+code+' • Ardoises du bourg',
                      anciens if patine else schistes, source)
    r = tailler(releves, deja, plis, protections, livrer)
    r['souches'] = souches(s.objects[CHEMINEES], coll, table, 994000-r['faces'])
    r['faces_ensemble'] = r['faces'] + r['souches']['faces']
    r['conserves'] = ['Chœur de Saint-Pierre et ses quatre pans dédiés',
                      'Chapelle Saint-Aubert et couverture dédiée',
                      'Joints debout du zinc, rives, gouttières, faîtages et descentes',
                      'Pans déjà couverts de la Grande Rue, des Fanils et du côté de la sente']
    if r['maisons'] != 76 or r['maisons_sans_couverture'] or r['zinc_sans_joints']:
        raise ValueError('Périmètre de couverture V58 inattendu : '+str(r['maisons_sans_couverture']))
    return r

