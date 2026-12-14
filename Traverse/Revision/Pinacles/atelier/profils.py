"""Écarts de l'enveloppe des pinacles avec les sections Drones-Center.

Deux maillages triangulés, avant et après intervention, sont fournis en NPZ
(champ triangles, forme N×3×3, coordonnées monde de Blender). Il faut un
tableau d'axes unique pour les trois géométries, avec les colonnes id,x,y,z.
Le relevé drone est recalé par le même transformateur que mesurer.py.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


# Altitude de départ, rayon de recherche (m). Départs au-dessus des éléments
# voisins tels que la balustrade haute, le garde-corps et les arcs-boutants.
LIMITES = {
    "I": (107.15, .72),
    "M": (102., .80),
    "A": (102.5, .75),
    "E": (102., 1.10),
    "T": (102.4, 1.65),
    "R": (91.85, .80),
    "C": (91.85, .80),
}
NOMS = ("releve", "avant", "apres")
PAS_Z, N, RETRAIT = .10, 48, .05


def famille(nom):
    if nom == "E03":
        return "T"
    if nom.startswith("M03"):
        return "A"
    if nom in ("R09", "R10"):
        return "C"
    return nom[0]


def sha256(fichier):
    with fichier.open("rb") as flux:
        return hashlib.file_digest(flux, "sha256").hexdigest()


def sommets(fichier):
    with fichier.open(encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    axes = {r["id"]: np.array([r[c] for c in "xyz"], dtype=float) for r in lignes}
    noms = {f"{prefixe}{i:02d}" for prefixe in "IMER" for i in range(1, 11)}
    assert set(axes) == (noms - {"I03", "M03"}) | {"M03+1", "M03-1"}
    assert len(axes) == len(lignes)
    return axes


def sous_ensemble(triangles, mini, maxi, centre, rayon, bas):
    """Écarter seulement les triangles dont la boîte n'atteint pas le cylindre."""
    x, y, z = centre
    ok = ((mini[:, 0] <= x+rayon) & (maxi[:, 0] >= x-rayon)
          & (mini[:, 1] <= y+rayon) & (maxi[:, 1] >= y-rayon)
          & (mini[:, 2] < z) & (maxi[:, 2] >= bas))
    tri = triangles[ok].astype(float)
    tri[:, :, :2] -= centre[:2]
    return tri, mini[ok, 2], maxi[ok, 2]


def coupe(tri, z):
    """Intersection du plan horizontal et des triangles traversés à cette cote."""
    # Intervalle semi-ouvert sur z. En cas de lit horizontal commun à deux
    # pierres, on lit le départ de l'assise haute. Doublons sans incidence.
    au_dessus = tri[:, :, 2] > z
    traversent = au_dessus != np.roll(au_dessus, 1, axis=1)
    a = tri[traversent]
    b = np.roll(tri, 1, axis=1)[traversent]
    t = (z-a[:, 2])/(b[:, 2]-a[:, 2])
    return (a[:, :2] + t[:, None]*(b[:, :2]-a[:, :2])).reshape(-1, 2, 2)


