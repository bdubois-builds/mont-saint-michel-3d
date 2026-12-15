"""Sections du modèle Drones-Center du Mont-Saint-Michel, 2022.

Les coordonnées sont exprimées dans le repère métrique du projet Blender.
Pour relancer la mesure dans un dossier de travail, fournir le GLB d'origine,
le recalage, le CSV des axes avant reprise et le dossier de sortie.
Exemple
    python mesurer.py Drones-Center.glb recalage_Drones.json axes.csv resultats

Les angles sont comptés de +X vers +Y jusqu'au premier sommet du polygone,
modulo 90° pour les carrés, 72° pour la couronne de l'escalier. La précision
d'impression ne correspond pas à une précision instrumentale du monument.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from releve import Releve


def triangles(fichier, recalage):
    """Garder les triangles du chœur dans le repère monde, forme (n,3,3)."""
    glb = Releve(Path(fichier), Path(recalage))
    parts = []
    for mesh in glb.meta["meshes"]:
        for prim in mesh["primitives"]:
            base = glb.tableau(prim["attributes"]["POSITION"])
            xyz = base @ glb.t[:3, :3].T + glb.t[:3, 3]
            x, y, z = xyz.T
            keep = (x > 4) & (x < 36) & (y > -14) & (y < 20) & (z > 89) & (z < 115)
            if not keep.any():
                continue
            ids = glb.tableau(prim["indices"]).reshape(-1, 3)
            parts.append(xyz[ids[keep[ids].any(1)]])
    return np.concatenate(parts)


# Lecture dans les axes du script historique Patine/chevet.py.
ROT = 0.256
R = np.array([[np.cos(ROT), -np.sin(ROT)], [np.sin(ROT), np.cos(ROT)]])
O = np.array([.29, .46])
# Début, fin exclue, pas des sections destinées à caler la partie pyramidale,
# sauf C où seul le fût subsiste sous une terminaison tronquée.
ZONES = {"I": (.55, 1.68, .085), "M": (.63, 2.34, .095),
         "A": (.52, 1.92, .085), "E": (.60, 2.68, .105),
         "R": (.58, 2.42, .09), "T": (.9, 5.9, .17), "C": (1.67, 2.04, .04)}
LIMITE = {"I": 3.4, "M": 4.2, "A": 4.2, "E": 5.4, "T": 7.8, "R": 3.8, "C": 2.2}


def section(faces, z):
    """Intersection avec le plan z constant. Chaque triangle fournit 0 ou 2 points."""
    p = faces.reshape(-1, 3)
    q = np.roll(faces, 1, axis=1).reshape(-1, 3)
    coupe = (p[:, 2] <= z) != (q[:, 2] <= z)
    a, b = p[coupe], q[coupe]
    f = (z-a[:, 2]) / (b[:, 2]-a[:, 2])
    return (a+(b-a)*f[:, None]).reshape(-1, 2, 3)[:, :, :2]


def ajuster(faces, h, groupe):
    """Ajustement robuste du corps à 4 ou 5 faces. Chaque section a son apothème."""
    from scipy.optimize import least_squares

    n = 5 if groupe == "T" else 4
    profils, rang, rayons = [], [], []
    for j, dz in enumerate(np.arange(*ZONES[groupe])):
        seg = section(faces, h-dz)
        limite = 1.5 if groupe == "T" else .83
        seg = seg[np.max(np.linalg.norm(seg, axis=2), axis=1) < limite]
        # Pondérer par la longueur du contour, indépendamment de la densité du maillage.
        effectifs = np.ceil(np.linalg.norm(seg[:, 1]-seg[:, 0], axis=1)/.024).astype(int)
        ids = np.repeat(np.arange(len(effectifs)), effectifs)
        local = np.arange(len(ids)) - (np.cumsum(effectifs)-effectifs)[ids]
        f = (local+.5)/effectifs[ids]
        pts = seg[ids, 0]*(1-f[:, None]) + seg[ids, 1]*f[:, None]
        profils.append(pts)
        rang.extend([j]*len(pts))
        rayons.append(np.median(np.linalg.norm(pts, axis=1))*np.cos(np.pi/(2*n)))
    pts = np.concatenate(profils)
    rang = np.asarray(rang)

    def ecarts(x):
        angles = x[2] + np.arange(n)*2*np.pi/n + np.pi/n
        projections = (pts-x[:2]) @ np.array([np.cos(angles), np.sin(angles)])
        return np.max(projections, axis=1)-x[3:][rang]

    essais = [np.r_[0, 0, ang, rayons] for ang in np.arange(6)*np.pi/(n*3)]
    depart = min(essais, key=lambda x: np.quantile(abs(ecarts(x)), .5))
    fit = least_squares(ecarts, depart, loss="soft_l1", f_scale=.018, max_nfev=20)
    # Réduire l'influence des crochets saillants sur l'orientation de la flèche.
    fit = least_squares(ecarts, fit.x, loss="cauchy", f_scale=.013, max_nfev=25)
    x = fit.x
    angle = np.rad2deg(ROT+x[2]) % (360/n)
    residus = np.quantile(abs(ecarts(x)), [.5, .75, .95])
    return x[:2], angle, n, residus


def rayons(seg):
    """Distance au premier parement sur 240 demi-droites horizontales."""
    a = seg[:, 0]
    b = seg[:, 1]-a
    angles = np.arange(240)*2*np.pi/240
    c, s = np.cos(angles)[:, None], np.sin(angles)[:, None]
    det = c*b[:, 1]-s*b[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        distance = (a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0])/det
        part = (a[:, 0]*s-a[:, 1]*c)/det
    premier = np.where((distance > 0) & (part >= 0) & (part < 1), distance, np.inf).min(1)
    return premier[np.isfinite(premier)]


def ecrire(sortie, nom, titres, valeurs):
    with (sortie/(nom+".csv")).open("w", newline="", encoding="utf-8") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(titres.split(","))
        table.writerows(valeurs)


def couronne(v, centre, angle):
    """Maximum observé dans chaque secteur périphérique de la tour d'escalier."""
    w = v[:, :2]-centre
    r = np.linalg.norm(w, axis=1)
    a = np.arctan2(w[:, 1], w[:, 0])*180/np.pi
    z = v[:, 2]
    sorties = []
    for j in range(10):
        alpha = angle + j*36
        ecart = (a-alpha+180) % 360-180
        masque = (abs(ecart) < 13) & (r > 1.02) & (r < 1.6) & (z >= 105.) & (z <= 107.16)
        sommet = z[masque].max()
        pointe = masque & (z >= sommet-.10)
        sorties.append(["angle" if j % 2 == 0 else "face", j//2+1,
                        f"{alpha:.3f}", f"{np.median(r[pointe]):.4f}",
                        f"{r[masque].max():.4f}", f"{sommet:.4f}", int(pointe.sum())])
    return sorties


