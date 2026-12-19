"""Écart vertical entre les échos LiDAR HD et la surface des ouvrages V40 de la tour Boucle (rayon vertical descendant)."""
import bpy, sys, runpy, numpy as np, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
module, nuage, sortie = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
m = runpy.run_path(module); obs, _ = m["construire"]()
V, F, qui = [], [], []
for k, o in enumerate(obs):
    base = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([base + i for i in p.vertices]); qui.append(k)
arbre = BVHTree.FromPolygons(V, F)
A = np.load(nuage); zone = m["zone"]
familles = {"parapet": ("Bastion • parapet", "Bastion • chape", "Bastion • couvertine"), "guérite": ("Guérite",), "toit du logis": ("Logis • couverture",), "souches": ("Logis • souches",)}
R = {k: [] for k in familles}; hors = 0; D = []
for x, y, z, c, rn, nr in A:
    if z < 19.0 or not zone(float(x), float(y), 0.3): continue
    h = arbre.ray_cast(Vector((float(x), float(y), 60.0)), Vector((0, 0, -1)))
    if h[0] is None: hors += 1; continue
    nom = obs[qui[h[2]]].name
    for k, cles in familles.items():
        if any(c_ in nom for c_ in cles): R[k].append(float(z) - h[0].z); D.append((float(x), float(y), float(z), h[0].z, k))
res = {}
for k, v in R.items():
    if not v: continue
    v = np.array(v); a = np.abs(v)
    res[k] = dict(echos=len(v), mediane=round(float(np.median(v)), 3), mediane_abs=round(float(np.median(a)), 3), p90_abs=round(float(np.percentile(a, 90)), 3), part_sous_20cm=round(float((a < .2).mean()), 3))
    print("CONTROLE", k, res[k])
print("CONTROLE échos au-dessus de 19 m sans ouvrage dessous :", hors)
json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
np.save(sortie.replace(".json", "_points.npy"), np.array([d[:4] + (list(familles).index(d[4]),) for d in D], np.float32))
