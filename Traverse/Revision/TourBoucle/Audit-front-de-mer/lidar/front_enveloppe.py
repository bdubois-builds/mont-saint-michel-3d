"""Contrôle LiDAR du front de mer par l'enveloppe : pour chaque écho tombé à mi-hauteur d'un parement extérieur, distance
signée à l'enveloppe de la maquette à la même altitude (négative : la maquette est trop au large). Puis écart de niveau des
surfaces hautes, loin des bords. Entrées : extrait LiDAR et surface haute de la maquette (front_maquette.py)."""
import numpy as np, json, sys
from scipy.ndimage import maximum_filter, minimum_filter, distance_transform_edt
nuage, maquette, sortie = sys.argv[1:4]
A = np.load(nuage); X, Y, Z, C = A[:, 0].astype(float), A[:, 1].astype(float), A[:, 2].astype(float), A[:, 3].astype(int)
D = np.load(maquette, allow_pickle=True); G, ID, genres = D["G"], D["ID"], D["genres"]; X0, X1, Y0, Y1, RES = D["cadre"]; ny, nx = G.shape
Gf = maximum_filter(G, 3)                                         # bouche les cellules non échantillonnées
TOURS = [("tour du Roy", 44, -119.5, 10), ("tour de l'Arcade", 66, -116.5, 11), ("tour de la Liberté", 112, -92, 13), ("tour Basse", 136, -34, 12), ("tour Cholet", 137, 11, 8), ("tour Boucle", 133, 37, 17), ("tour du Nord", 79, 80, 13)]
P2 = np.column_stack([X, Y])
def dseg(p, a, b):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
dpoly = np.full(len(X), 1e9); seg = np.zeros(len(X), int)
for i in range(len(TOURS) - 1):
    d = dseg(P2, TOURS[i][1:3], TOURS[i + 1][1:3]); m = d < dpoly; dpoly[m] = d[m]; seg[m] = i
zone = np.full(len(X), -1)
for i, (n, x, y, R) in enumerate(TOURS): zone[np.hypot(X - x, Y - y) < R] = i
m = (zone < 0) & (dpoly < 18); zone[m] = 100 + seg[m]
NOMZ = {i: t[0] for i, t in enumerate(TOURS)}; NOMZ.update({100 + i: f"courtine {TOURS[i][0].replace('tour ', '').replace('de la ', '').replace('de l', 'l').replace('du ', '')} – {TOURS[i + 1][0].replace('tour ', '').replace('de la ', '').replace('de l', 'l').replace('du ', '')}" for i in range(len(TOURS) - 1)})
dur = ~np.isin(C, (3, 4, 5, 9, 67))
gx, gy = (X - X0).astype(int), (Y - Y0).astype(int); NX, NY = int(X1 - X0) + 1, int(Y1 - Y0) + 1
zmax = np.full((NY, NX), -99.0); zmin = np.full((NY, NX), 999.0)
np.maximum.at(zmax, (gy[dur], gx[dur]), Z[dur]); np.minimum.at(zmin, (gy[dur], gx[dur]), Z[dur])
zmaxl = maximum_filter(zmax, 3)[gy, gx]; zsol = minimum_filter(zmin, 9)[gy, gx]
ix = np.clip(((X - X0) / RES).astype(int), 0, nx - 1); iy = np.clip(((Y - Y0) / RES).astype(int), 0, ny - 1)
parement = dur & (zone >= 0) & (Z < zmaxl - 1.2) & (Z > zsol + 3.0) & (Z < zsol + 7.5) & (zsol < 9.0)   # bande basse d'un mur qui plonge sur la grève, sous les corbeaux
sommet = dur & (zone >= 0) & (Z > zmaxl - 0.6) & (Z > zsol + 3.0)                         # surface haute d'un ouvrage
sd = np.full(len(X), np.nan); prof = np.full(len(X), np.nan)
for zk in np.arange(5.0, 40.0, 1.0):
    k1 = parement & (Z - 0.4 >= zk) & (Z - 0.4 < zk + 1); k2 = sommet & (Z - 1.5 >= zk) & (Z - 1.5 < zk + 1)
    if not (k1.any() or k2.any()): continue
    M = Gf >= zk
    if not M.any(): continue
    d = distance_transform_edt(~M, sampling=RES) - distance_transform_edt(M, sampling=RES)   # > 0 dehors, < 0 dedans
    sd[k1] = d[iy[k1], ix[k1]]; prof[k2] = d[iy[k2], ix[k2]]
zm = Gf[iy, ix]; g = np.where(ID[iy, ix] >= 0, genres[np.clip(ID[iy, ix], 0, None)], -1)
R = {}
for zid, nom in NOMZ.items():
    r = {}
    k = parement & (zone == zid) & np.isfinite(sd) & (np.abs(sd) < 6)
    if k.sum() >= 25:
        v = sd[k]; r["parement"] = dict(echos=int(k.sum()), decalage_median_m=round(float(np.median(v)), 2), p10_m=round(float(np.percentile(v, 10)), 2), p90_m=round(float(np.percentile(v, 90)), 2), part_a_moins_de_30cm=round(float((np.abs(v) < .3).mean()), 2))
    k = sommet & (zone == zid) & (prof < -1.0) & (zm > -90)       # à plus d'un mètre en dedans de l'enveloppe de la maquette
    for cle, kk in (("pave_et_plates_formes", k & (g == 2)), ("tetes_de_murs_et_toits_des_tours", k & (g == 1)), ("maisons_adossees", k & (g == 0))):
        if kk.sum() >= 25:
            v = Z[kk] - zm[kk]; r[cle] = dict(echos=int(kk.sum()), ecart_median_m=round(float(np.median(v)), 2), quartiles_m=[round(float(np.percentile(v, q)), 2) for q in (25, 75)], part_a_moins_de_30cm=round(float((np.abs(v) < .3).mean()), 2))
    R[nom] = r
json.dump(R, open(sortie, "w"), ensure_ascii=False, indent=1)
np.savez_compressed(sortie.replace(".json", "_points.npz"), x=X[parement].astype(np.float32), y=Y[parement].astype(np.float32), z=Z[parement].astype(np.float32), sd=sd[parement].astype(np.float32))
print(f"{'zone':30s} | parement : n   médiane  P10..P90   <30cm | pavé : n  écart [Q1,Q3] <30cm | têtes et toits : n  écart [Q1,Q3] <30cm")
for nom, r in R.items():
    a, b, c = r.get("parement"), r.get("pave_et_plates_formes"), r.get("tetes_de_murs_et_toits_des_tours")
    print(f"{nom:30s} | " + (f"{a['echos']:5d} {a['decalage_median_m']:+6.2f}  {a['p10_m']:+5.2f}..{a['p90_m']:+5.2f} {a['part_a_moins_de_30cm']*100:4.0f}%" if a else " " * 34) + " | " +
          (f"{b['echos']:5d} {b['ecart_median_m']:+6.2f} {str(b['quartiles_m']):>15s} {b['part_a_moins_de_30cm']*100:4.0f}%" if b else " " * 34) + " | " +
          (f"{c['echos']:5d} {c['ecart_median_m']:+6.2f} {str(c['quartiles_m']):>15s} {c['part_a_moins_de_30cm']*100:4.0f}%" if c else ""))
