"""Extrait de la dalle LiDAR HD 0367_6847 (IGN, Licence Ouverte 2.0) autour de la tour Boucle, lu par plages HTTP (COPC).
Sortie : points (x, y, z, classe, numéro de retour, nombre de retours) dans le repère de la maquette."""
import sys, numpy as np, laspy
from laspy.copc import CopcReader, Bounds
URL = "https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz"
OX, OY = 367760.0, 6846810.0
x0, x1, y0, y1 = (float(v) for v in sys.argv[1:5]); sortie = sys.argv[5]
with CopcReader.open(URL) as r:
    h = r.header; print("points de la dalle", h.point_count, "emprise", h.mins, h.maxs)
    p = r.query(Bounds(mins=np.array([OX + x0, OY + y0]), maxs=np.array([OX + x1, OY + y1])))
A = np.column_stack([np.asarray(p.x) - OX, np.asarray(p.y) - OY, np.asarray(p.z), np.asarray(p.classification), np.asarray(p.return_number), np.asarray(p.number_of_returns)]).astype(np.float32)
np.save(sortie, A); print("extrait", A.shape, "z", A[:, 2].min(), A[:, 2].max(), "classes", dict(zip(*np.unique(A[:, 3].astype(int), return_counts=True))))