def mesurer(fichier, recalage, axes, sortie):
    faces = triangles(fichier, recalage)
    sommets_monde = np.unique(faces.reshape(-1, 3), axis=0)
    faces[:, :, :2] = (faces[:, :, :2]-O) @ R
    points = np.unique(faces.reshape(-1, 3), axis=0)
    sommets, orientations, largeurs, satellites = [], [], [], []
    with axes.open(encoding="utf-8") as f:
        donnees = list(csv.DictReader(f))
    for ligne in donnees:
        ident, groupe = ligne["id"], ligne["groupe"]
        avant = np.array([float(ligne[k+"_modele"]) for k in "xyz"])
        axe = (avant[:2]-O) @ R
        proches = points[np.linalg.norm(points[:, :2]-axe, axis=1) < .55]
        pointe = proches[proches[:, 2].argmax()]
        h = pointe[2]
        # Un sommet tronqué n'a pas de pointe unique. L'axe initial sert de graine.
        xy = axe if groupe == "C" else pointe[:2]
        sommet = O+R@xy
        sommets.append([ident, *[f"{u:.5f}" for u in (*sommet, h, *avant)]])
        rayon = 1.25 if groupe == "C" else 1.65
        distance = np.linalg.norm(faces[:, :, :2]-xy, axis=2)
        zone = faces[np.min(distance, axis=1) < rayon].copy()
        zone[:, :, :2] -= xy
        delta, angle, n, err = ajuster(zone, h, groupe)
        centre = O+R@(xy+delta)
        orientations.append([ident, *[f"{u:.5f}" for u in (*centre, h, angle)],
                             n, *avant, *[f"{u:.5f}" for u in err]])
        if groupe == "T":
            satellites = couronne(sommets_monde, centre, angle)
        for dz in np.arange(.2, LIMITE[groupe]+.001, .4):
            ray = rayons(section(zone, h-dz)-delta)
            if not len(ray):
                raise ValueError(f"{ident} sans coupe à {h-dz:.2f}")
            quantiles = np.quantile(ray, [.05, .50, .95])
            # Pour un polygone régulier, convertir la médiane des rayons en
            # diamètre du cercle inscrit. C'est un indicateur de largeur du corps.
            largeur = quantiles[1]*2*np.cos(np.pi/(2*n))
            largeurs.append([ident, groupe, f"{dz:.1f}", f"{h-dz:.5f}", len(ray),
                             *[f"{u:.5f}" for u in (*quantiles, largeur)]])
    sortie.mkdir(parents=True, exist_ok=True)
    ecrire(sortie, "sommets", "id,x,y,z,x_modele,y_modele,z_modele", sommets)
    ecrire(sortie, "orientation", "id,x,y,z,angle_deg,cotes,x_modele,y_modele,z_modele,"
           "ecart_q50_m,ecart_q75_m,ecart_q95_m", orientations)
    ecrire(sortie, "profils", "id,groupe,sous_sommet_m,z,rayons,r05_m,r50_m,r95_m,"
           "largeur_equivalente_m", largeurs)
    ecrire(sortie, "couronne", "type,numero,angle_deg,rayon_haut_m,rayon_max_m,z_max,n_haut", satellites)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["fichier", "recalage", "axes", "sortie"]:
        parser.add_argument(arg, type=Path)
    mesurer(**vars(parser.parse_args()))
