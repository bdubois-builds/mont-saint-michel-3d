"""Saillies extérieures au nord des culées E09 et E10, par coupes du GLB."""
import argparse
import csv
from pathlib import Path

import numpy as np

from mesurer import triangles
from profils import coupe, sous_ensemble, tableau


def saillies(axe, angle, tri, mini, maxi):
    """Sélectionner le secteur nord et mesurer l'enveloppe projetée.

    L'axe u suit une arête de la grande pyramide orientée vers le nord.
    L'axe v est perpendiculaire à u, positif vers la gauche, vu du centre.
    Les mesures sont les extrêmes de la coupe dans la fenêtre. Les crochets
    et les retours du pinacle voisin peuvent en élargir ponctuellement le profil.
    """
    t, bas, haut = sous_ensemble(tri, mini, maxi, axe, 2.1, 101.50)
    a = np.deg2rad(angle)
    base = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    uv = t.reshape(-1, 3)[:, :2] @ base
    secteur = ((uv[:, 0] > .715) & (uv[:, 0] < 1.50) & (np.abs(uv[:, 1]) < .40))
    sommet = t.reshape(-1, 3)[secteur, 2].max()
    for z in np.arange(10150, 10551, 5)/100:
        lignes = coupe(t[(bas <= z) & (haut > z)], z)
        # La saillie est observée sous la forme des points extrêmes des
        # segments conservés, dans une fenêtre englobant les crochets.
        points = lignes.reshape(-1, 2) @ base
        u, v = points.T
        q = points[(u > .63) & (u < 2.) & (abs(v) < .55)]
        if len(q):
            yield [float(z), angle, sommet, q[:, 0].max(), q[:, 1].min(), q[:, 1].max()]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("glb", "recalage", "axes", "sortie"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    tri = triangles(args.glb, args.recalage)
    mini, maxi = tri.min(axis=1), tri.max(axis=1)
    with args.axes.open(encoding="utf-8") as f:
        axes = {r["id"]: r for r in csv.DictReader(f)}
    clefs = ("z_m", "angle_deg", "sommet_m", "u_max_m", "v_min_m", "v_max_m")
    lignes = []
    for ident in ("E09", "E10"):
        axe = axes[ident]
        xyz = np.array([float(axe[k]) for k in "xyz"])
        angle = float(axe["angle_deg"]) + 90
        for row in saillies(xyz, angle, tri, mini, maxi):
            lignes.append(dict(id=ident, **{k: round(float(v), 5) for k, v in zip(clefs, row)}))
    tableau(args.sortie, lignes)


if __name__ == "__main__":
    main()
