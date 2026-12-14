"""Deux rez-de-chaussée ouverts dans le haut du bourg : un logis d'habitant (maison 067, ruelle de l'Église)
et un atelier d'enseignes de pèlerinage (maison 089, Grande Rue). Appelé par rue.py (clé "modules").

Ce sont des propositions scénographiques. La façade, la place des baies et la largeur sur rue viennent de la
maquette ; tout l'intérieur est interprété. La fabrication d'enseignes de pèlerinage au Mont aux XIVe-XVe siècles
est attestée par des moules en schiste fouillés en 2005 (voir RAPPORT.md) ; la maison 089 n'en est pas le lieu.

Principe repris des scripts d'origine (Historique/Seuils et Ateliers : cadre.py, ouvrir.py, menuiserie.py) :
un repère par pièce (origine au nu extérieur de la façade, au niveau du sol fini ; X le long de la façade vers la
droite quand on regarde la maison, Y vers l'intérieur, Z vertical), une réservation du volume par découpe locale
des maillages qui le traversent, un doublage (sol, murs, plafond à solives), des menuiseries, puis le mobilier.

Chaque maillage découpé est rendu mono-utilisateur et inscrit au journal avec le nombre de faces retirées.
Les objets instanciés qui se trouvent dans le volume sont masqués, jamais supprimés. Rien n'est enregistré dans
Traverse.blend : rue.py construit en mémoire et n'écrit que dans un fichier dérivé.
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix

SOURCE = "proposition scénographique : intérieur interprété, façade et baies d’après la maquette"
PHOTOS = "Photographies • intérieurs (compléments)"
SOLS_EXTERIEURS = ("Pavés", "Versants", "Marches", "Sur les rives", "Moellons • Pavés", "Murets", "Moellons • Murets")


# ---------------------------------------------------------------- repère et matériaux
def repere(p):
    u = Vector((p["u"][0], p["u"][1], 0.)).normalized(); x = Vector((u.y, -u.x, 0.)); o = Vector(p["o"])
    return Matrix(((x.x, u.x, 0., o.x), (x.y, u.y, 0., o.y), (0., 0., 1., o.z), (0., 0., 0., 1.)))


def matiere(nom, couleur, rugosite=.7, metal=0., emission=None, force=0.):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = couleur; b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal; m.diffuse_color = couleur
    if emission:
        b.inputs["Emission Color"].default_value = emission; b.inputs["Emission Strength"].default_value = force
    return m


def dentelle():
    """Voile ajouré : l'opacité suit un semis de cellules, sans image ni motif figuratif."""
    nom = "Intérieurs B • dentelle de rideau"
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.86, .84, .78, 1.); b.inputs["Roughness"].default_value = .9
    b.inputs["Emission Color"].default_value = (.92, .90, .84, 1.); b.inputs["Emission Strength"].default_value = .3   # le voile reste clair vu de la ruelle
    co = t.nodes.new("ShaderNodeTexCoord"); vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 55.; ra = t.nodes.new("ShaderNodeMapRange")
    ra.inputs[1].default_value = .02; ra.inputs[2].default_value = .16; ra.inputs[3].default_value = .96; ra.inputs[4].default_value = .30
    t.links.new(co.outputs["UV"], vo.inputs["Vector"]); t.links.new(vo.outputs["Distance"], ra.inputs[0])
    t.links.new(ra.outputs[0], b.inputs["Alpha"])
    if hasattr(m, "blend_method"):
        m.blend_method = "HASHED"
    m.diffuse_color = (.86, .84, .78, .7)
    return m


