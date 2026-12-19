"""Mal Clos, F14. Rabattre le seul relief qui déborde de la couverture 062.

Le rampant et la chapelle Saint-Sébastien gardent leurs positions de la V62.
Les unités et les coordonnées de contrôle sont celles de la scène, en mètres.
"""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from commun import D, lire


TERRE = 'Versants et grève du Mont'
MAISON = '062   Maison'
# Relevé du rampant donnant sur la venelle. Le pan et sa pente sont relus
# dans le maillage réel pour ne pas dépendre de l'ordre des faces.
REPERE = np.array([97.41817, -45.55346, 20.95239])
GARDE = .19
# Le premier hit V63 de ces trois visées était le talus. Coordonnées des
# impacts suivants dans les ardoises V59, d'après V63/Controle/constats.json.
OEIL = np.array([91.55904, -52.26825, 19.26887])
ARDOISES = np.array([[99.5636, -48.0659, 19.9690],
                     [100.3204, -47.3231, 20.6148],
                     [98.7342, -48.5507, 19.4545]])


def sommets(o):
    v = np.empty((len(o.data.vertices), 3), np.float32)
    o.data.vertices.foreach_get('co', v.ravel())
    matrice = np.asarray(o.matrix_world)
    return v @ matrice[:3, :3].T + matrice[:3, 3]


def rampant(o):
    xyz = sommets(o)
    for f in o.data.polygons:
        if len(f.vertices) != 5:
            continue
        p = xyz[list(f.vertices)]
        if np.min(np.linalg.norm(p - REPERE, axis=1)) > .002:
            continue
        a = np.column_stack([p[:, :2], np.ones(len(p))])
        coeff = np.linalg.lstsq(a, p[:, 2], rcond=None)[0]
        if np.max(np.abs(coeff[:2] - [.25602, .61282])) < .001:
            assert np.max(np.abs(a @ coeff - p[:, 2])) < .0001
            return p[:, :2], coeff
    raise ValueError('Rampant de la maison 062 à vérifier')


def visibilite(arbre):
    coups = []
    for point in ARDOISES:
        v = point - OEIL
        distance = np.linalg.norm(v)
        hit = arbre.ray_cast(Vector(OEIL), Vector(v / distance), distance)[0]
        coups.append(None if hit is None else [round(x, 4) for x in hit])
    return coups


def fenetre(xyz, m):
    """Inclure les faces qui dépassent de la fenêtre, notamment le soubassement."""
    tri = np.empty((len(m.loop_triangles), 3), np.int32)
    m.loop_triangles.foreach_get('vertices', tri.ravel())
    zone = np.all((xyz > [89., -57., 10.]) & (xyz < [110., -41., 25.]), axis=1)
    local = tri[zone[tri].any(axis=1)]
    ids, index = np.unique(local.ravel(), return_inverse=True)
    return ids, index.reshape((-1, 3))


def arbre(p, index):
    return BVHTree.FromPolygons(p.tolist(), index.tolist(), all_triangles=True)


def mal_clos(a, sol):
    """Contrôler le support des marches, y compris là où il repose sur sa joue."""
    o = a.obj('Pavés et marches • réseau public')
    xyz = sommets(o)
    ids, index = fenetre(xyz, o.data)
    voie = arbre(xyz[ids], index)
    axes = {'w41665999', 'w71128589', 'w948645124', 'w948645125', 'w948645130'}
    bilan = {}
    for q in lire(D.parent/'Controle/reseau-apres.json')['voies']:
        if q['id'] not in axes:
            continue
        pts = np.array(q['xyz'])
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))]
        stations = np.linspace(0, d[-1], 1 + int(np.ceil(d[-1] / .10)))
        ligne = np.column_stack([np.interp(stations, d, t) for t in pts.T])
        t = np.gradient(ligne[:, :2], axis=0)
        normale = t[:, [1, 0]] * [-1, 1] / np.linalg.norm(t, axis=1)[:, None]
        marges = []
        for h in (0., -.31, .31):
            points = ligne.copy()
            points[:, :2] += h * normale
            points[:, 2] += 1.
            for p in points:
                v, k = Vector(p), Vector((0, 0, -1))
                dessus = voie.ray_cast(v, k, 2.)[0]
                terre = sol.ray_cast(v, k, 5.)[0]
                assert dessus is not None and abs(p[2] - 1. - dessus.z) < .15
                assert terre is not None and terre.z < dessus.z
                marges.append(dessus.z - terre.z)
        bilan[q['id']] = dict(sondes=len(marges), marge_min_m=round(min(marges), 4))
    assert axes == set(bilan)
    return bilan