def rayons(segments, directions, limite):
    """Dernière peau sur les demi-droites issues de l'axe, dans un rayon fixé.

    L'intersection vérifie a+t(b-a) = r u avec t dans [0, 1] et 0 < r ≤ limite.
    Une saillie séparée du noyau dans le plan, par exemple un crochet ou une
    colonnette, peut donc donner le rayon mesuré. Aucun remplissage des lacunes.
    """
    x, y = directions.T[:, :, None]
    a = segments[:, 0]
    d = segments[:, 1] - a
    den = x*d[:, 1] - y*d[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (a[:, 0]*y-a[:, 1]*x) / den
        r = (a[:, 0]*d[:, 1]-a[:, 1]*d[:, 0]) / den
    valide = ((np.abs(den) > 1.e-12) & (t >= -1.e-9) & (t <= 1.+1.e-9)
              & (r > 0) & (r <= limite))
    resultats = np.max(r, axis=1, where=valide, initial=0.)
    resultats[resultats == 0] = np.nan
    return resultats


def profils(axes, triangles):
    if triangles.ndim != 3 or triangles.shape[1:] != (3, 3):
        raise ValueError("Les triangles doivent être au format N × 3 × 3.")
    if not np.isfinite(triangles).all():
        raise ValueError("Coordonnées non finies.")
    mini, maxi = triangles.min(axis=1), triangles.max(axis=1)
    angles = [2*np.pi*(np.arange(N)+p*.5)/N for p in (0, 1)]
    directions = [np.column_stack((np.cos(a), np.sin(a))) for a in angles]
    valeurs = []
    for nom, centre in axes.items():
        bas, limite = LIMITES[famille(nom)]
        tri, zmin, zmax = sous_ensemble(triangles, mini, maxi, centre, limite, bas)
        for i in range(1 + int(np.floor((centre[2]-RETRAIT-bas)/(PAS_Z/2)))):
            z = round(bas + i*(PAS_Z/2), 4)
            intersectes = tri[(zmin <= z) & (zmax > z)]
            segments = coupe(intersectes, z)
            r = rayons(segments, directions[i % 2], limite)
            valeurs.append((nom, i % 2, z, r))
    return valeurs


def bilan(r):
    """Comparer uniquement les rayons rencontrant une surface dans les trois cas."""
    a = r.reshape(-1, 3)
    bonne = np.isfinite(a).all(axis=1)
    communs = a[bonne]
    d = np.abs(communs[:, 1:] - communs[:, :1])
    sans = (~np.isfinite(a)).sum(0)
    m = dict(total=len(a), communs=len(d))
    m.update({"sans_"+nom: int(s) for nom, s in zip(NOMS, sans)})
    for j, nom in enumerate(NOMS[1:]):
        valeurs = d[:, j]
        for seuil in (5, 10, 20):
            m[f"{nom}_sup_{seuil}cm"] = int((valeurs > seuil/100).sum())
        for q, nomq in ((.5, "mediane"), (.9, "p90"), (1., "max")):
            m[f"{nom}_{nomq}_m"] = round(float(np.quantile(valeurs, q)), 6) if len(d) else None
    m["diminutions"] = int((d[:, 1] < d[:, 0]-1.e-6).sum())
    m["augmentations"] = int((d[:, 1] > d[:, 0]+1.e-6).sum())
    return m


def tableau(dest, lignes):
    with dest.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(lignes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def comparer(axes, geos, dossier, empreintes):
    # Une seule géométrie complète en mémoire à la fois.
    donnees, cles = [], None
    for lot in geos:
        coupes = profils(axes, lot)
        cle = [(a, i, z) for a, i, z, _ in coupes]
        if cles is None:
            cles = cle
        assert cles == cle
        donnees.append(np.stack([r for *_, r in coupes]))
        del lot
    assert len(donnees) == len(NOMS)
    mesures = np.stack(donnees, axis=-1)
    ids = np.array([a for a, _, _ in cles])
    grilles = np.array([i for _, i, _ in cles])
    hauteurs = np.array([z for _, _, z in cles])
    familles = np.array([famille(a) for a in ids])
    dossier.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(dossier/"radiales.npz", id=ids, grille=grilles, z=hauteurs,
                        rayons_m=mesures, colonnes=np.array(NOMS))
    lignes, documents = [], {}
    for i, grille in enumerate(("initiale", "decalee")):
        sel = (grilles == i)
        documents[grille] = dict(ensemble=bilan(mesures[sel]), familles={})
        for f in LIMITES:
            u = sel & (familles == f)
            documents[grille]["familles"][f] = bilan(mesures[u])
        for a in axes:
            u = sel & (ids == a)
            lignes.append(dict(grille=grille, id=a, groupe=famille(a),
                               z_min=hauteurs[u].min(), z_max=hauteurs[u].max(),
                               coupes=int(u.sum()), **bilan(mesures[u])))
    tableau(dossier/"radiales-par-pinacle.csv", lignes)
    tableau(dossier/"radiales-par-coupe.csv", [
        dict(grille=("initiale", "decalee")[i], id=a, z=z, **bilan(r))
        for (a, i, z), r in zip(cles, mesures)])
    rapport = dict(sha256=empreintes, pas_vertical_m=PAS_Z, directions=N,
                   angle_decalage_deg=180/N, hauteur_decalage_m=PAS_Z/2,
                   retrait_sommet_m=RETRAIT, z_min_et_rayon_m=LIMITES, **documents)
    (dossier/"radiales.json").write_text(json.dumps(rapport, ensure_ascii=False,
                                             indent=2, allow_nan=False)+"\n", encoding="utf-8")
    return documents


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("glb", "recalage", "axes", "avant", "apres", "sortie"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    from mesurer import triangles

    def lots():
        yield triangles(args.glb, args.recalage)
        for nom in (args.avant, args.apres):
            with np.load(nom, allow_pickle=False) as archive:
                yield archive["triangles"]

    h = {k: sha256(f) for k, f in vars(args).items() if k != "sortie"}
    docs = comparer(sommets(args.axes), lots(), args.sortie, h)
    for g, resultat in docs.items():
        print(g, resultat["ensemble"])


if __name__ == "__main__":
    main()
