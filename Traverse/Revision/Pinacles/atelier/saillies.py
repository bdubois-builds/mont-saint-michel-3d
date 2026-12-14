"""Maxima radiaux autour des pointes dans le relevé de 2022.

Les crêtes peuvent provenir d'un fleuron, d'un crochet ou d'un autre volume.
Le filtrage retient les saillies résolues par le relevé, sans comptage
automatique des ornements. Utiliser d'abord mesurer.py, puis exécuter
    python saillies.py Drones-Center.glb recalage_Drones.json orientation.csv saillies.csv
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

from mesurer import triangles, section


LIMITES = {"I": 1.72, "M": 2.36, "A": 2.08, "E": 2.98, "R": 2.55, "T": 5.80}


def saillies(fichier, recalage, orientation, sortie):
    faces = triangles(fichier, recalage)
    with orientation.open(encoding="utf-8") as fichier:
        axes = list(csv.DictReader(fichier))
    with sortie.open("w", encoding="utf-8", newline="") as fichier:
        table = csv.writer(fichier, lineterminator="\n")
        table.writerow(("id", "sous_sommet_m", "rayon_median_max_m", "proeminence_m"))
        for row in axes:
            ident = row["id"]
            if ident in ("R09", "R10"):
                continue
            g = "A" if ident.startswith("M03") else "T" if ident == "E03" else ident[0]
            x, y, z = (float(row[k]) for k in "xyz")
            angle = np.deg2rad(float(row["angle_deg"]))
            n = int(row["cotes"])
            distance = np.linalg.norm(faces[:, :, :2]-[x, y], axis=2)
            local = faces[distance.min(1) < 1.0].copy()
            local[:, :, :2] -= [x, y]
            dz = np.arange(.11, LIMITES[g], .016)
            maxima = []
            for h in dz:
                pts = section(local, z-h).reshape(-1, 2)
                r = np.linalg.norm(pts, axis=1)
                q = np.round((np.arctan2(pts[:, 1], pts[:, 0])-angle)*n/(2*np.pi)).astype(int) % n
                # Ajout d'une seule cote par secteur, sans surpondérer une arête plus détaillée.
                maxima.append(np.median([r[q == j].max() if (q == j).any() else 0. for j in range(n)]))
            ids, infos = find_peaks(maxima, prominence=.053, distance=7)
            for k, prom in zip(ids, infos["prominences"]):
                table.writerow([ident, f"{dz[k]:.3f}", f"{maxima[k]:.4f}", f"{prom:.4f}"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("fichier", "recalage", "orientation", "sortie"):
        parser.add_argument(arg, type=Path)
    saillies(**vars(parser.parse_args()))