def terre_battue():
    """Sol de terre battue : teinte et grain procéduraux en coordonnées d'objet (mètres), sans image."""
    nom = "Intérieurs B • terre battue"
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    co = t.nodes.new("ShaderNodeTexCoord"); n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2
    n1.inputs["Detail"].default_value = 9.; n1.inputs["Roughness"].default_value = .62
    ra = t.nodes.new("ShaderNodeValToRGB"); e0, e1 = ra.color_ramp.elements[0], ra.color_ramp.elements[1]
    e0.position = .32; e0.color = (.085, .062, .042, 1.); e1.position = .72; e1.color = (.20, .155, .105, 1.)
    n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 38.; n2.inputs["Detail"].default_value = 6.
    bu = t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .35; bu.inputs["Distance"].default_value = .012
    t.links.new(co.outputs["Object"], n1.inputs["Vector"]); t.links.new(co.outputs["Object"], n2.inputs["Vector"])
    t.links.new(n1.outputs["Fac"], ra.inputs["Fac"]); t.links.new(ra.outputs["Color"], b.inputs["Base Color"])
    t.links.new(n2.outputs["Fac"], bu.inputs["Height"]); t.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .93; m.diffuse_color = (.15, .11, .075, 1.)
    return m


def palette(rue):
    P = {}
    def prendre(cle, nom, repli):
        P[cle] = bpy.data.materials.get(nom) or matiere("Intérieurs B • " + cle, repli)
    prendre("chaux", "Seuils • Chaux", (.67, .59, .45, 1.))
    prendre("pierre", "Village  •  Pierre taillée", (.45, .43, .40, 1.))
    prendre("moellons", "Village  •  Moellons de granit", (.40, .38, .35, 1.))
    prendre("bois", "Village  •  Bois ancien", (.16, .10, .06, 1.))
    prendre("verre", "Seuils • vitrage fin", (.5, .6, .6, 1.))
    prendre("fer", "Seuils • Quincaillerie", (.05, .055, .07, 1.))
    prendre("laiton", "Seuils • Laiton", (.65, .37, .12, 1.))
    for i in range(7):
        prendre("dalle%d" % i, "Seuils • Dalle %d" % i, (.35, .23, .14, 1.))
        prendre("chene%d" % i, "Seuils • Chêne %d" % i, (.25, .13, .055, 1.))
    P["terre"] = terre_battue()
    P["plancher"] = rue.variante("Village  •  Bois ancien", "Intérieurs B • plancher haut", "#6a4a30", .45)
    P["suie"] = rue.variante("Seuils • Chaux", "Intérieurs B • enduit enfumé", "#8a7a62", .7)
    P["braise"] = bpy.data.materials.get("Fournil • Braises") or matiere("Intérieurs B • braise", (.9, .25, .05, 1.), .6, 0., (1., .28, .05, 1.), 9.)
    P["flamme"] = matiere("Intérieurs B • flamme de chandelle", (1., .75, .4, 1.), .5, 0., (1., .55, .2, 1.), 14.)
    P["cire"] = matiere("Intérieurs B • cire", (.78, .70, .52, 1.), .55)
    P["dentelle"] = dentelle()
    return P


