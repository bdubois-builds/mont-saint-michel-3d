"""Vie des intérieurs : compléments posés dans les six rez-de-chaussée déjà ouverts de la maquette (Auberge
Saint-Pierre, Grès de la baie, Maison des venelles, Le Fournil du Mont, L'Atelier des Marées, Le Cabinet de marine).

Module de rue.py (clé "modules" de rue-interieurs-existants.json) ; les réglages sont dans la clé "interieurs".
Tout l'intérieur est une proposition scénographique : seules la façade, la porte et la largeur sur rue des maisons
viennent de la maquette. Rien n'est déplacé, masqué ni découpé dans le mobilier d'origine.

Chaque objet est posé par lancer de rayons : un rayon vertical part sous les luminaires et s'arrête sur le premier
plateau ou le sol rencontré ; un objet mural cherche le parement par un rayon horizontal. Les rayons ne voient que
la maquette et les vagues précédentes (les compléments ne s'empilent pas entre eux, sauf `sur` explicite).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

SOURCE = "proposition scénographique (intérieur interprété) ; objets Tripo 3D ou dessinés en bpy"
ICI = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- matériaux
def matiere(nom, couleur, rugosite=.7, emission=None):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = couleur; b.inputs["Roughness"].default_value = rugosite; m.diffuse_color = couleur
    if emission:
        b.inputs["Emission Color"].default_value = emission[0]; b.inputs["Emission Strength"].default_value = emission[1]
    return m


def mat(rue, spec):
    """Matériau du projet s'il existe (nom exact), sinon teinte de secours "#rrggbb"."""
    if isinstance(spec, list):
        for n in spec[:-1]:
            if n in bpy.data.materials:
                return bpy.data.materials[n]
        return matiere("Vie • " + spec[-1], rue.teinte(spec[-1]), .75)
    return bpy.data.materials.get(spec) or matiere("Vie • " + spec, rue.teinte(spec) if spec.startswith("#") else (.6, .6, .6, 1), .75)


