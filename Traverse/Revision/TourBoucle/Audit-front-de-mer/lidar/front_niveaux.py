"""Niveaux des tours du front de mer : LiDAR et maquette sur le disque intérieur de chaque tour, puis rayon du parement de
la tour Basse. Entrées : extrait LiDAR du front et surface haute de la maquette (front_maquette.py)."""
import numpy as np, json, sys
from scipy.ndimage import maximum_filter
nuage, maquette, sortie = sys.argv[1:4]
A = np.load(nuage); X, Y, Z, C = A[:, 0], A[:, 1], A[:, 2], A[:, 3].astype(int); dur = ~np.isin(C, (3, 4, 5, 9, 67))
D = np.load(maquette, allow_pickle=True); G = maximum_filter(D["G"], 3); X0, X1, Y0, Y1, RES = D["cadre"]; ny, nx = G.shape
def mod(x, y): return G[np.clip(((y - Y0) / RES).astype(int), 0, ny - 1), np.clip(((x - X0) / RES).astype(int), 0, nx - 1)]
T = [("tour du Roy", 44.5, -121, 4.0), ("tour de la Liberté", 113, -92, 6.5), ("tour Basse", 139, -34, 5.5), ("tour Cholet", 137.5, 11, 3.5), ("tour du Nord", 79.5, 80.5, 6.5)]
R = {}
for n, cx, cy, r in T:
    d = np.hypot(X - cx, Y - cy); k2 = dur & (d < .6 * r); k3 = dur & (d < r + .5)
    gx, gy = np.meshgrid(np.arange(cx - r - .5, cx + r + .5, .1), np.arange(cy - r - .5, cy + r + .5, .1)); dd = np.hypot(gx - cx, gy - cy); gm = mod(gx.ravel(), gy.ravel()).reshape(gx.shape)
    R[n] = dict(disque_interieur_median_m=dict(lidar=round(float(np.median(Z[k2])), 2), maquette=round(float(np.median(gm[(dd < .6 * r) & (gm > -90)])), 2)),
                p95_m=dict(lidar=round(float(np.percentile(Z[k3], 95)), 2), maquette=round(float(np.percentile(gm[(dd < r + .5) & (gm > -90)], 95)), 2)))
cx, cy = 136.2, -34.1; d = np.hypot(X - cx, Y - cy); ang = np.degrees(np.arctan2(Y - cy, X - cx)); k = dur & (np.abs(ang) < 70) & (d < 12) & (Z > 9) & (Z < 12.2)
rl = [np.percentile(d[k & (ang >= a0) & (ang < a0 + 10)], 97) for a0 in range(-70, 70, 10) if (k & (ang >= a0) & (ang < a0 + 10)).sum() > 8]; rm = []
for a0 in range(-70, 70, 10):
    a = np.radians(a0 + 5); rr = np.arange(4, 13, .05); g = mod(cx + rr * np.cos(a), cy + rr * np.sin(a)); ok = rr[g >= 10.5]; rm.append(ok.max() if len(ok) else np.nan)
R["tour Basse"]["rayon_du_parement_m"] = dict(lidar=round(float(np.median(rl)), 2), maquette=round(float(np.nanmedian(rm)), 2))
k = dur & (X > 56) & (X < 66) & (Y > -119) & (Y < -110); g = G[int((-119 - Y0) / RES):int((-110 - Y0) / RES), int((56 - X0) / RES):int((66 - X0) / RES)]
R["tour de l'Arcade"] = dict(sommet_m=dict(lidar=round(float(Z[k].max()), 2), maquette=round(float(g.max()), 2)))
json.dump(R, open(sortie, "w"), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))