def relever(sol, ardoises):
    bas = Vector((0, 0, -1))
    marges = []
    for x, y, z in ardoises:
        p = sol.ray_cast(Vector((x, y, 32.)), bas, 32.)[0]
        assert p is not None
        marges.append(z - p.z)
    return dict(sommets=len(marges), sous_le_relief=int(np.count_nonzero(np.array(marges) < 0)),
                marge_min_m=round(float(min(marges)), 5), intersections=visibilite(sol))


def plantations(a, contour, normales, plan):
    """Les points de plantation ne suivent pas le décaissement du terrain.

    Retirer uniquement les ancrages GN au-dessus du rampant et strictement
    dans son emprise. Les modèles de plantes et les modificateurs sont partagés.
    """
    import bmesh
    retraits = {}
    for nom in a.anciens:
        if not nom.startswith(('Graminées', 'Estran • Jardins')):
            continue
        o = a.obj(nom)
        if o is None or o.type != 'MESH' or o.data.edges or o.data.polygons:
            continue
        if not any(m.type == 'NODES' for m in o.modifiers):
            continue
        xyz = sommets(o)
        distances = xyz[:, :2] @ normales.T - np.sum(contour * normales, axis=1)
        hauteur = xyz[:, 2] - (xyz[:, :2] @ plan[:2] + plan[2])
        cible = (distances.max(axis=1) < -.02) & (hauteur > 0.) & (hauteur < .85)
        if not cible.any():
            continue
        mesh = a.local(nom).data
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bm.verts.ensure_lookup_table()
            plantes = [bm.verts[int(i)] for i in np.flatnonzero(cible)]
            bmesh.ops.delete(bm, geom=plantes, context='VERTS')
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.update()
        assert np.allclose(sommets(a.obj(nom)), xyz[~cible], atol=.00001, rtol=0)
        retraits[nom] = xyz[cible].round(4).tolist()
    return retraits


def construire(a):
    contour, plan = rampant(a.obj(MAISON))
    o = a.murs(TERRE)
    m = o.data
    xyz = sommets(o)
    # Garder les îlots UV. Tous les sommets superposés d'une même cellule
    # reçoivent la même limite d'altitude, sans toucher ni aux XY ni aux UV.
    ids, index = fenetre(xyz, m)
    p = xyz[ids]
    ardoises = sommets(a.obj('V59 • 062 • Ardoises du bourg'))
    avant = relever(arbre(p, index), ardoises)
    assert all(avant['intersections'])
    # Le contour est convexe. Chaque triangle projeté qui touche le rampant
    # doit demeurer sous son plan jusque dans les joints entre ardoises.
    d = np.roll(contour, -1, axis=0) - contour
    normales = np.stack((d[:, 1], -d[:, 0]), axis=1)
    normales /= np.linalg.norm(normales, axis=1)[:, None]
    if np.dot(normales[0], contour.mean(0) - contour[0]) > 0:
        normales *= -1
    dist = (p[:, :2] @ normales.T) - np.sum(contour * normales, axis=1)
    concerne = (dist[index].min(axis=1) <= .01).all(axis=1)
    assert concerne.any()
    dedans = np.unique(index[concerne])
    hauteur = p[:, :2] @ plan[:2] + plan[2]
    retrait = p[:, 2] - hauteur + GARDE
    a_baisser = dedans[retrait[dedans] > 0]
    assert len(a_baisser)
    selection = {tuple(v) for v in p[a_baisser]}
    touches = [i for i, v in enumerate(p) if tuple(v) in selection]
    assert np.all(p[touches] > [94., -50.5, 18.]) and np.all(p[touches] < [102.6, -45.5, 22.])
    assert retrait[touches].max() < .96
    inv = o.matrix_world.inverted()
    for i in touches:
        m.vertices[int(ids[i])].co = inv @ Vector((*p[i, :2], hauteur[i] - GARDE))
    m.update()
    apres = sommets(o)[ids]
    assert np.max(np.abs(apres[:, :2] - p[:, :2])) < .00005
    marge = hauteur[dedans] - apres[dedans, 2]
    assert marge.min() > GARDE - .00005
    sol = arbre(apres, index)
    fin = relever(sol, ardoises)
    assert not any(fin['intersections']) and fin['sous_le_relief'] == 0
    retraits = plantations(a, contour, normales, plan)
    return dict(objet=TERRE, reference=MAISON, sommets=len(touches),
                points=len(selection), retrait_max_m=round(float(retrait[touches].max()), 4),
                garde_min_m=round(float(marge.min()), 4),
                avant=avant, apres=fin, venelle=mal_clos(a, sol),
                ancrages_retires=retraits, nombre_plantes=sum(map(len, retraits.values())))
