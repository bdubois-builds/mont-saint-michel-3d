"""Compléments de silhouette du Mont, d'après les photos prises depuis la grève et le gué (Panoramax, consultation seule).

Module appelé par rue.py : construire(scene, cfg, coll, rue) -> journal. Trois ouvrages, tous AJOUTÉS à la maquette :
  1. souches de cheminée : les 122 souches du modèle mesurent 0,3 × 0,3 × 0,4 m ; chacune est enrobée par une souche de
     taille réelle (fût de granit ou de brique, couronnement, mitrons), et les maisons qui n'en ont pas en reçoivent aux
     extrémités de leurs faîtages. Positions relevées sur le maillage, dimensions interprétées d'après les photos ;
  2. masses d'arbres là où les photos montrent un couvert que la maquette n'a pas ou a plus bas (instances de copies
     assombries des arbres de la pépinière du projet, posées sur le relief par lancer de rayon) ;
  3. pavillon de la tour du Roy : mât et drapeau tricolore, observés sur trois photos de la grève.
Aucun volume du scan n'est déplacé, déformé ni masqué. Les réglages viennent de la clé « silhouette » de la configuration.
"""
import bpy, bmesh, math, random, re
from mathutils import Vector, Matrix

SOURCE = "restitution d’après photos Panoramax 2023-2024 (grève et gué), forme interprétée"


# ---------------------------------------------------------------- relevé des toits
def _toit_brique(me):
    noms = [m.name if m else "" for m in me.materials]
    return {i for i, n in enumerate(noms) if n.startswith("Toitures du bourg")}, {i for i, n in enumerate(noms) if "brique" in n}


def relever_maison(ob):
    """Faîtages (arêtes horizontales entre deux versants opposés) et souches déjà modélisées d'une maison."""
    me = ob.data; toit, brique = _toit_brique(me)
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(ob.matrix_world); bm.normal_update()
    segs = []
    for e in bm.edges:
        f = e.link_faces
        if len(f) != 2 or f[0].material_index not in toit or f[1].material_index not in toit:
            continue
        p, q = e.verts[0].co.copy(), e.verts[1].co.copy(); L = (p - q).length
        if L < .5 or abs(p.z - q.z) > .12 * L:
            continue
        n1, n2 = f[0].normal, f[1].normal
        if n1.z < .15 or n2.z < .15 or n1.x * n2.x + n1.y * n2.y > -.02:
            continue
        if (f[0].calc_center_median().z + f[1].calc_center_median().z) / 2 > (p.z + q.z) / 2 - .05:
            continue
        pente = math.degrees(math.acos(max(-1., min(1., (n1.z + n2.z) / 2))))
        segs.append([p, q, pente])
    souches = []
    vus = set()
    for f in bm.faces:
        if f.material_index not in brique or f.index in vus:
            continue
        pile = [f]; vus.add(f.index); pts = []
        while pile:
            g = pile.pop(); pts += [v.co.copy() for v in g.verts]
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in vus and h.material_index in brique:
                        vus.add(h.index); pile.append(h)
        c = sum(pts, Vector()) / len(pts)
        souches.append((Vector((c.x, c.y, min(q.z for q in pts))), max(q.z for q in pts)))
    bm.free()
    # chaîner les arêtes colinéaires qui se touchent
    lignes = []
    while segs:
        p, q, pente = segs.pop(); change = True
        while change:
            change = False
            for s in segs:
                d1 = (q - p).normalized(); d2 = (s[1] - s[0]).normalized()
                if abs(d1.dot(d2)) < .97:
                    continue
                for a, b in ((s[0], s[1]), (s[1], s[0])):
                    if (a - q).length < .08:
                        q = b; segs.remove(s); change = True; break
                    if (b - p).length < .08:
                        p = a; segs.remove(s); change = True; break
                if change:
                    break
        lignes.append((p, q, pente))
    return lignes, souches


