"""Surface haute et parements de la maquette le long du front de mer, par échantillonnage des triangles (lecture seule).
Sorties : grille de 0,1 m de l'altitude la plus haute et de l'objet qui la porte ; échantillons des parements des remparts."""
import bpy, json, sys, re, numpy as np
src, sortie = sys.argv[sys.argv.index('--') + 1:]
NOMS = json.load(open('objets-du-front.json'))
EXCLUS = re.compile(r"^(Moellons •|La baie|Versants|Estran •|Plantations|Feuillages|Flaques|Pleine mer|Broussailles|Arbres|Haies)|Feuillage|feuillage|Poteries|Signalétique|Gabarit")
REMPART = re.compile(r"Courtines|Tours de l'est|Tours, échauguettes|^V25 •|Boulevard|[Tt]our du Roy|Porte du Roy|Avant-porte|Avancée|Garde-corps   ·   Tour du Nord|Murets, terrasses")
PAVE = re.compile(r"^Pavés")
TOURS = [("Roy", 42, -120), ("Arcade", 60, -114.5), ("Liberté", 112, -93), ("Basse", 135, -33), ("Cholet", 136, 12), ("Boucle", 128, 36), ("Nord", 77, 81)]
X0, X1, Y0, Y1, RES = 10.0, 175.0, -150.0, 112.0, 0.1
nx, ny = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
G = np.full(nx * ny, -99.0, np.float32); ID = np.full(nx * ny, -1, np.int16)
A = np.array([(t[1], t[2]) for t in TOURS[:-1]], float); B = np.array([(t[1], t[2]) for t in TOURS[1:]], float)
def dist_poly(p):
    d = np.full(len(p), 1e9)
    for a, b in zip(A, B):
        ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(p - (a + t[:, None] * ab), axis=1))
    return d
noms = [n for n in NOMS if not EXCLUS.search(n)]
print("FRONT objets retenus", len(noms), "sur", len(NOMS), flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
rng = np.random.default_rng(1); cat = []; murs = []; total = 0
for c0 in range(0, len(noms), 120):
    lot = set(noms[c0:c0 + 120])
    with bpy.data.libraries.load(src, link=False) as (de, vers): vers.objects = [n for n in de.objects if n in lot]
    obs = [o for o in vers.objects if o is not None]
    for o in obs: sc.collection.objects.link(o)
    sc.frame_set(398); dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.type != 'MESH' or o.hide_render or len(o.data.vertices) > 600000: continue
        e = o.evaluated_get(dg); me = e.to_mesh()
        if len(me.polygons) == 0: e.to_mesh_clear(); continue
        me.calc_loop_triangles(); nt = len(me.loop_triangles)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
        M = np.array(e.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
        tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); T = co[tv.reshape(-1, 3)]
        e.to_mesh_clear()
        cen = T.mean(1); k = (cen[:, 0] > X0) & (cen[:, 0] < X1) & (cen[:, 1] > Y0) & (cen[:, 1] < Y1)
        if not k.any(): continue
        T = T[k]; cen = cen[k]; k = dist_poly(cen[:, :2]) < 32
        if not k.any(): continue
        T = T[k]; nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); aire = np.linalg.norm(nrm, axis=1) / 2; ok = aire > 1e-7
        T, nrm, aire = T[ok], nrm[ok], aire[ok]; nrm = nrm / (2 * aire[:, None])
        n = np.minimum(np.ceil(aire / 0.008).astype(int), 4000); rep = np.repeat(np.arange(len(T)), n)
        r1, r2 = np.sqrt(rng.random(len(rep))), rng.random(len(rep))
        P = T[rep, 0] * (1 - r1)[:, None] + T[rep, 1] * (r1 * (1 - r2))[:, None] + T[rep, 2] * (r1 * r2)[:, None]
        ix = ((P[:, 0] - X0) / RES).astype(int); iy = ((P[:, 1] - Y0) / RES).astype(int); q = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
        idx = (iy[q] * nx + ix[q]); z = P[q, 2].astype(np.float32); o2 = np.lexsort((z, idx)); idx, z = idx[o2], z[o2]
        dernier = np.r_[idx[1:] != idx[:-1], True]; idx, z = idx[dernier], z[dernier]
        m = z > G[idx]; G[idx[m]] = z[m]; ID[idx[m]] = len(cat)
        genre = 1 if REMPART.search(o.name) else 2 if PAVE.search(o.name) else 0
        if genre == 1:
            w = np.abs(nrm[rep, 2]) < .3
            if w.any(): murs.append(np.column_stack([P[w], nrm[rep][w, :2]]).astype(np.float32)[::3])
        cat.append((o.name, genre)); total += len(P)
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    print("FRONT lot", c0, "objets comptés", len(cat), "échantillons", total, flush=True)
W = np.concatenate(murs); v = np.round(W[:, :3] / .15).astype(np.int32); _, u = np.unique(v, axis=0, return_index=True); W = W[u]
np.savez_compressed(sortie, G=G.reshape(ny, nx), ID=ID.reshape(ny, nx), murs=W, noms=np.array([c[0] for c in cat]), genres=np.array([c[1] for c in cat], np.int8), cadre=np.array([X0, X1, Y0, Y1, RES]))
print("FRONT fini : cellules couvertes", int((G > -90).sum()), "parements", len(W), "objets", len(cat), "dont remparts", sum(1 for c in cat if c[1] == 1), "pavés", sum(1 for c in cat if c[1] == 2))