# ---------------------------------------------------------------- géométrie
class Boites:
    """Boîtes et troncs dans le repère de la pièce ; l'objet reçoit la matrice du repère."""
    Q = {"z": (0, 2, 3, 1), "Z": (4, 5, 7, 6), "y": (0, 1, 5, 4), "Y": (2, 6, 7, 3), "x": (0, 4, 6, 2), "X": (1, 3, 7, 5)}

    def __init__(self, rue, graine=1):
        self.rue = rue; self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []
        self.rng = random.Random(graine)

    def _i(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _poser(self, P, mat, faces):
        mx, mz = self.rue.motif(mat, (1., 1.)); i = self._i(mat)
        du, dv = self.rng.random() * 3.1, self.rng.random() * 2.7
        vs = [self.bm.verts.new(p) for p in P]
        for c in faces:
            q = self.Q[c]
            try:
                f = self.bm.faces.new([vs[k] for k in q])
            except ValueError:
                continue
            f.material_index = i
            for lp, k in zip(f.loops, q):
                x, y, z = P[k]
                a, b = ((y, z) if c in "xX" else (x, z) if c in "yY" else (x, y))
                lp[self.uv].uv = ((a + du) / mx, (b + dv) / mz)

    def boite(self, mat, x0, x1, y0, y1, z0, z1, faces="xXyYzZ"):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        self._poser([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], mat, faces)

    def tronc(self, mat, bas, haut, z0, z1):
        """Volume à base et sommet rectangulaires (hotte) : bas et haut = (x0, x1, y0, y1)."""
        P = [(x, y, z0) for y in bas[2:] for x in bas[:2]] + [(x, y, z1) for y in haut[2:] for x in haut[:2]]
        self._poser(P, mat, "xXyYzZ")

    def objet(self, nom, coll, M, source=SOURCE):
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob.matrix_world = M; ob["msm_source"] = source
        return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- réservation
def creuser(ob, inv, lo, hi):
    """Retire d'un maillage ce qui se trouve dans une boîte du repère de la pièce, en recoupant les faces à cheval.
    Retourne le nombre de faces retirées. Les UV et les matériaux des faces conservées ne changent pas."""
    me = ob.data
    if not me.polygons:
        return 0
    mat = inv @ ob.matrix_world
    co = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    v = co @ np.array(mat.to_3x3(), "f").T + np.array(mat.translation, "f")
    idx = np.empty(len(me.loops), "i"); me.loops.foreach_get("vertex_index", idx)
    deb = np.empty(len(me.polygons), "i"); me.polygons.foreach_get("loop_start", deb)
    ok = np.ones(len(me.polygons), bool)
    for i in (2, 0, 1):
        c = v[:, i][idx]
        ok &= np.maximum.reduceat(c, deb) >= lo[i]
        ok &= np.minimum.reduceat(c, deb) <= hi[i]
        if not ok.any():
            return 0
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    F = [bm.faces[int(i)] for i in np.flatnonzero(ok)]; iv = mat.inverted()
    for k in (1, 2, 0):
        nrm = Vector(mat[k][:3]).normalized()
        for x, sg in ((lo[k], 1.), (hi[k], -1.)):
            p = Vector((0., 0., 0.)); p[k] = x; q = iv @ p
            coupe, garde = [], []
            for f in F:
                a = [(g.co - q).dot(nrm) * sg for g in f.verts]
                if min(a) >= -1e-5:
                    garde.append(f)
                elif max(a) > 1e-5:
                    coupe.append(f)
            if coupe:
                ar = {e for f in coupe for e in f.edges}; so = {w for e in ar for w in e.verts}
                res = bmesh.ops.bisect_plane(bm, geom=list(so) + list(ar) + coupe, plane_co=q, plane_no=nrm, dist=8e-6)["geom"]
                garde.extend(f for f in res if isinstance(f, bmesh.types.BMFace) and (f.calc_center_median() - q).dot(nrm) * sg >= -1e-5)
            F = garde
            if not F:
                bm.free(); return 0
    F = [f for f in set(F) if f.is_valid]; nb = len(F)
    if nb:
        bmesh.ops.delete(bm, geom=F, context="FACES")
        if me.users > 1:
            me = me.copy(); ob.data = me                 # maillage mono-utilisateur avant toute écriture
        bm.to_mesh(me); me.update()
    bm.free()
    return nb


def candidats(scene, inv, lo, hi, exclus):
    for ob in scene.objects:
        if ob.type != "MESH" or ob in exclus or ob.hide_render or ob.data.library:
            continue
        m = inv @ ob.matrix_world; pts = [m @ Vector(c) for c in ob.bound_box]
        if any(max(p[i] for p in pts) < lo[i] or min(p[i] for p in pts) > hi[i] for i in range(3)):
            continue
        yield ob


def reserver(scene, p, M, exclus, journal):
    inv = M.inverted(); W = p["W"] / 2; e = p["mur"]; D = p["D"]; H = p["H"]
    boites = [("volume de la pièce", [-W - .10, .06, -.13], [W + .10, e + D + .10, H + .11], ())]
    for o in p["ouvertures"]:
        m = o.get("marge", .0)
        boites.append((o["type"] + " sur rue", [o["x0"] - m, -.50, o["z0"] - (0. if o["type"] == "porte" else m)], [o["x1"] + m, .08, o["z1"] + m], SOLS_EXTERIEURS))
    for titre, lo, hi, sauf in boites:
        for ob in list(candidats(scene, inv, lo, hi, exclus)):
            if sauf and ob.name.startswith(sauf):
                continue
            partage = ob.data.users > 1
            nb = creuser(ob, inv, lo, hi)
            if nb:
                journal.append(dict(piece=p["cle"], decoupe=ob.name, zone=titre, faces_retirees=nb, rendu_mono_utilisateur=partage,
                                    boite=[[round(c, 2) for c in lo], [round(c, 2) for c in hi]], etat="découpé en mémoire"))
    # Objets instanciés (buissons de la pente) restés dans le volume : masqués, non supprimés.
    masques = []
    for ob in scene.objects:
        if ob.type == "EMPTY" and ob.instance_collection and ob not in exclus:
            q = inv @ ob.matrix_world.translation
            if -W - .5 < q.x < W + .5 and -.1 < q.y < e + D + .6 and -1.2 < q.z < H + .8:
                ob.hide_render = True; ob.hide_viewport = True; masques.append(ob.name)
    if masques:
        journal.append(dict(piece=p["cle"], masques=sorted(masques), etat="masqués, non supprimés"))
    # Semis de végétation de la pente (maillages de points sans face, instanciés par nœuds de géométrie) : les points
    # tombés dans le volume sont descendus sous le relief. Rien n'est supprimé et les indices des autres points ne changent pas.
    lo = Vector((-W - .9, -.05, -1.5)); hi = Vector((W + .9, e + D + .9, H + 1.))
    for ob in scene.objects:
        if ob.type != "MESH" or ob in exclus or ob.data.library or len(ob.data.polygons) or not any(m.type == "NODES" for m in ob.modifiers):
            continue
        mat = inv @ ob.matrix_world; dedans = [v.index for v in ob.data.vertices if all(lo[i] < (mat @ v.co)[i] < hi[i] for i in range(3))]
        if not dedans:
            continue
        partage = ob.data.users > 1
        if partage:
            ob.data = ob.data.copy()
        bas = ob.matrix_world.inverted().to_3x3() @ Vector((0., 0., -80.)); ou = []
        for i in dedans:
            v = ob.data.vertices[i]; ou.append([round(c, 2) for c in mat @ v.co]); v.co = v.co + bas
        ob.data.update()
        journal.append(dict(piece=p["cle"], semis=ob.name, points_ecartes=len(dedans), positions_dans_la_piece=ou, rendu_mono_utilisateur=partage,
                            etat="points descendus de 80 m sous le relief, indices conservés, rien de supprimé"))


# ---------------------------------------------------------------- doublage et menuiseries
def doublage(rue, p, M, coll, P, journal):
    W = p["W"] / 2; e = p["mur"]; D = p["D"]; H = p["H"]; Y1 = e + D
    g = Boites(rue, 11); mur = P[p.get("murs", "chaux")]
    g.boite(mur, -W - .14, -W, .035, Y1 + .14, -.16, H + .12)                       # mur gauche
    g.boite(mur, W, W + .14, .035, Y1 + .14, -.16, H + .12)                         # mur droit
    g.boite(mur, -W, W, Y1, Y1 + .14, -.16, H + .12)                                # mur du fond
    g.boite(P[{"planches": "plancher", "enfume": "suie"}.get(p.get("plafond"), "chaux")], -W, W, .035, Y1, H, H + .12)   # plafond
    # Revers de façade : plein, sauf au droit des baies
    ouv = sorted(p["ouvertures"], key=lambda o: o["x0"]); x = -W
    for o in ouv:
        g.boite(mur, x, o["x0"], .035, e, -.16, H)
        g.boite(mur, o["x0"], o["x1"], .035, e, o["z1"], H)
        if o["type"] != "porte":
            g.boite(mur, o["x0"], o["x1"], .035, e, -.16, o["z0"])
        x = o["x1"]
    g.boite(mur, x, W, .035, e, -.16, H)
    ob = g.objet(p["court"] + " • doublage des murs et plafond", coll, M)
    journal.append(dict(piece=p["cle"], ouvrage="doublage", objet=ob.name, triangles=triangles(ob), etat="construit"))

    g = Boites(rue, 12); rng = random.Random(p["cle"])
    if p.get("sol") == "dalles":
        x = -W
        while x < W - .01:
            X = min(W, x + rng.uniform(.42, .62)); y = e - rng.uniform(.0, .3)
            while y < Y1 - .01:
                Y = min(Y1, y + rng.uniform(.5, .95))
                g.boite(P["dalle%d" % rng.randrange(7)], x, X - .007, max(e, y), Y - .007, -.06, rng.uniform(-.004, 0.), "xXyYZ")
                y = Y
            x = X
        g.boite(P["terre"], -W, W, .035, Y1, -.16, -.012, "xXyYZ")
    else:
        g.boite(P["terre"], -W, W, .035, Y1, -.16, 0., "xXyYZ")
    for o in ouv:                                                                    # seuil de la porte
        if o["type"] == "porte":
            g.boite(P["pierre"], o["x0"] - .10, o["x1"] + .10, -.14, e + .02, -.22, .004)
    ob = g.objet(p["court"] + (" • dallage de granit" if p.get("sol") == "dalles" else " • sol de terre battue"), coll, M)
    journal.append(dict(piece=p["cle"], ouvrage="sol", objet=ob.name, triangles=triangles(ob), etat="construit"))

    g = Boites(rue, 13); pas = p.get("entraxe", .58); n = max(2, round(p["W"] / pas)); hs = p.get("solive", .15)
    for i in range(n):
        x = -W + (i + .5) * p["W"] / n
        g.boite(P["bois"], x - .055, x + .055, e, Y1, H - hs, H, "xXyYz")
    g.boite(P["bois"], -W, W, e, e + .10, H - hs - .02, H, "xXyYz")                   # sablière de rive, côté rue
    g.boite(P["bois"], -W, W, Y1 - .10, Y1, H - hs - .02, H, "xXyYz")
    ob = g.objet(p["court"] + " • solives", coll, M)
    journal.append(dict(piece=p["cle"], ouvrage="solives", objet=ob.name, nombre=n, triangles=triangles(ob), etat="construit"))


def menuiseries(rue, p, M, coll, P, journal):
    e = p["mur"]
    for k, o in enumerate(p["ouvertures"]):
        x0, x1, z0, z1 = o["x0"], o["x1"], o["z0"], o["z1"]
        bois = rue.variante("Village  •  Bois ancien", "Intérieurs B • menuiserie " + o.get("teinte", "#4a3626"), o.get("teinte", "#4a3626"), o.get("part", .7))
        g = Boites(rue, 20 + k)
        if o.get("encadrement"):                                                     # baie neuve : piédroits et linteau de granit
            l = o.get("largeur_pierre", .16)
            g.boite(P["pierre"], x0 - l, x0 + .004, -.045, e + .01, -.02, z1)
            g.boite(P["pierre"], x1 - .004, x1 + l, -.045, e + .01, -.02, z1)
            g.boite(P["pierre"], x0 - l - .05, x1 + l + .05, -.06, e + .01, z1 - .004, z1 + .22)
        if o["type"] == "porte":
            d = .065                                                                 # bâti dormant
            g.boite(bois, x0, x0 + d, .0, .11, 0., z1); g.boite(bois, x1 - d, x1, .0, .11, 0., z1)
            g.boite(bois, x0 + d, x1 - d, .0, .11, z1 - d, z1)
            ob = g.objet("%s • bâti de la porte" % p["court"], coll, M)
            # Vantail de planches, ouvert vers l'intérieur
            v = Boites(rue, 40 + k); L = x1 - x0 - 2 * d - .012; h = z1 - d - .018; nb = 5
            for i in range(nb):
                a = -L + i * L / nb
                v.boite(bois, a + .002, a + L / nb - .002, 0., .034, .014, .014 + h)
            for zt in (.28, h * .5, h - .22):
                v.boite(bois, -L + .03, -.03, .034, .062, zt - .05, zt + .05)
            for zt in (.28, h - .22):                                                # pentures
                v.boite(P["fer"], -L * .62, .0, -.006, .0, zt - .022, zt + .022)
            v.boite(P["fer"], -L + .05, -L + .09, -.03, .0, h * .47, h * .47 + .14)     # poignée
            cote = o.get("gond", "x1"); xg = (x1 - d - .006) if cote == "x1" else (x0 + d + .006)
            R = Matrix.Rotation(math.radians(-o.get("angle", 100.)), 4, "Z") if cote == "x1" else \
                Matrix.Rotation(math.radians(o.get("angle", 100.)), 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0))
            vo = v.objet("%s • vantail de la porte" % p["court"], coll, M @ Matrix.Translation((xg, .075, 0.)) @ R)
            if cote != "x1":
                bm = bmesh.new(); bm.from_mesh(vo.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(vo.data); bm.free()
            vo["Usage"] = "vantail ouvert à %d° ; rotation Z locale sur le gond" % o.get("angle", 100.)
            journal.append(dict(piece=p["cle"], ouvrage="porte", objets=[ob.name, vo.name], clair=[round(x1 - x0, 2), round(z1 - z0, 2)],
                                neuve=bool(o.get("encadrement")), etat="construit"))
        else:
            d = .055; ya, yb = -.02, .075
            g.boite(bois, x0, x1, ya, yb, z0, z0 + d); g.boite(bois, x0, x1, ya, yb, z1 - d, z1)
            g.boite(bois, x0, x0 + d, ya, yb, z0 + d, z1 - d); g.boite(bois, x1 - d, x1, ya, yb, z0 + d, z1 - d)
            xm = (x0 + x1) / 2; g.boite(bois, xm - .03, xm + .03, ya + .01, yb - .01, z0 + d, z1 - d)
            for q in range(1, o.get("carreaux", 3)):
                zt = z0 + (z1 - z0) * q / o.get("carreaux", 3)
                g.boite(bois, x0 + d, x1 - d, .012, .05, zt - .014, zt + .014)
            g.boite(P["verre"], x0 + d, x1 - d, .026, .034, z0 + d, z1 - d, "yY")
            g.boite(bois, x0 - .02, x1 + .02, .06, e + .05, z0 - .035, z0)             # tablette d'appui intérieure
            ob = g.objet("%s • croisée de la fenêtre" % p["court"], coll, M)
            noms = [ob.name]
            if o.get("rideau"):
                r = Boites(rue, 60 + k); zr = z0 + (z1 - z0) * o.get("hauteur_rideau", .58); N = 22; y0 = .12
                r.boite(P["laiton"], x0 + .03, x1 - .03, y0 - .008, y0 + .008, zr - .008, zr + .008)
                uv = r.uv; i = r._i(P["dentelle"]); prec = None
                for j in range(N + 1):
                    f = j / N; xx = x0 + .05 + (x1 - x0 - .10) * f; yy = y0 + .016 * math.sin(f * math.pi * 9) + .004
                    a = r.bm.verts.new((xx, yy, z0 + d + .01)); b = r.bm.verts.new((xx, yy, zr - .004))
                    if prec:
                        fa = r.bm.faces.new([prec[0], a, b, prec[1]]); fa.material_index = i
                        for lp, (uu, vv) in zip(fa.loops, ((prec[2], 0.), (f, 0.), (f, 1.), (prec[2], 1.))):
                            lp[uv].uv = (uu * (x1 - x0) * 1.4, vv * (zr - z0) * 1.4)
                    prec = (a, b, f)
                ro = r.objet("%s • rideau de dentelle (brise-bise)" % p["court"], coll, M); noms.append(ro.name)
            journal.append(dict(piece=p["cle"], ouvrage="fenêtre", objets=noms, clair=[round(x1 - x0, 2), round(z1 - z0, 2)], allege=round(z0, 2), etat="construit"))


def complements(rue, p, M, coll, P, journal):
    h = p.get("hotte")
    if h:                                                                            # hotte enduite au-dessus du linteau de la cheminée
        g = Boites(rue, 70); g.tronc(P["suie"], h["bas"], h["haut"], h["z0"], p["H"] - p.get("solive", .15))
        g.boite(P["braise"], h["foyer"][0] - .22, h["foyer"][0] + .22, h["foyer"][1] - .14, h["foyer"][1] + .14, h["foyer"][2] - .02, h["foyer"][2], "Z")
        ob = g.objet(p["court"] + " • hotte de la cheminée et braises", coll, M)
        journal.append(dict(piece=p["cle"], ouvrage="hotte", objet=ob.name, triangles=triangles(ob), etat="construit (interprétation)"))
    for i, c in enumerate(p.get("chandelles", [])):
        g = Boites(rue, 80 + i); x, y, z = c
        g.boite(P["fer"], x - .045, x + .045, y - .045, y + .045, z, z + .012); g.boite(P["cire"], x - .013, x + .013, y - .013, y + .013, z + .012, z + .16)
        g.tronc(P["flamme"], (x - .007, x + .007, y - .007, y + .007), (x - .002, x + .002, y - .002, y + .002), z + .165, z + .205)
        ob = g.objet("%s • chandelle %d" % (p["court"], i + 1), coll, M)
        journal.append(dict(piece=p["cle"], ouvrage="chandelle", objet=ob.name, etat="construit (interprétation)"))


# ---------------------------------------------------------------- mobilier, lampes, caméras
def instance(coll, gab, nom, mat):
    e = bpy.data.objects.new(nom, None); e.instance_type = "COLLECTION"; e.instance_collection = gab
    e.empty_display_size = .2; e.matrix_world = mat; coll.objects.link(e); e["msm_source"] = "mobilier Tripo 3D instancié, pose interprétée"
    return e


def meubler(scene, rue, cfg, p, M, coll, journal):
    gabarits = bpy.data.collections["Habillage • gabarits du mobilier"]
    mob = bpy.data.collections.new("Mobilier • " + p["court"]); coll.children.link(mob)
    rng = random.Random(p["cle"] + "meubles"); W = p["W"] / 2; e = p["mur"]; n = 0
    for passe in ("sol", "mur", "rayon", "rayon2"):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for i, m in enumerate(p["meubles"]):
            if m.get("sur", "sol") != passe:
                continue
            fiche = cfg["kit"][m["glb"]]; gab = rue.importer_gabarit(m["glb"], fiche, gabarits)
            x, y = m["x"], m["y"]; rot = m.get("rot", 0.) + (rng.uniform(-2.5, 2.5) if m.get("libre") else 0.)
            support = None
            if passe == "sol":
                # Le rayon part d'un point ramené à 30 cm des murs : un meuble adossé ne sonde pas l'épaisseur du doublage.
                xr = max(-W + .3, min(W - .3, x)); yr = max(e + .3, min(e + p["D"] - .3, y))
                z = 0.; r = scene.ray_cast(dg, M @ Vector((xr, yr, .08)), Vector((0, 0, -1)), distance=.6)   # départ sous les braises du foyer
                support = r[4].name if r[0] else None
                if r[0]:
                    z = (M.inverted() @ r[1]).z
                if abs(z) > .03:                                                      # le rayon a touché autre chose que le sol fini
                    journal.append(dict(piece=p["cle"], objet=m["glb"], etat="sol inattendu", z=round(z, 3), support=support)); z = 0.
            elif passe == "mur":
                z = m["h"]; support = "mur"
            else:
                r = scene.ray_cast(dg, M @ Vector((x, y, m.get("depuis", 1.7))), Vector((0, 0, -1)), distance=2.2)
                z = (M.inverted() @ r[1]).z if r[0] else -1.
                support = r[4].name if r[0] else None
                if z < .25:                                                           # plateau manqué : hauteur de repli mesurée sur le gabarit
                    journal.append(dict(piece=p["cle"], objet=m["glb"], etat="plateau manqué, hauteur de repli", z_rayon=round(z, 3), repli=m.get("repli"))); z = m.get("repli", .75)
            mat = M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
            instance(mob, gab, "%s • %s %02d" % (p["cle"], m["glb"], i), mat); n += 1
            journal.append(dict(piece=p["cle"], objet=m["glb"], pos=[round(x, 2), round(y, 2), round(z, 3)], rot=round(rot, 1), support=support, etat="posé"))
    return n


def eclairer(p, M, coll, journal):
    out = []
    for i, l in enumerate(p.get("lampes", [])):
        d = bpy.data.lights.new("%s • %s" % (p["court"], l["nom"]), l.get("type", "POINT")); d.energy = l["watts"]; d.color = l["couleur"]
        if d.type == "AREA":
            d.shape = "RECTANGLE"; d.size, d.size_y = l["taille"]
        else:
            d.shadow_soft_size = l.get("rayon", .06)
        ob = bpy.data.objects.new(d.name, d); coll.objects.link(ob)
        ob.matrix_world = M @ Matrix.Translation(l["pos"]) @ (Matrix.Rotation(math.radians(90.), 4, "X") if d.type == "AREA" else Matrix.Identity(4))
        ob["msm_source"] = "interprétation : lumière d’appoint de l’intérieur"; out.append((l["nom"], l["watts"]))
    journal.append(dict(piece=p["cle"], lampes=out, etat="posées (interprétation)"))


def photographier(scene, p, M, journal):
    cams = bpy.data.collections.get(PHOTOS)
    if not cams:
        cams = bpy.data.collections.new(PHOTOS); scene.collection.children.link(cams)
    noms = []
    for c in p.get("cameras", []):
        d = bpy.data.cameras.new(p["court"] + " • " + c["nom"]); d.lens = c["focale"]; d.sensor_width = 36.
        d.clip_start = .03; d.clip_end = 4000.
        ob = bpy.data.objects.new(d.name, d); cams.objects.link(ob)
        a = Vector(c["pos"]); v = Vector(c["vise"]) - a
        ob.matrix_world = Matrix.Translation(M @ a) @ (M.to_3x3() @ v).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        ob["msm_source"] = "point de vue d’une pièce interprétée"; noms.append(ob.name)
    journal.append(dict(piece=p["cle"], cameras=noms, collection=PHOTOS, etat="posées"))


# ---------------------------------------------------------------- assemblage
def construire(scene, cfg, coll, rue):
    journal = []
    final = cfg.get("collection_finale")
    if final:
        # rue.py inscrit « Habillage • <collection> » comme propriété de scène, limitée à 63 octets : la configuration
        # porte un nom court et la collection reçoit ici son nom complet.
        if final in bpy.data.collections and bpy.data.collections[final] is not coll:
            return [dict(etat="déjà appliquée", collection=final)]
        coll.name = final
    P = palette(rue)
    exclus = set(coll.all_objects)
    for c in bpy.data.collections:                      # rien de la première vague ni des gabarits n'est découpé
        if scene.get("Habillage • " + c.name) or c.name == "Habillage • gabarits du mobilier" or c.name == PHOTOS:
            exclus |= set(c.all_objects)
    for p in cfg.get("pieces", []):
        try:
            M = repere(p); sous = bpy.data.collections.new(p["nom"]); coll.children.link(sous)
            reserver(scene, p, M, exclus, journal)
            doublage(rue, p, M, sous, P, journal)
            menuiseries(rue, p, M, sous, P, journal)
            complements(rue, p, M, sous, P, journal)
            n = meubler(scene, rue, cfg, p, M, sous, journal)
            eclairer(p, M, sous, journal)
            photographier(scene, p, M, journal)
            rep = bpy.data.objects.new("Repère • " + p["court"], None); rep.empty_display_type = "ARROWS"; rep.empty_display_size = .3
            sous.objects.link(rep); rep.matrix_world = M
            rep["Source"] = "Intérieur interprété. Pièce en mètres. X le long de la façade, Y vers le fond, origine au nu extérieur."
            rep["Dimensions"] = (p["W"], p["D"], p["H"])
            exclus |= set(sous.all_objects)
            journal.append(dict(piece=p["cle"], nom=p["nom"], maison=p["maison"], dimensions=[p["W"], p["D"], p["H"]], meubles=n, etat="pièce construite"))
        except Exception as ex:
            import traceback
            journal.append(dict(piece=p.get("cle"), etat="échec", erreur=repr(ex), trace=traceback.format_exc()[-900:]))
    return journal