# ---------------------------------------------------------------- gabarits Tripo
def gabarit(nom, fiche, coll_gabarits):
    """Comme rue.importer_gabarit, avec redressement d'un objet couché (`aplatir`) : plus petit axe d'inertie vers Z."""
    cle = "Gabarit • " + nom + " • interieurs-existants"
    if cle in bpy.data.collections:
        return bpy.data.collections[cle]
    chemin = os.path.join(ICI, "kit", nom + ".glb")
    if not os.path.exists(chemin):
        chemin = os.path.join(ICI, "..", "..", "kit", nom + ".glb")
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    mailles = [o for o in neufs if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in mailles:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.parent = None
    if fiche.get("aplatir"):
        pts = [Vector(v.co) for o in mailles for v in o.data.vertices]
        c = sum(pts, Vector()) / len(pts)
        cov = [[sum((p[i] - c[i]) * (p[j] - c[j]) for p in pts) / len(pts) for j in range(3)] for i in range(3)]
        # vecteur propre de plus petite valeur propre par itération inverse approchée (puissance sur trace*I - cov)
        tr = cov[0][0] + cov[1][1] + cov[2][2]
        M = Matrix([[(tr if i == j else 0) - cov[i][j] for j in range(3)] for i in range(3)])
        v = Vector((0.1, 0.2, 1.0))
        for _ in range(60):
            v = (M @ v).normalized()
        if v.z < 0:
            v = -v
        q = v.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
        for o in mailles:
            o.data.transform(q)
    inc = fiche.get("incliner", [0., 0.])
    rot = Matrix.Rotation(math.radians(fiche.get("tourner", 0.)), 4, "Z") @ Matrix.Rotation(math.radians(inc[1]), 4, "Y") @ Matrix.Rotation(math.radians(inc[0]), 4, "X")
    for o in mailles:
        o.data.transform(rot)
    pts = [Vector(v.co) for o in mailles for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ax = {"x": 0, "y": 1, "z": 2}[fiche.get("mesure", "z")]
    k = fiche["taille"] / (hi[ax] - lo[ax])
    anc = fiche.get("ancre", [.5, .5, 0.])
    piv = Vector([lo[i] + (hi[i] - lo[i]) * anc[i] for i in range(3)])
    m = Matrix.Scale(k, 4) @ Matrix.Translation(-piv)
    c = bpy.data.collections.new(cle); coll_gabarits.children.link(c)
    for o in neufs:
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        if o.type == "MESH":
            o.data.transform(m); o.name = cle + " • maille"; c.objects.link(o)
            o["msm_source"] = "Tripo 3D, texte vers modèle, " + fiche.get("tache", "")
        else:
            bpy.data.objects.remove(o)
    c["dims"] = [round((hi[i] - lo[i]) * k, 3) for i in range(3)]
    return c


# ---------------------------------------------------------------- géométrie dessinée
def maille(nom, coll, bm, mats):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = SOURCE
    for p in me.polygons:
        p.use_smooth = False
    return ob


def boite(bm, c, dims, rz=0., mi=0, rx=0.):
    r = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Diagonal((dims[0], dims[1], dims[2], 1))
    res = bmesh.ops.create_cube(bm, size=1., matrix=r)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def cylindre(bm, a, b, rayon, n=10, mi=0):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    r = Matrix.Translation((a + b) / 2) @ q
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=rayon, radius2=rayon, depth=L, matrix=r)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def dessiner(coll, e, p, cap, rue, rng):
    """Petits ouvrages dessinés : linge, papier, cordages, rouleaux, pelle, étendoir. Repère local : X le long de cap."""
    g = e["dessin"]; bm = bmesh.new(); R = Matrix.Rotation(cap, 4, "Z")
    L = lambda x, y, z: p + R @ Vector((x, y, z))
    mats = [mat(rue, m) for m in e.get("mats", ["#d8d0c0"])]
    if g == "pile":                 # pile de feuilles ou de serviettes : n plaques légèrement décalées
        n = e.get("n", 6); ep = e.get("ep", .004); lx, ly = e.get("lxy", (.42, .3))
        for i in range(n):
            boite(bm, L(rng.uniform(-.01, .01), rng.uniform(-.01, .01), ep * (i + .5)), (lx, ly, ep * .9), cap + rng.uniform(-.05, .05), i % len(mats))
    elif g == "plateau":            # planche ou plaque posée à plat
        lx, ly, ez = e.get("lxyz", (.45, .28, .025))
        boite(bm, L(0, 0, ez / 2), (lx, ly, ez), cap, 0)
    elif g == "torchon":            # linge plié pendu sur un rebord : deux pans
        lx, h = e.get("lh", (.3, .38))
        boite(bm, L(0, -.012, -h / 2), (lx, .006, h), cap, 0); boite(bm, L(0, .012, -h * .35), (lx, .006, h * .7), cap, 0)
    elif g == "rouleaux":           # cartes ou papiers roulés
        for i in range(e.get("n", 4)):
            lg = rng.uniform(.5, .75); r = rng.uniform(.025, .04); y = (i - 1.5) * .085; zz = r + (.06 if i in (1,) else 0)
            a = rng.uniform(-.25, .25)
            cylindre(bm, L(-lg / 2 * math.cos(a), y - lg / 2 * math.sin(a), zz), L(lg / 2 * math.cos(a), y + lg / 2 * math.sin(a), zz), r, 12, i % len(mats))
    elif g == "cordage":            # glène de cordage lovée à plat
        bm2 = bmesh.new(); tours = e.get("tours", 7); r0 = e.get("r0", .08); pas = e.get("pas", .028); d = e.get("d", .024)
        N = tours * 24
        pts = [L((r0 + pas * k / 24) * math.cos(k / 24 * 2 * math.pi), (r0 + pas * k / 24) * math.sin(k / 24 * 2 * math.pi), d / 2 + (.004 if k % 48 < 24 else 0)) for k in range(N)]
        for i in range(N - 1):
            cylindre(bm, pts[i], pts[i + 1] + (pts[i + 1] - pts[i]) * .15, d / 2, 6, 0)
        bm2.free()
    elif g == "pelle":              # pelle à enfourner appuyée au mur : manche et palette
        lg = e.get("long", 1.9); inc = math.radians(e.get("incl", 14))
        bas = L(0, 0, 0); haut = L(0, lg * math.sin(inc), lg * math.cos(inc))
        cylindre(bm, bas + Vector((0, 0, .32)), haut, .016, 8, 0)
        boite(bm, L(0, .32 * math.sin(inc) / 2, .17), (.3, .012, .34), cap, 0, rx=-inc)
    elif g == "etendoir":           # fil tendu entre deux points du mur, feuilles pincées
        lg = e.get("long", 1.6); z = e.get("z", 0.)
        cylindre(bm, L(-lg / 2, 0, z), L(lg / 2, 0, z), .0025, 6, 0)
        n = e.get("n", 5); fl = e.get("feuille", (.28, .36))
        for i in range(n):
            x = -lg / 2 + lg * (i + .5) / n + rng.uniform(-.03, .03)
            boite(bm, L(x, rng.uniform(-.004, .004), z - fl[1] / 2 - .01), (fl[0], .002, fl[1]), cap + rng.uniform(-.06, .06), 1 + i % (len(mats) - 1))
            boite(bm, L(x, 0, z + .005), (.018, .012, .04), cap, 0)
    elif g == "coussins":           # coussins carrés arrondis posés de biais
        for i, (dx, rz) in enumerate(e.get("places", [(-.25, .2), (.25, -.15)])):
            c = L(dx, 0, .09)
            res = bmesh.ops.create_cube(bm, size=1., matrix=Matrix.Translation(c) @ Matrix.Rotation(cap + rz, 4, "Z") @ Matrix.Rotation(-.35, 4, "X") @ Matrix.Diagonal((.4, .14, .38, 1)))
            vs = res["verts"]
            for f in {f for v in vs for f in v.link_faces}:
                f.material_index = i % len(mats)
            bmesh.ops.bevel(bm, geom=list({ed for v in vs for ed in v.link_edges}), offset=.05, segments=2, affect="EDGES")
    elif g == "plaid":              # plaid plié en quatre posé sur une assise
        lx, ly, ez = e.get("lxyz", (.55, .4, .05))
        res = bmesh.ops.create_cube(bm, size=1., matrix=Matrix.Translation(L(0, 0, ez / 2)) @ Matrix.Rotation(cap, 4, "Z") @ Matrix.Diagonal((lx, ly, ez, 1)))
        bmesh.ops.bevel(bm, geom=list({ed for v in res["verts"] for ed in v.link_edges}), offset=.02, segments=2, affect="EDGES")
    elif g == "egouttoir":          # égouttoir de bois : socle et barreaux
        lx = e.get("long", .42)
        boite(bm, L(0, 0, .01), (lx, .22, .02), cap, 0)
        for i in range(9):
            x = -lx / 2 + .03 + i * (lx - .06) / 8
            for y in (-.08, .08):
                cylindre(bm, L(x, y, .02), L(x, y, .13), .005, 6, 0)
    return maille(e.get("nom", "Vie • " + g), coll, bm, mats)


# ---------------------------------------------------------------- pose
def tirer(sonde, x, y, z_haut, bas=3.):
    r = sonde.rayon(Vector((x, y, z_haut)), Vector((0, 0, -1)), bas)
    return r


def construire(scene, cfg, coll, rue):
    C = cfg["interieurs"]; kit = cfg.get("kit_interieurs", {}); journal = []
    rng = random.Random(cfg.get("graine", 1976))
    gab_coll = bpy.data.collections.get("Habillage • gabarits du mobilier")
    if not gab_coll:
        gab_coll = bpy.data.collections.new("Habillage • gabarits du mobilier"); scene.collection.children.link(gab_coll)
        gab_coll.hide_render = True; gab_coll.hide_viewport = True
    sonde = rue.Sonde(scene)
    plans = []
    # 1. tous les relevés d'abord, sur la scène sans compléments
    for piece in C["pieces"]:
        sol = piece["sol"]
        for e in piece["objets"]:
            x, y = e["p"]
            if "mur" in e:          # objet mural : rayon horizontal à la hauteur demandée
                d = Vector((e["mur"][0], e["mur"][1], 0)).normalized()
                o = Vector((x, y, sol + e["h"]))
                r = sonde.rayon(o, d, 3.)
                plans.append((piece, e, ("mur", r, d)))
                continue
            zh = sol + e.get("depuis", 1.42)
            r = tirer(sonde, x, y, zh, e.get("bas", 2.2))
            # contrôle d'assise : quatre rayons au bord de l'empreinte
            rr = e.get("assise", .06); bord = []
            for dx, dy in ((rr, 0), (-rr, 0), (0, rr), (0, -rr)):
                b = tirer(sonde, x + dx, y + dy, zh, e.get("bas", 2.2)); bord.append(round(b[0].z, 3) if b else None)
            plans.append((piece, e, ("sol", r, bord)))
    # 2. construction
    for i, (piece, e, (genre, r, extra)) in enumerate(plans):
        nom = f"{piece['cle']} • {e.get('glb', e.get('dessin', 'objet'))} • {i:02d}"
        if r is None:
            journal.append(dict(piece=piece["nom"], objet=nom, etat="aucun support")); continue
        loc, nor, ob = r
        if genre == "mur":
            d = extra; n = -d
            p = loc + n * e.get("ecart", .01); p.z = loc.z
            cap = math.atan2(n.y, n.x) + math.pi / 2
            if (loc - Vector((e["p"][0], e["p"][1], loc.z))).length > e.get("portee", 1.2):
                journal.append(dict(piece=piece["nom"], objet=nom, etat="mur trop loin", dist=round((loc - Vector((e["p"][0], e["p"][1], loc.z))).length, 2))); continue
        else:
            p = Vector((e["p"][0], e["p"][1], loc.z + e.get("dz", 0.)))
            if "h_sol" in e:        # posé sur un autre complément (coffre…) : hauteur mesurée de son dessus
                p.z = piece["sol"] + e["h_sol"]
            if "decal" in e:        # linge au bord d'un plateau : le rayon vise le plateau, l'objet glisse au chant
                p.x += e["decal"][0]; p.y += e["decal"][1]
            cap = math.radians(e.get("cap", 0.) + rng.uniform(-6, 6) * e.get("vary", 1.))
            bord = [b for b in extra if b is not None]
            ecart = max(abs(b - loc.z) for b in bord) if bord else 0.
            if ecart > .03:
                journal.append(dict(piece=piece["nom"], objet=nom, avertissement="assise inégale", ecart=round(ecart, 3), support=ob.name if ob else None))
        if "glb" in e:
            g = gabarit(e["glb"], kit[e["glb"]], gab_coll)
            k = e.get("echelle", 1.) * (1 + rng.uniform(-.04, .04) * e.get("vary", 1.))
            inst = bpy.data.objects.new(nom, None); inst.instance_type = "COLLECTION"; inst.instance_collection = g
            inst.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(cap, 4, "Z") @ Matrix.Scale(k, 4)
            inst.empty_display_size = .1; coll.objects.link(inst); inst["msm_source"] = SOURCE
            dims = [round(v * k, 3) for v in g["dims"]]
        else:
            ob2 = dessiner(coll, dict(e, nom=nom), p, cap, rue, rng); dims = [round(v, 3) for v in ob2.dimensions]
        journal.append(dict(piece=piece["nom"], objet=nom, pos=[round(c, 3) for c in p], support=ob.name if ob else None,
                            hauteur_sur_sol=round(p.z - piece["sol"], 3), dims=dims, etat="posé"))
    # 3. lumières d'appoint
    for piece in C["pieces"]:
        for j, L in enumerate(piece.get("lumieres", [])):
            ld = bpy.data.lights.new(f"{piece['cle']} • appoint {j}", "POINT"); ld.energy = L["w"]; ld.color = L.get("couleur", (1., .72, .46))
            ld.shadow_soft_size = L.get("r", .25)
            lo = bpy.data.objects.new(ld.name, ld); lo.location = (L["p"][0], L["p"][1], piece["sol"] + L["h"]); coll.objects.link(lo)
            journal.append(dict(piece=piece["nom"], lumiere=ld.name, w=L["w"], pos=[round(c, 2) for c in lo.location], etat="allumée"))
    # 4. caméras de contrôle
    cc = bpy.data.collections.get("Photographies • intérieurs (compléments)")
    if not cc:
        cc = bpy.data.collections.new("Photographies • intérieurs (compléments)"); scene.collection.children.link(cc)
    for v in C.get("cameras", []):
        cd = bpy.data.cameras.new(v["nom"]); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.
        cd.lens = 18. / math.tan(math.radians(v["fov"]) / 2.); cd.clip_start = .05
        cam = bpy.data.objects.new(v["nom"], cd)
        az = math.radians(v["az"]); pt = math.radians(v["pitch"])
        d = Vector((math.sin(az) * math.cos(pt), math.cos(az) * math.cos(pt), math.sin(pt)))
        cam.location = (v["x"], v["y"], v["zc"]); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cc.objects.link(cam)
        journal.append(dict(camera=v["nom"], etat="créée"))
    return journal