# ---------------------------------------------------------------- géométrie
class Lot:
    """Accumule des boîtes orientées dans un seul maillage, avec des UV métriques."""

    def __init__(self, rue):
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []; self.rue = rue

    def _mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def prisme(self, mat, bas, haut):
        """bas, haut : deux listes de points (même nombre, même sens) ; faces latérales + dessus."""
        mx, mz = self.rue.motif(mat, (1., 1.)); i = self._mat(mat); n = len(bas)
        vb = [self.bm.verts.new(p) for p in bas]; vh = [self.bm.verts.new(p) for p in haut]
        faces = [[vb[k], vb[(k + 1) % n], vh[(k + 1) % n], vh[k]] for k in range(n)] + [vh]
        for vs in faces:
            try:
                f = self.bm.faces.new(vs)
            except ValueError:
                continue
            f.material_index = i
            pts = [v.co for v in vs]; nrm = (pts[1] - pts[0]).cross(pts[-1] - pts[0])
            if nrm.length < 1e-9:
                continue
            nrm.normalize()
            ax = Vector((0, 0, 1)) if abs(nrm.z) < .7 else Vector((1, 0, 0))
            u = ax.cross(nrm).normalized(); w = nrm.cross(u)
            for lp in f.loops:
                lp[self.uv].uv = (lp.vert.co.dot(u) / mx, lp.vert.co.dot(w) / mz)

    def boite(self, mat, o, t, n, u0, u1, d0, d1, z0, z1):
        c = [(u0, d0), (u1, d0), (u1, d1), (u0, d1)]
        P = lambda u, d, z: Vector((o.x + t.x * u + n.x * d, o.y + t.y * u + n.y * d, z))
        self.prisme(mat, [P(u, d, z0) for u, d in c], [P(u, d, z1) for u, d in c])

    def objet(self, nom, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = SOURCE
        return ob


def _mat(rue, nom, base, couleur, part):
    return rue.variante(base, nom, couleur, part)


# ---------------------------------------------------------------- 1. souches de cheminée
def _souche(lot, rng, p, mats, o, th, n, pente, zmin_haut=0.):
    """Une souche maçonnée à cheval sur le faîtage : fût, couronnement en saillie et mitrons."""
    granit, taille, brique, mitron = mats
    ep = rng.uniform(.5, .7); large = rng.uniform(1.0, 1.6); h = max(rng.uniform(*p.get("hauteur", (1.1, 1.7))), zmin_haut)
    chute = .25 + (large / 2) * math.tan(math.radians(min(max(pente, 20.), 62.)))
    m = brique if rng.random() < p.get("part_brique", .3) else granit
    z0 = o.z - chute; z1 = o.z + h
    lot.boite(m, o, th, n, -ep / 2, ep / 2, -large / 2, large / 2, z0, z1)
    lot.boite(taille, o, th, n, -ep / 2 - .05, ep / 2 + .05, -large / 2 - .05, large / 2 + .05, z1, z1 + .09)
    nm = max(1, min(3, round(large / .5)))
    for i in range(nm):
        d = (i - (nm - 1) / 2) * (large - .3) / nm * 1.1; hp = rng.uniform(.26, .4)
        lot.boite(mitron, o, th, n, -.1, .1, d - .1, d + .1, z1 + .09, z1 + .09 + hp)


def _vers_segment(pt, a, b):
    ab = Vector((b.x - a.x, b.y - a.y)); ap = Vector((pt.x - a.x, pt.y - a.y)); L2 = ab.length_squared
    f = max(0., min(1., ap.dot(ab) / L2)) if L2 > 1e-9 else 0.
    return (ap - ab * f).length


def souches(scene, p, coll, rue, maisons):
    rng = random.Random(p.get("graine", 7)); lot = Lot(rue); journal = []; sonde = rue.Sonde(scene)
    granit = bpy.data.materials.get("Village  •  Moellons de granit") or bpy.data.materials.get("Village  •  Pierre taillée")
    taille = bpy.data.materials.get("Village  •  Pierre taillée") or granit
    brique = _mat(rue, "Silhouette • brique des souches", "L’atelier • brique", p.get("teinte_brique", "#6e4a3c"), p.get("part_teinte_brique", .8))
    mitron = _mat(rue, "Silhouette • mitrons de terre cuite", "Faîtages • terre cuite grisée", p.get("teinte_mitron", "#a0583c"), .6)
    mats = (granit, taille, brique, mitron); enrobees = neuves = 0
    for ob, (lignes, exist) in maisons:
        k1 = k2 = 0
        # a) les souches du modèle mesurent 0,3 × 0,3 × 0,4 m : chacune est enrobée par une souche de taille réelle
        for c, zh in exist:
            proche = min(lignes, key=lambda s: _vers_segment(c, s[0], s[1])) if lignes else None
            if proche and _vers_segment(c, proche[0], proche[1]) < 2.5:
                t = proche[1] - proche[0]; th = Vector((t.x, t.y, 0)).normalized(); pente = proche[2]
            else:                                              # pas de faîtage relevé : la pente du toit donne l'orientation
                g = Vector((0., 0., 0.)); zs = []
                for dx, dy in ((.8, 0), (-.8, 0), (0, .8), (0, -.8)):
                    r = sonde.rayon(Vector((c.x + dx, c.y + dy, c.z + 6.)), Vector((0, 0, -1)), 12.)
                    zs.append(r[0].z if r else c.z)
                g = Vector((zs[0] - zs[1], zs[2] - zs[3], 0))
                nn = g.normalized() if g.length > .15 else Vector((1, 0, 0))
                th = Vector((nn.y, -nn.x, 0)); pente = 45.
            n = Vector((-th.y, th.x, 0))
            _souche(lot, rng, p, mats, c, th, n, pente, zmin_haut=zh - c.z + .55); k1 += 1
        # b) maisons sans souche : une ou deux aux extrémités des faîtages relevés
        if not exist and not any(mot in ob.name for mot in p.get("sans_souche", ("Chapelle", "Église"))):
            poses = []
            for a, b, pente in sorted(lignes, key=lambda s: -(s[1] - s[0]).length):
                L = (b - a).length
                if L < p.get("faitage_min", 2.4):
                    continue
                t = (b - a) / L; th = Vector((t.x, t.y, 0)).normalized(); n = Vector((-th.y, th.x, 0))
                places = [rng.choice((.5, L - .5))] if L < 6.5 else [.5, L - .5]
                for u in places:
                    o = a + t * u
                    if any((o - q).length < 2.2 for q in poses):
                        continue
                    _souche(lot, rng, p, mats, o, th, n, pente); poses.append(o); k2 += 1
        enrobees += k1; neuves += k2
        if k1 or k2:
            journal.append(dict(souches=ob.name, enrobees=k1, neuves=k2))
    ob = lot.objet("Souches de cheminée • bourg", coll)
    journal.append(dict(ouvrage="souches de cheminée", enrobees=enrobees, neuves=neuves,
                        triangles=sum(len(f.vertices) - 2 for f in ob.data.polygons), etat="construit"))
    return journal


# ---------------------------------------------------------------- 2. masses d'arbres
def _dans(poly, x, y):
    ok = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            ok = not ok
    return ok


def gabarits_sombres(rue, p):
    """Copies des arbres de la pépinière avec un feuillage assombri : les photos montrent des masses vert foncé."""
    racine = bpy.data.collections.get("Habillage • gabarits du mobilier"); out = {}
    for nom in p.get("types", ["Pépinière • Feuillu • port arrondi", "Pépinière • Feuillu • port étalé", "Pépinière • Feuillu • port bas"]):
        src = bpy.data.collections.get(nom)
        if not src:
            continue
        cle = "Silhouette • " + nom.replace("Pépinière • ", "")
        c = bpy.data.collections.get(cle)
        if not c:
            c = bpy.data.collections.new(cle); (racine.children if racine else bpy.context.scene.collection.children).link(c)
            c.instance_offset = src.instance_offset
            for o in src.objects:
                if o.type != "MESH":
                    continue
                d = o.copy(); d.data = o.data.copy(); d.name = cle + " • maille"
                for i, m in enumerate(d.data.materials):
                    if m and "Feuillage" in m.name:
                        d.data.materials[i] = rue.variante(m.name, "Silhouette • feuillage sombre", p.get("teinte_feuillage", "#2c4a22"), p.get("part_feuillage", .5))
                d["msm_source"] = "copie d’un arbre de la pépinière du projet, feuillage assombri d’après photos"
                c.objects.link(d)
        out[nom] = c
    return out


def arbres(scene, p, coll, rue):
    from mathutils.bvhtree import BVHTree
    sonde = rue.Sonde(scene); journal = []; sombres = gabarits_sombres(rue, p)
    sols = p.get("sols", ["Versants et grève du Mont", "Assise • flancs du Mont"])
    passe = tuple(p.get("traverser", ["Arbre type", "Modèle •", "Granite • éclat", "Silhouette •"]))
    deja = list(bpy.data.collections["Arbres et buissons"].objects) if "Arbres et buissons" in bpy.data.collections else []
    existants = [(o.location.x, o.location.y) for o in deja]
    # Le sol est lu sur le seul relief (arbre BVH propre) : un rayon de scène s'arrête dans les houppiers déjà en place.
    reliefs = []
    for nom in sols:
        o = bpy.data.objects.get(nom)
        if o and o.type == "MESH":
            reliefs.append((BVHTree.FromObject(o, sonde.dg), o.matrix_world.copy(), o.matrix_world.inverted()))

    def sol_sous(x, y):
        best = None
        for bvh, M, Mi in reliefs:
            loc, nor, _i, _d = bvh.ray_cast(Mi @ Vector((x, y, 200.)), (Mi.to_3x3() @ Vector((0, 0, -1))).normalized(), 400.)
            if loc is not None:
                w = M @ loc
                if best is None or w.z > best[0].z:
                    best = (w, (M.to_3x3() @ nor).normalized())
        return best

    def couvert(pt):
        """Nom du premier ouvrage au-dessus du point (maison, rempart, pavé, mer) ; None si le ciel ou un feuillage."""
        r = sonde.rayon(pt + Vector((0, 0, .25)), Vector((0, 0, 1)), 160.)
        return None if not r or r[2].name.startswith(passe) else r[2].name

    # le pied des nouveaux arbres est calé comme celui des feuillus du projet (écart origine-sol rapporté à l'échelle)
    ech = []
    for o in deja:
        if o.instance_collection and "Feuillu" in o.instance_collection.name:
            r = sol_sous(o.location.x, o.location.y)
            if r:
                ech.append((o.location.z - r[0].z) / o.scale.z)
    ech.sort(); pied = ech[len(ech) // 2] if ech else p.get("pied_gabarit", .33)
    journal.append(dict(calage="pied des feuillus du projet", echantillon=len(ech), mediane=round(pied, 3),
                        quartiles=[round(ech[len(ech) // 4], 3), round(ech[3 * len(ech) // 4], 3)] if ech else None))
    for m in p.get("massifs", []):
        rng = random.Random(m.get("graine", m["nom"])); poly = m["poly"]
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]; poses = []; essais = 0; refus = {}
        while len(poses) < m["n"] and essais < m["n"] * 40:
            essais += 1
            x = rng.uniform(min(xs), max(xs)); y = rng.uniform(min(ys), max(ys))
            if not _dans(poly, x, y):
                continue
            sol = sol_sous(x, y)
            if not sol:
                refus["hors relief"] = refus.get("hors relief", 0) + 1; continue
            if sol[1].z < m.get("pente_max_nz", .35):
                refus["paroi"] = refus.get("paroi", 0) + 1; continue
            if not (m.get("z", [6.6, 1e9])[0] <= sol[0].z <= m.get("z", [6.6, 1e9])[1]):
                refus["altitude"] = refus.get("altitude", 0) + 1; continue
            if any((x - c[0]) ** 2 + (y - c[1]) ** 2 < c[2] ** 2 for c in m.get("eviter", [])):
                refus["dégagement d’un ouvrage"] = refus.get("dégagement d’un ouvrage", 0) + 1; continue
            ecart = m.get("ecart", 2.2)
            if any((x - a) ** 2 + (y - b) ** 2 < ecart ** 2 for a, b, *_ in poses) or any((x - a) ** 2 + (y - b) ** 2 < (ecart * .6) ** 2 for a, b in existants):
                continue
            dessus = couvert(sol[0])
            if dessus:
                refus[dessus[:28]] = refus.get(dessus[:28], 0) + 1; continue
            poses.append((x, y, sol[0].z))
        types = m.get("types", ["Pépinière • Feuillu • port arrondi", "Pépinière • Feuillu • port étalé", "Pépinière • Feuillu • port bas"])
        for i, (x, y, z) in enumerate(poses):
            nom_type = rng.choice(types); gab = sombres.get(nom_type) or bpy.data.collections.get(nom_type)
            if not gab:
                continue
            h = rng.uniform(*m["h"]); e = bpy.data.objects.new(f"Arbre • {m['nom']} • {i:03d}", None)
            e.instance_type = "COLLECTION"; e.instance_collection = gab; e.empty_display_size = .3
            k = h / p.get("hauteur_gabarit", 1.0)                # le gabarit dépasse le sol d'une unité, son pied est enterré
            kx = k * rng.uniform(.85, 1.2) * m.get("etale", 1.)
            e.matrix_world = Matrix.Translation((x, y, z + k * pied - m.get("enfonce", .0))) @ Matrix.Rotation(rng.uniform(0, 6.283), 4, "Z") @ Matrix.Diagonal((kx, kx, k, 1.))
            e["msm_source"] = SOURCE; coll.objects.link(e)
        journal.append(dict(massif=m["nom"], demandes=m["n"], poses=len(poses), essais=essais, refus=refus, etat="planté" if poses else "aucun sol"))
    return journal


# ---------------------------------------------------------------- 3. pavillon de la tour du Roy
def pavillons(scene, p, coll, rue):
    sonde = rue.Sonde(scene); journal = []
    fer = bpy.data.materials.get("L’atelier • ivoire") or bpy.data.materials.get("L’atelier • fer")   # mât peint en clair sur les photos
    bandes = [bpy.data.materials.get("Pavoisement • " + c) for c in ("bleu", "blanc", "rouge")]
    if None in bandes:
        bandes = rue.couleurs_mats(["#1f3a7a", "#ecebe6", "#b3262c"])
    for m in p.get("mats", []):
        x, y = m["xy"]; r = sonde.rayon(Vector((x, y, 80.)), Vector((0, 0, -1)), 90.)
        if not r:
            journal.append(dict(pavillon=m["nom"], etat="support introuvable")); continue
        z0 = r[0].z; H = m.get("mat", 9.); L, h = m.get("drapeau", (3.0, 2.0)); cap = math.radians(m.get("cap", 90.))
        d = Vector((math.sin(cap), math.cos(cap), 0))            # le drapeau flotte vers ce cap (degrés depuis le nord)
        bm = bmesh.new(); n = 8; ray = m.get("rayon", .09)
        bas = [bm.verts.new((x + ray * math.cos(a), y + ray * math.sin(a), z0)) for a in (i * 2 * math.pi / n for i in range(n))]
        haut = [bm.verts.new((x + ray * .7 * math.cos(a), y + ray * .7 * math.sin(a), z0 + H)) for a in (i * 2 * math.pi / n for i in range(n))]
        for i in range(n):
            bm.faces.new([bas[i], bas[(i + 1) % n], haut[(i + 1) % n], haut[i]]).material_index = 0
        bm.faces.new(haut).material_index = 0
        nu, nv = 12, 4; lat = Vector((-d.y, d.x, 0)); g = {}
        for i in range(nu + 1):
            for j in range(nv + 1):
                u = i / nu; onde = .16 * u * math.sin(u * 7.5 + j * .5); tombe = .22 * u * u
                q = Vector((x, y, z0 + H - .15 - h + h * j / nv - tombe)) + d * (.07 + L * u * .97) + lat * onde
                g[i, j] = bm.verts.new(q)
        for i in range(nu):
            for j in range(nv):
                bm.faces.new([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]).material_index = 1 + min(2, i * 3 // nu)
        me = bpy.data.meshes.new("Pavillon • " + m["nom"]); bm.to_mesh(me); bm.free()
        for mt in [fer] + bandes:
            me.materials.append(mt)
        ob = bpy.data.objects.new("Pavillon • " + m["nom"], me); coll.objects.link(ob); ob["msm_source"] = SOURCE
        journal.append(dict(pavillon=m["nom"], support=r[2].name, pied=[round(x, 2), round(y, 2), round(z0, 2)], mat=H,
                            triangles=sum(len(f.vertices) - 2 for f in me.polygons), etat="hissé"))
    return journal


# ---------------------------------------------------------------- assemblage
def construire(scene, cfg, coll, rue):
    p = cfg.get("silhouette", {}); journal = []
    maisons = []
    col = bpy.data.collections.get("Maisons")
    if col and p.get("souches"):
        for ob in col.objects:
            if ob.type == "MESH" and re.match(r"^\d{3}\s", ob.name):
                maisons.append((ob, relever_maison(ob)))
        journal.append(dict(releve="maisons", nombre=len(maisons), faitages=sum(len(m[1][0]) for m in maisons),
                            souches_existantes=sum(len(m[1][1]) for m in maisons)))
    if p.get("souches"):
        journal += souches(scene, p["souches"], coll, rue, maisons)
    if p.get("pavillons"):
        journal += pavillons(scene, p["pavillons"], coll, rue)
    if p.get("arbres"):
        bpy.context.view_layer.update()
        journal += arbres(scene, p["arbres"], coll, rue)
    return journal
