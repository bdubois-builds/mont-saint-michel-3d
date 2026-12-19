"""Comparer les bandes IGN à proximité de chaque écart supérieur à 50 cm.

Le voisin horizontal peut appartenir à une autre face du même ouvrage.
Les largeurs et les altitudes sont en mètres, dans le repère de lidar.csv.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

mesures = Path("Mesures")
points = np.loadtxt(mesures / "lidar.csv", delimiter=",", skiprows=1)
bandes = np.unique(points[:, 3])
assert len(bandes) == 2
ecarts = points[points[:, 6] > 0.5]
with (mesures / "residus.csv").open("w", encoding="utf-8", newline="") as flux:
    sortie = csv.writer(flux)
    sortie.writerow(["x_nef", "y_nord", "z_ngf", "bande", "zone", "V52_m", "V53_m",
                     "autre_bande", "x_proche", "y_proche", "z_proche",
                     "distance_xy", "dz_point_moins_proche", "V53_proche_m",
                     "voisins_xy_45cm", "voisins_xyz_20cm"])
    for bande in bandes:
        a = ecarts[ecarts[:, 3] == bande]
        b = points[points[:, 3] != bande]
        plan = cKDTree(b[:, :2])
        dist, idx = plan.query(a[:, :2])
        compte = plan.query_ball_point(a[:, :2], .45, return_length=True)
        volume = cKDTree(b[:, :3]).query_ball_point(a[:, :3], .2, return_length=True)
        print(int(bande), len(a), "écarts dont", np.count_nonzero(compte),
              "avec voisin en plan et", np.count_nonzero(volume), "dans la sphère")
        for p, q, d, n, m in zip(a, b[idx], dist, compte, volume):
            sortie.writerow([*p, int(q[3]), *q[:3], round(d, 6), round(p[2]-q[2], 6),
                             q[6], n, m])
