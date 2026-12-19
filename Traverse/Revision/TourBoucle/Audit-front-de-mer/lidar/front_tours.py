"""Tours rondes du front de mer : cercle ajusté sur les échos du parement (LiDAR) et sur l'enveloppe de la maquette à la même
altitude ; niveaux de la plate-forme et de la couronne. Courtines : décalage du parement dans la bande basse du mur."""
import numpy as np, json, sys
from scipy.ndimage import maximum_filter, minimum_filter, binary_erosion, distance_transform_edt
nuage, maquette, sortie = sys.argv[1:4]
A = np.load(nuage); X, Y, Z, C = A[:, 0].astype(float), A[:, 1].astype(float), A[:, 2].astype(float), A[:, 3].astype(int)
D = np.load(maquette, allow_pickle=True); G = maximum_filter(D["G"], 3); X0, X1, Y0, Y1, RES = D["cadre"]; ny, nx = G.shape
dur = ~np.isin(C, (3, 4, 5, 9, 67))
gx, gy = (X - X0).astype(int), (Y - Y0).astype(int); NX, NY = int(X1 - X0) + 1, int(Y1 - Y0) + 1
zmax = np.full((NY, NX), -99.0); zmin = np.full((NY, NX), 999.0)
np.maximum.at(zmax, (gy[dur], gx[dur]), Z[dur]); np.minimum.at(zmin, (gy[dur], gx[dur]), Z[dur])
zmaxl = maximum_filter(zmax, 3)[gy, gx]; zsol = minimum_filter(zmin, 9)[gy, gx]
def cercle(x, y):
    for _ in range(4):
        M = np.column_stack([2 * x, 2 * y, np.ones(len(x))]); a, b, c = np.linalg.lstsq(M, x * x + y * y, rcond=None)[0]; r = np.sqrt(c + a * a + b * b)
        e = np.abs(np.hypot(x - a, y - b) - r); k = e < max(.25, 2 * np.median(e)); x, y = x[k], y[k]
    return float(a), float(b), float(r), int(len(x)), float(np.sqrt(np.mean((np.hypot(x - a, y - b) - r) ** 2)))
TOURS = [("tour du Roy", 45, -122, 8), ("tour de l'Arcade", 66, -116.5, 9), ("tour de la Liberté", 113.5, -91.5, 11), ("tour Basse", 136, -33, 12), ("tour Cholet", 137.5, 11, 8), ("tour du Nord", 80, 80.5, 11)]
R = {}
print(f"{'tour':22s} coupe | LiDAR : centre, rayon (n, eqm) | maquette : centre, rayon | écart du centre, du rayon | plate-forme LiDAR / maquette | couronne LiDAR / maquette")
for nom, cx, cy, Rr in TOURS:
    d = np.hypot(X - cx, Y - cy); k = dur & (d < Rr + 2)
    sol = np.percentile(Z[k & (d > Rr - 2)], 3)                   # pied : grève ou rocher au large de la tour
    haut = np.percentile(Z[k & (d < Rr * .5)], 50)
    zc = sol + min(5.0, max(3.0, (haut - sol) * .45)) if nom != "tour du Nord" else haut - 6.0
    w = k & (np.abs(Z - zc) < 1.6) & (Z < zmaxl - 1.0) & (d > 2.5)
    # ne garder que les échos tournés vers le large : pas de bâti plus au large à cette altitude
    ang = np.arctan2(Y[w] - cy, X[w] - cx); rr = d[w]; sect = (ang / (2 * np.pi) * 48).astype(int); rmax = {s_: np.percentile(rr[sect == s_], 85) for s_ in set(sect)}
    garde = np.array([rr[i] > rmax[sect[i]] - .8 for i in range(len(rr))])
    xl, yl = X[w][garde], Y[w][garde]
    if len(xl) < 25: print(nom, "trop peu d'échos"); continue
    al, bl, rl, nl, el = cercle(xl, yl)
    i0, i1 = int((cx - Rr - 3 - X0) / RES), int((cx + Rr + 3 - X0) / RES); j0, j1 = int((cy - Rr - 3 - Y0) / RES), int((cy + Rr + 3 - Y0) / RES)
    M = G[j0:j1, i0:i1] >= zc; bord = M & ~binary_erosion(M); jj, ii = np.where(bord); xm, ym = X0 + (ii + i0 + .5) * RES, Y0 + (jj + j0 + .5) * RES
    # même sélection : bord tourné vers le large, dans les mêmes secteurs que le LiDAR
    am = np.arctan2(ym - bl, xm - al); sl = set((np.arctan2(yl - bl, xl - al) / (2 * np.pi) * 48).astype(int)); km = np.array([int(a_ / (2 * np.pi) * 48) in sl for a_ in am]) & (np.abs(np.hypot(xm - al, ym - bl) - rl) < 3.5)
    if km.sum() < 25: print(nom, "enveloppe introuvable à", round(zc, 1)); continue
    amq, bmq, rmq, nm, em = cercle(xm[km], ym[km])
    dd = np.hypot(X - al, Y - bl); pf = dur & (dd < rl * .55) & (Z > zmaxl - .5); co = dur & (dd > rl - 1.6) & (dd < rl + .3)
    mi, mj = np.clip(((X - X0) / RES).astype(int), 0, nx - 1), np.clip(((Y - Y0) / RES).astype(int), 0, ny - 1); gm = G[mj, mi]
    zpl, zpm = float(np.median(Z[pf])) if pf.sum() > 10 else float("nan"), float(np.median(gm[pf & (gm > -90)])) if (pf & (gm > -90)).sum() > 10 else float("nan")
    zcl, zcm = float(np.percentile(Z[co], 92)) if co.sum() > 10 else float("nan"), float(np.percentile(gm[co & (gm > -90)], 92)) if (co & (gm > -90)).sum() > 10 else float("nan")
    R[nom] = dict(coupe_m=round(zc, 1), lidar=dict(centre=[round(al, 2), round(bl, 2)], rayon_m=round(rl, 2), echos=nl, eqm_m=round(el, 2)), maquette=dict(centre=[round(amq, 2), round(bmq, 2)], rayon_m=round(rmq, 2)),
                  ecart_du_centre_m=round(float(np.hypot(amq - al, bmq - bl)), 2), ecart_du_rayon_m=round(rmq - rl, 2), plate_forme_m=dict(lidar=round(zpl, 2), maquette=round(zpm, 2)), couronne_m=dict(lidar=round(zcl, 2), maquette=round(zcm, 2)), pied_m=round(float(sol), 1))
    print(f"{nom:22s} {zc:5.1f} | ({al:6.1f},{bl:7.1f}) r={rl:5.2f} ({nl}, {el:.2f}) | ({amq:6.1f},{bmq:7.1f}) r={rmq:5.2f} | {np.hypot(amq - al, bmq - bl):5.2f} m, {rmq - rl:+5.2f} m | {zpl:6.2f} / {zpm:6.2f} | {zcl:6.2f} / {zcm:6.2f}")
json.dump(R, open(sortie, "w"), ensure_ascii=False, indent=1)
