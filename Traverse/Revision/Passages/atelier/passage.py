"""Contrôle local de la montée, sans modification des données de la scène.

Appeler verifier(scene, noms) après la mise à jour des objets. Les deux maillages
d'origine sont inclus automatiquement. L'argument facultatif scripts désigne
le dossier de navigation contenant guide.npz, bourg.npz et bourg_nav.py.
"""
from pathlib import Path
import runpy

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

MURETS = "Murets, terrasses et garde-corps"
SOL = "Pavés et marches • réseau public"
DEBUT, FIN = 23900, 30500
NIVEAUX = (.28, .53, 1.17, 1.63, 1.88)
GARDE, PIED = .30, .15
MARCHE, TETE = .245, 1.90
EPS, PORTEE = .00001, 2.
HAUT, BAS = (0., 0., 1.), (0., 0., -1.)


def lire(bloc, attribut, nombre, dtype):
    a = np.empty((len(bloc), nombre), dtype=dtype)
    bloc.foreach_get(attribut, a.ravel())
    return a


def construire(objets, limites):
    """Triangles évalués en coordonnées monde, y compris les masques de dépose."""
    points, indices, plages = [], [], []
    depart = 0
    for o in objets:
        if o.type != "MESH":
            raise TypeError(o.name + " doit être un maillage.")
        mat = np.asarray(o.matrix_world)
        m = o.data
        if not len(m.vertices):
            continue
        co = lire(m.vertices, "co", 3, "f") @ mat[:3, :3].T + mat[:3, 3]
        faces = lire(m.loop_triangles, "vertices", 3, "i")
        # Ne rejeter une face que si tous ses sommets sont du même côté.
        valides = np.ones(len(faces), bool)
        for j, (lo, hi) in enumerate(zip(*limites)):
            a = co[:, j][faces]
            valides &= (a.max(1) >= lo) & (a.min(1) <= hi)
        if not valides.any():
            continue
        sommets, rep = np.unique(faces[valides].ravel(), return_inverse=True)
        points.append(co[sommets])
        indices.append(rep.reshape(-1, 3).astype("i") + depart)
        depart += len(sommets)
        plages.append((o.name, len(indices[-1])))
    if not points:
        return None, {}
    v, f = np.concatenate(points), np.concatenate(indices)
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True), dict(plages)


def distance(arbre, origines, sens, portee):
    if arbre is None:
        return np.full(len(origines), np.nan)
    ray = arbre.ray_cast
    points = np.asarray(origines).tolist()
    if isinstance(sens, tuple):
        return np.asarray([ray(o, sens, portee)[3] for o in points], dtype=float)
    return np.asarray([ray(o, d, portee)[3] for o, d in zip(points, sens.tolist())], dtype=float)


def lateral(arbre, parcours, normales):
    """Portée libre mesurée jusqu'au premier parement, limitée à deux mètres."""
    profils = {}
    for nom, signe in (("gauche", 1), ("droite", -1)):
        for h in NIVEAUX:
            d = distance(arbre, parcours+(0, 0, h), normales*signe, PORTEE)
            presents = np.isfinite(d)
            j = int(np.nanargmin(d)) if presents.any() else None
            profils[f"{nom}_{h:.2f}"] = dict(
                min_m=round(float(d[j]), 6) if j is not None else None,
                indice=j+DEBUT if j is not None else None,
                impacts=int(presents.sum()), sous_garde=int((d < GARDE-EPS).sum()))
    return profils


def verticaux(arbre, positions):
    # Comme passages.cpp, tolérer les marches jusqu'à 24,5 cm. Éviter de
    # compter deux fois les contacts dans la tolérance numérique de 10 µm.
    d = distance(arbre, positions+(0, 0, MARCHE+EPS), HAUT, TETE-MARCHE-2*EPS)
    return np.isfinite(d)


def liaisons(arbre, departs, arrivees, hauteurs):
    """Traversées horizontales ou obliques entre échantillons consécutifs."""
    masque = np.zeros(len(departs), bool)
    if arbre is None:
        return masque
    v = arrivees - departs
    l = np.linalg.norm(v, axis=1)
    directions = v / np.maximum(l, EPS)[:, None]
    for h in hauteurs:
        d = distance(arbre, departs+(0, 0, h), directions, float(l.max())+EPS)
        masque |= (d <= l+EPS) & (l > EPS)
    return masque


