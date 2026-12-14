"""Venelles et abords de l'église paroissiale Saint-Pierre : ouvrages que rue.py ne sait pas faire.

Module chargé par rue.py (clé "modules" de rue-venelles.json) : construire(scene, cfg, coll, rue) -> journal.
Trois ouvrages, tous construits en mémoire, l'original n'est jamais réécrit :
  1. la grande croix de granit du cimetière (observée sur Wikimedia Commons ; emplacement interprété) ;
  2. des mains courantes en fer sur les volées marquées handrail=yes dans les parcours du projet (OpenStreetMap) ;
  3. la statue du parvis : figure en bronze patiné (Tripo 3D) sur un socle de granit refait aux cotes de l'ancien,
     l'objet « évocation » d'origine est masqué, pas supprimé.
Aucun pixel de photo n'est utilisé.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def _mat(nom, base, couleur=None, rugo=None, metal=None):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    src = bpy.data.materials.get(base)
    m = src.copy() if src else bpy.data.materials.new(nom)
    m.name = nom; m.use_nodes = True
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b and couleur:
        e = b.inputs["Base Color"]
        for l in list(e.links):
            m.node_tree.links.remove(l)
        e.default_value = couleur; m.diffuse_color = couleur
    if b and rugo is not None:
        for l in list(b.inputs["Roughness"].links):
            m.node_tree.links.remove(l)
        b.inputs["Roughness"].default_value = rugo
    if b and metal is not None:
        for l in list(b.inputs["Metallic"].links):
            m.node_tree.links.remove(l)
        b.inputs["Metallic"].default_value = metal
    return m


def _objet(nom, bm, mats, coll):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # Projection cubique en mètres, pour que le grain des matériaux du projet s'applique sans étirement.
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (c.x, c.y) if ax == 2 else ((c.y, c.z) if ax == 0 else (c.x, c.z))
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(nom, me); coll.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = False
    return ob


def _boite(bm, c, dx, dy, z0, z1, rot=0., mi=0):
    """Boîte centrée en c (x, y), demi-côtés dx, dy, tournée de rot autour de Z."""
    R = Matrix.Rotation(rot, 3, "Z"); vs = []
    for z in (z0, z1):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = R @ Vector((sx * dx, sy * dy, 0)); vs.append(bm.verts.new((c.x + p.x, c.y + p.y, z)))
    for q in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        f = bm.faces.new([vs[k] for k in q]); f.material_index = mi


def _barre(bm, a, b, r, n=8, mi=0):
    """Cylindre de rayon r entre deux points."""
    d = b - a
    if d.length < 1e-4:
        return
    q = d.normalized().to_track_quat("Z", "Y"); M = q.to_matrix()
    c0 = [bm.verts.new(a + M @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0))) for i in range(n)]
    c1 = [bm.verts.new(v.co + d) for v in c0]
    for i in range(n):
        j = (i + 1) % n; f = bm.faces.new((c0[i], c0[j], c1[j], c1[i])); f.material_index = mi
    for cc in (c0, c1[::-1]):
        f = bm.faces.new(cc); f.material_index = mi


# ------------------------------------------------------------ 1. croix du cimetière
def croix(scene, cfg, coll, rue, sonde):
    e = cfg["croix"]; base = Vector((e["x"], e["y"], 0)); j = []
    cote = e.get("socle", 1.6) / 2
    # On cherche, près de l'emplacement interprété, un sol libre : aucun ouvrage plus haut que 12 cm sous l'emprise.
    meilleur = None
    for dx in (0, .5, -.5, 1., -1.):
        for dy in (0, .5, -.5, 1., -1.):
            c = base + Vector((dx, dy, 0)); zs = []
            for u in (-1, -.5, 0, .5, 1):
                for v in (-1, -.5, 0, .5, 1):
                    zs.append(sonde.sol(Vector((c.x + u * cote, c.y + v * cote, e.get("z", 27.6))), 2.5, 2.5))
            gene = max(zs) - min(zs)
            if meilleur is None or gene < meilleur[0] - .02:
                meilleur = (gene, c, min(zs))
    gene, c, z = meilleur
    rot = math.radians(e.get("rot", 0.))
    pierre = bpy.data.materials.get("Village  •  Pierre taillée")
    bm = bmesh.new()
    # Deux degrés, un dé mouluré, le fût chanfreiné, la croix aux bras courts.
    _boite(bm, c, cote, cote, z - .05, z + .22, rot)
    _boite(bm, c, cote - .26, cote - .26, z + .22, z + .46, rot)
    _boite(bm, c, .42, .42, z + .46, z + .60, rot)
    _boite(bm, c, .34, .34, z + .60, z + 1.42, rot)
    _boite(bm, c, .40, .40, z + 1.42, z + 1.54, rot)
    h0 = z + 1.54; h1 = h0 + e.get("fut", 2.35)
    _barre(bm, Vector((c.x, c.y, h0)), Vector((c.x, c.y, h1)), .15, 8)
    bras = e.get("bras", .52); hb = h1 - .55
    R = Matrix.Rotation(rot, 3, "Z") @ Vector((1, 0, 0))
    _boite(bm, Vector((c.x, c.y, 0)), bras, .11, hb - .11, hb + .11, rot)
    _boite(bm, Vector((c.x, c.y, 0)), .11, .11, h1, h1 + .12, rot)
    ob = _objet("Croix du cimetière • granit", bm, [pierre], coll)
    ob["msm_source"] = "Observée : Wikimedia Commons, catégorie « Cimetière communal (Le Mont-Saint-Michel) ». Emplacement et cotes interprétés."
    j.append(dict(ouvrage="croix du cimetière", centre=[round(c.x, 2), round(c.y, 2)], sol=round(z, 2), denivele_emprise=round(gene, 2),
                  hauteur=round(h1 + .12 - z, 2), triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    return j


# ------------------------------------------------------------ 2. mains courantes
def mains_courantes(scene, cfg, coll, rue, sonde):
    j = []; fer = _mat("Venelles • fer peint", "L’atelier • fer", (.035, .037, .04, 1.), .45, .6)
    for e in cfg.get("mains_courantes", []):
        pts = [Vector(p) for p in e["xyz"]]
        # Rééchantillonne tous les 25 cm le long du tracé.
        L = [0.]
        for a, b in zip(pts, pts[1:]):
            L.append(L[-1] + (Vector((b.x - a.x, b.y - a.y, 0))).length)
        if L[-1] < .8:
            j.append(dict(main_courante=e["nom"], etat="trop courte")); continue
        def at(s):
            for k in range(len(pts) - 1):
                if L[k + 1] >= s:
                    f = (s - L[k]) / max(L[k + 1] - L[k], 1e-6); return pts[k].lerp(pts[k + 1], f)
            return pts[-1]
        n = max(2, int(L[-1] / .25) + 1); ss = [L[-1] * i / (n - 1) for i in range(n)]
        # Côté : le mur le plus proche, mesuré à 60 cm au-dessus du tracé, sur l'ensemble de la volée.
        cotes = {}
        for sgn in (1, -1):
            ds = []
            for s in ss[1:-1:2] or ss:
                p = at(s); t = at(min(s + .3, L[-1])) - at(max(s - .3, 0)); t.z = 0; t.normalize()
                d = Vector((-t.y, t.x, 0)) * sgn
                r = sonde.mur(Vector((p.x, p.y, sonde.sol(p) + .6)), d, 1.8)
                ds.append((r[0] - Vector((p.x, p.y, r[0].z))).length if r else 9.)
            cotes[sgn] = sorted(ds)[len(ds) // 2]
        sgn = min(cotes, key=cotes.get)
        if cotes[sgn] > 1.6:
            j.append(dict(main_courante=e["nom"], etat="pas de mur porteur à moins de 1,6 m", distances=cotes)); continue
        rail = []; supports = []
        for i, s in enumerate(ss):
            p = at(s); t = at(min(s + .3, L[-1])) - at(max(s - .3, 0)); t.z = 0; t.normalize()
            d = Vector((-t.y, t.x, 0)) * sgn; sol = sonde.sol(p)
            r = sonde.mur(Vector((p.x, p.y, sol + .6)), d, 2.2)
            if not r:
                continue
            q = r[0] + r[1] * .075; q.z = sol + e.get("h", .9)
            rail.append(q); supports.append((r[0], q))
        # Lisse la hauteur (le sol des marches est en dents de scie) : moyenne glissante sur 5 points.
        zs = [q.z for q in rail]
        for i, q in enumerate(rail):
            w = zs[max(0, i - 2): i + 3]; q.z = sum(w) / len(w)
        bm = bmesh.new()
        for a, b in zip(rail, rail[1:]):
            _barre(bm, a, b, .022, 8)
        pas = max(1, int(round(1.2 / .25)))
        for k in list(range(0, len(supports), pas)) + [len(supports) - 1]:
            m, q = supports[k]; ancre = Vector((m.x, m.y, rail[k].z - .07))
            _barre(bm, ancre, Vector((q.x, q.y, rail[k].z - .07)), .011, 6)
            _barre(bm, Vector((q.x, q.y, rail[k].z - .07)), rail[k], .011, 6)
            _boite(bm, Vector((m.x, m.y, 0)), .035, .035, rail[k].z - .12, rail[k].z - .02, math.atan2(q.y - m.y, q.x - m.x))
        if not rail:
            j.append(dict(main_courante=e["nom"], etat="mur introuvable")); continue
        ob = _objet("Main courante • " + e["nom"], bm, [fer], coll)
        ob["msm_source"] = "OpenStreetMap via Parcours.json : handrail=yes. Côté et fixation interprétés (au mur le plus proche)."
        j.append(dict(main_courante=e["nom"], points=len(rail), cote="gauche" if sgn > 0 else "droite", distance_mur=round(cotes[sgn], 2),
                      triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    return j


# ------------------------------------------------------------ 3. statue du parvis
def statue(scene, cfg, coll, rue, sonde):
    e = cfg["statue"]; j = []
    ancien = bpy.data.objects.get(e["masquer"])
    if not ancien:
        return [dict(statue="objet d’origine introuvable", etat="non traité")]
    if e.get("mode") == "patine":
        # Repli : même géométrie, bronze sombre par surcharge au niveau de l'objet.
        bronze = _mat("Venelles • bronze patiné", "L’atelier • bronze", (.10, .085, .06, 1.), .5, .85)
        for s in ancien.material_slots:
            if s.material and "bronze" in s.material.name:
                s.link = "OBJECT"; s.material = bronze
        return [dict(statue=ancien.name, etat="patine surchargée")]
    ancien.hide_render = True; ancien.hide_viewport = True
    j.append(dict(masque=ancien.name, raison="remplacée par la statue en bronze patiné et son socle refait"))
    pierre = bpy.data.materials.get("Village  •  Pierre taillée")
    bm = bmesh.new()
    for b in e["socle"]:                       # boîtes [xmin, ymin, zmin, xmax, ymax, zmax] relevées sur l'ancien socle
        c = Vector(((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, 0)); _boite(bm, c, (b[3] - b[0]) / 2, (b[4] - b[1]) / 2, b[2], b[5])
    _objet("Statue du parvis • socle de granit", bm, [pierre], coll)
    gab = rue.importer_gabarit(e["glb"], cfg["kit"][e["glb"]], bpy.data.collections["Habillage • gabarits du mobilier"])
    p = Vector(e["pied"]); regard = Vector((e["regard"][0], e["regard"][1], 0)).normalized()
    # poser() tourne −Y local vers n : la figure du gabarit regarde −Y.
    inst = rue.poser(coll, gab, "Statue du parvis • bronze patiné", p, regard, e.get("angle", 0.))
    j.append(dict(statue=inst.name, pied=[round(c, 2) for c in p], etat="posée"))
    return j


def construire(scene, cfg, coll, rue):
    sonde = rue.Sonde(scene); j = []
    if "croix" in cfg:
        j += croix(scene, cfg, coll, rue, sonde)
    j += mains_courantes(scene, cfg, coll, rue, sonde)
    if "statue" in cfg:
        j += statue(scene, cfg, coll, rue, sonde)
    return j
