"""Planche du contrôle LiDAR du front de mer : par tour, altitudes LiDAR, enveloppe de la maquette à mi-hauteur et échos des parements."""
import numpy as np, json, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import maximum_filter
nuage, maquette, controle, sortie = sys.argv[1:5]
A = np.load(nuage); X, Y, Z, C = A[:, 0], A[:, 1], A[:, 2], A[:, 3].astype(int)
D = np.load(maquette, allow_pickle=True); G = maximum_filter(D["G"], 3); X0, X1, Y0, Y1, RES = D["cadre"]
Pt = np.load(controle.replace(".json", "_points.npz")); R = json.load(open(controle))
TOURS = [("tour du Roy", 44, -119.5), ("tour de l'Arcade", 66, -116.5), ("tour de la Liberté", 112, -92), ("tour Basse", 136, -34), ("tour Cholet", 137, 11), ("tour Boucle", 133, 37), ("tour du Nord", 79, 80)]
dur = ~np.isin(C, (3, 4, 5, 9, 67)); fig, axs = plt.subplots(2, 4, figsize=(19, 10), dpi=100); axs = axs.ravel(); H = 19
for a, (nom, cx, cy) in zip(axs, TOURS):
    k = dur & (np.abs(X - cx) < H) & (np.abs(Y - cy) < H); res = .25; n = int(2 * H / res); g = np.full((n, n), np.nan, np.float32)
    ix = ((X[k] - cx + H) / res).astype(int).clip(0, n - 1); iy = ((Y[k] - cy + H) / res).astype(int).clip(0, n - 1); o = np.argsort(Z[k]); g[iy[o], ix[o]] = Z[k][o]
    q = (np.abs(Pt["x"] - cx) < H) & (np.abs(Pt["y"] - cy) < H) & np.isfinite(Pt["sd"]); zmid = float(np.median(Pt["z"][q])) if q.sum() > 20 else 10.0
    im = a.imshow(g, origin="lower", extent=(cx - H, cx + H, cy - H, cy + H), cmap="turbo", vmin=np.nanpercentile(g, 3), vmax=np.nanpercentile(g, 99), interpolation="nearest")
    i0, i1 = int((cx - H - X0) / RES), int((cx + H - X0) / RES); j0, j1 = int((cy - H - Y0) / RES), int((cy + H - Y0) / RES)
    a.contour(np.linspace(cx - H, cx + H, i1 - i0), np.linspace(cy - H, cy + H, j1 - j0), (G[j0:j1, i0:i1] >= zmid).astype(float), levels=[.5], colors="white", linewidths=2.6)
    a.contour(np.linspace(cx - H, cx + H, i1 - i0), np.linspace(cy - H, cy + H, j1 - j0), (G[j0:j1, i0:i1] >= zmid).astype(float), levels=[.5], colors="black", linewidths=1.1)
    qq = q & (np.abs(Pt["z"] - zmid) < 2.5); a.plot(Pt["x"][qq], Pt["y"][qq], ".", ms=2.2, color="magenta")
    p = R.get(nom, {}).get("parement"); t = f"{nom} · coupe à {zmid:.0f} m"
    if p and nom != "tour du Nord": t += f"\nparement : {p['decalage_median_m']:+.2f} m (P10 {p['p10_m']:+.1f}, P90 {p['p90_m']:+.1f})"
    a.set_title(t, fontsize=10); a.set_xticks(np.arange(cx - H + 1, cx + H, 6).round()); a.set_yticks(np.arange(cy - H + 1, cy + H, 6).round()); a.tick_params(labelsize=7); a.grid(color="k", alpha=.15, lw=.4)
    plt.colorbar(im, ax=a, shrink=.72, pad=.02).ax.tick_params(labelsize=7)
axs[-1].axis("off"); axs[-1].text(0, .95, "Lecture\n\nFond : altitude LiDAR HD (m NGF),\néchelle propre à chaque tour.\n\nTrait noir : enveloppe de la maquette V39\nà l'altitude de coupe.\n\nPoints magenta : échos LiDAR tombés sur le bas\ndes parements, côté grève (± 2,5 m).\n\nDécalage négatif : la maquette est\ntrop au large.", va="top", fontsize=11, transform=axs[-1].transAxes)
fig.suptitle("Front de mer · LiDAR HD IGN (dalle 0367_6847, vol du 4 mars 2026) et maquette V39", fontsize=13); fig.tight_layout(); fig.savefig(sortie, dpi=100); print("ok")