def couloir(p, d):
    """Gabarit transversal à chaque pas et quatre rubans reliant ses bords."""
    bas = (0., 0., MARCHE+EPS)
    haut = (0., 0., TETE-EPS)
    a, b = p-GARDE*d, p+GARDE*d
    v = np.stack((a+bas, b+bas, b+haut, a+haut), axis=1).reshape(-1, 3)
    rectangles = np.arange(len(v)).reshape(-1, 4)
    g = rectangles[:-1].ravel()
    h = np.roll(rectangles[:-1], -1, axis=1).ravel()
    rubans = np.stack((g, h, h+4, g+4), axis=1)
    q = np.concatenate((rectangles, rubans))
    f = q[:, [(0, 1, 2), (0, 2, 3)]].reshape(-1, 3)
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def controles(arbre, p, normales, gabarit, plages):
    lat = lateral(arbre, p, normales)
    vert, segments = np.zeros(len(p), bool), np.zeros(len(p)-1, bool)
    for ecart in (-GARDE, -PIED, 0., PIED, GARDE):
        q = p + ecart*normales
        vert |= verticaux(arbre, q)
        segments |= liaisons(arbre, q[:-1], q[1:], NIVEAUX)
    # Les coupes entières détectent aussi les lisses fines entre les faisceaux.
    chevauchements = [] if arbre is None else gabarit.overlap(arbre)
    sections, rubans = set(), set()
    objets = set()
    limites = np.cumsum(list(plages.values()))
    for i, j in chevauchements:
        q = i//2
        if q < len(p):
            sections.add(int(q+DEBUT))
        else:
            rubans.add(int((q-len(p))//4+DEBUT))
        objets.add(list(plages)[int(np.searchsorted(limites, j, side="right"))])
    alertes = int(vert.sum()+segments.sum()+len(sections)+len(rubans)) + sum(r["sous_garde"] for r in lat.values())
    return dict(lateraux=lat, stations_bloquees=int(vert.sum()),
                gabarits_coupes=len(sections), liaisons_coupees=len(rubans),
                exemples_gabarits=sorted(sections)[:12], exemples_liaisons=sorted(rubans)[:12],
                objets_gabarit=sorted(objets),
                segments_coupes=int(segments.sum()), alertes=alertes,
                indices_stations=(DEBUT+np.flatnonzero(vert)[:12]).tolist(),
                indices_segments=(DEBUT+np.flatnonzero(segments)[:12]).tolist())


def appuis(pavage, ajouts, p, normales):
    resultats = {}
    for decalage in (-PIED, 0., PIED):
        departs = p + normales*decalage + (0., 0., MARCHE+EPS)
        d0 = distance(pavage, departs, BAS, 2*(MARCHE+EPS))
        d1 = distance(ajouts, departs, BAS, 2*(MARCHE+EPS))
        d = np.fmin(d0, d1)
        ecarts = np.abs(MARCHE+EPS-d)
        ecarts0 = np.abs(MARCHE+EPS-d0)
        delta = d0-d
        resultats[f"{decalage:+.2f}"] = dict(
            absents=int(np.isnan(d).sum()), absents_pavage=int(np.isnan(d0).sum()),
            indices_absents=(DEBUT+np.flatnonzero(np.isnan(d))[:12]).tolist(),
            ecarts_abs_m_q50_q95_max=np.round(np.nanpercentile(ecarts,[50,95,100]),6).tolist() if np.isfinite(d).any() else None,
            ecarts_pavage_m_q50_q95_max=np.round(np.nanpercentile(ecarts0,[50,95,100]),6).tolist() if np.isfinite(d0).any() else None,
            releves_plus_1mm=int((delta > .001).sum()),
            relevement_max_m=round(float(np.nanmax(delta)),6) if np.isfinite(delta).any() else None)
    return resultats


def grille_bourg(scripts, limites):
    """Nœuds des deux couches du bourg, filtrés par le pilote de la visite."""
    b = runpy.run_path(str(scripts/"bourg_nav.py"))
    x0, y0, pas, n, tiles, blocks = [b[k] for k in ("x0","y0","pas","N","tiles","blocks")]
    lo, hi = limites
    ix = np.arange(max(0, int(np.ceil((lo[0]-x0)/pas))), min(b["W"], int((hi[0]-x0)/pas)+1))
    iy = np.arange(max(0, int(np.ceil((lo[1]-y0)/pas))), min(b["H"], int((hi[1]-y0)/pas)+1))
    t = tiles[iy[:, None]//n, ix//n]
    c = blocks[t, :, iy[:, None]%n, ix%n]
    i, j, k = np.where((c > 0) & (t[:, :, None] != 0))
    xyh = np.column_stack((x0+ix[j]*pas, y0+iy[i]*pas, (c[i, j, k]&65535)*.001))
    ok = (xyh[:, 2] >= lo[2]) & (xyh[:, 2] <= hi[2])
    # Appliquer entre autres le relais au pied de l'escalier du Châtelet.
    ok &= np.array([b["sol"](*p) is not None for p in xyh.tolist()])
    return xyh[ok], float(pas)


def grille(arbre, positions, pas, plages):
    cles, limites = list(plages), np.cumsum(list(plages.values()))
    conflits, exemples = {}, []
    if arbre is not None:
        for origine in (positions+(0., 0., MARCHE+EPS)).tolist():
            k = arbre.ray_cast(origine, HAUT, TETE-MARCHE-2*EPS)[2]
            if k is None:
                continue
            nom = cles[int(np.searchsorted(limites, k, side="right"))]
            conflits[nom] = conflits.get(nom, 0)+1
            if len(exemples) < 12:
                origine[2] -= MARCHE+EPS
                exemples.append([round(x, 5) for x in origine])
    return dict(pas_m=pas, positions=len(positions), obstacles=sum(conflits.values()),
                premieres_faces_par_objet=conflits, exemples_xyz=exemples)


def verifier(scene, noms, scripts=None):
    """Retourner des mesures sérialisables. Aucun chargement ni enregistrement."""
    if scene != bpy.context.scene:
        raise ValueError("Activer la scène à contrôler.")
    racine = Path(scripts) if scripts else Path(__file__).resolve().parent.parent/"scripts"
    with np.load(racine/"guide.npz") as source:
        p = source["chemin"][DEBUT:FIN].copy()
    assert p.shape == (FIN-DEBUT, 3) and np.isfinite(p).all()
    i = np.arange(len(p))
    t = p[np.minimum(i+12, len(p)-1)] - p[np.maximum(i-12, 0)]
    d = np.column_stack((-t[:, 1], t[:, 0], np.zeros(len(p))))
    assert np.all(np.linalg.norm(d, axis=1) > EPS)
    d /= np.linalg.norm(d, axis=1)[:, None]
    limites = np.stack([p.min(0)-5, p.max(0)+5])
    box = limites + [[0., 0., -1.], [0., 0., 2.]]
    points, pas = grille_bourg(racine, limites)
    dg = bpy.context.evaluated_depsgraph_get()
    extras = sorted(set(noms) - {MURETS, SOL})
    def objets(cibles):
        return construire([scene.objects[k].evaluated_get(dg) for k in cibles], box)
    mur, a = objets([MURETS])
    pave, b = objets([SOL])
    ajout, c = objets(extras)
    assert mur is not None and pave is not None
    if extras and ajout is None:
        raise ValueError("Les ajouts sont tous hors de la zone de contrôle.")
    gabarit = couloir(p, d)
    resultats = dict(
        debut=DEBUT, fin_exclue=FIN, positions=len(p),
        abscisse_horizontale_m=round(float(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).sum()),3),
        pas_horizontal_max_m=round(float(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).max()),6),
        pas_vertical_max_m=round(float(np.abs(np.diff(p[:,2])).max()),6),
        altitudes_relatives_m=NIVEAUX, garde_m=GARDE, appuis_distants_de_m=PIED,
        marche_m=MARCHE, tete_m=TETE, portee_laterale_m=PORTEE,
        triangles={**a,**b,**c}, maillages_ajoutes=extras,
        hors_zone_ou_vides=sorted(set(extras)-set(c)),
        murets=controles(mur,p,d,gabarit,a), pavage=controles(pave,p,d,gabarit,b),
        ajouts=controles(ajout,p,d,gabarit,c), appuis=appuis(pave,ajout,p,d),
        grille_limites_xyz_m=np.round(limites,5).tolist(),
        grille_ajouts=grille(ajout,points,pas,c))
    resultats["conforme"] = (not any(resultats[k]["alertes"] for k in ("murets","pavage","ajouts"))
                           and not any(v["absents"] for v in resultats["appuis"].values())
                           and not resultats["grille_ajouts"]["obstacles"])
    return resultats
