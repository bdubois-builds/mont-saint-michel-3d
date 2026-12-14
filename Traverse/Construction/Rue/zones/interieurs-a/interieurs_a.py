"""Deux rez-de-chaussée ouverts en complément des « Maisons ouvertes », bas de la Grande Rue :
une salle de crêperie dans la maison 042 (à pans de bois) et une boutique de biscuits et de souvenirs dans la
maison 083 (en pierre). Module appelé par rue.py : construire(scene, cfg, coll, rue) -> journal.

Seules la façade, la porte et la largeur sur rue viennent de la maquette ; tout l'intérieur est une proposition
scénographique. Rien n'est supprimé du fichier d'origine : les découpes portent sur la copie en mémoire, sur des
maillages rendus mono-utilisateur, et chacune est inscrite au journal avec le nombre de faces retirées.

Repère d'une pièce : origine `o` sur le plan de référence de la façade, X le long de la façade (vers la droite
quand on regarde la maison depuis la rue), Y vers l'intérieur (`v`), Z vertical. Cotes en mètres. `sol` est la
hauteur du plancher au-dessus de `o` (dessus du seuil de pierre, relevé par un rayon).
"""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix

CAMERAS = "Photographies • intérieurs (compléments)"
NEUFS = ("Pan de bois", "Essentage", "Fanions", "Gabarit")          # ouvrages de rue.py, jamais découpés


# ------------------------------------------------------------------ matériaux
def lin(c):
    return tuple(x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def hexa(h):
    return lin([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]) + (1.,)


def uni(nom, couleur, rugosite=.7, metal=0.):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexa(couleur); b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal; m.diffuse_color = hexa(couleur)
    return m


def existant(noms, nom_repli, couleur, rugosite=.7):
    """Premier matériau du projet présent dans la liste, sinon un aplat de repli."""
    for n in noms:
        m = bpy.data.materials.get(n)
        if m:
            return m
    return uni(nom_repli, couleur, rugosite)


def carrelage(nom, c1, c2, joint, cote, ep_joint, decale=.5, rugosite=.55):
    """Carreaux posés à joints décalés : texture procédurale en mètres (UV = mètres)."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    b = N["Principled BSDF"]; uv = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick"); br.offset = decale; br.squash = 1.
    br.inputs["Scale"].default_value = 1.; br.inputs["Brick Width"].default_value = cote[0]; br.inputs["Row Height"].default_value = cote[1]
    br.inputs["Mortar Size"].default_value = ep_joint; br.inputs["Mortar Smooth"].default_value = .1; br.inputs["Bias"].default_value = 0.
    br.inputs["Color1"].default_value = hexa(c1); br.inputs["Color2"].default_value = hexa(c2); br.inputs["Mortar"].default_value = hexa(joint)
    L(uv.outputs["UV"], br.inputs["Vector"])
    bruit = N.new("ShaderNodeTexNoise"); bruit.inputs["Scale"].default_value = 9.; bruit.inputs["Detail"].default_value = 5.
    L(uv.outputs["UV"], bruit.inputs["Vector"])
    mel = N.new("ShaderNodeMixRGB"); mel.blend_type = "MULTIPLY"; mel.inputs[0].default_value = .45
    L(br.outputs["Color"], mel.inputs[1]); L(bruit.outputs["Color"], mel.inputs[2]); L(mel.outputs[0], b.inputs["Base Color"])
    bosse = N.new("ShaderNodeBump"); bosse.inputs["Strength"].default_value = .35; bosse.inputs["Distance"].default_value = .004; bosse.invert = True
    L(br.outputs["Fac"], bosse.inputs["Height"]); L(bosse.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rugosite; m.diffuse_color = hexa(c1)
    return m


def vichy(nom, c1, c2, maille):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    b = N["Principled BSDF"]; uv = N.new("ShaderNodeTexCoord"); d = N.new("ShaderNodeTexChecker")
    d.inputs["Scale"].default_value = 1. / maille; d.inputs["Color1"].default_value = hexa(c1); d.inputs["Color2"].default_value = hexa(c2)
    L(uv.outputs["UV"], d.inputs["Vector"]); L(d.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .85; m.use_backface_culling = False; m.diffuse_color = hexa(c1)
    return m


def lueur(nom, couleur, force):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = uni(nom, couleur, .4); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = hexa(couleur); b.inputs["Emission Strength"].default_value = force
    return m


# ------------------------------------------------------------------ géométrie
class Corps:
    """Boîtes et panneaux dans le repère d'une pièce, UV en mètres."""

    def __init__(self):
        self.v = []; self.f = []; self.mi = []; self.uv = []; self.mats = []; self.rng = random.Random(83)

    def _m(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, mat, pts, ech=(1., 1.), axes=None, uvs=None):
        i = len(self.v); self.v += [tuple(p) for p in pts]; self.f.append(list(range(i, i + len(pts)))); self.mi.append(self._m(mat))
        if uvs is not None:
            self.uv += [tuple(u) for u in uvs]; return
        p = np.array(pts)
        if axes is None:
            e = np.ptp(p, axis=0); k = int(np.argmin(e)); axes = [a for a in range(3) if a != k]
            if k != 2:
                axes = [axes[0], 2] if 2 in axes else axes         # le fil vertical suit Z sur les murs
        du, dv = self.rng.random() * 3., self.rng.random() * 3.
        self.uv += [((q[axes[0]] + du) / ech[0], (q[axes[1]] + dv) / ech[1]) for q in pts]

    def boite(self, mat, x0, x1, y0, y1, z0, z1, ech=(1., 1.), fil=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        P = lambda x, y, z: (x, y, z)
        F = [([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], (0, 2)),      # face −Y
             ([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], (0, 2)),      # face +Y
             ([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], (1, 2)),      # face −X
             ([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], (1, 2)),      # face +X
             ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], (0, 1)),      # dessus
             ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)], (0, 1))]      # dessous
        for pts, ax in F:
            if fil == "x" and ax == (0, 2):
                ax = (2, 0)
            if fil == "y" and ax == (1, 2):
                ax = (2, 1)
            if fil == "y" and ax == (0, 1):
                ax = (1, 0)
            self.face(mat, pts, ech, list(ax))

    def objet(self, nom, coll, M, lisse=False):
        if not self.f:
            return None
        me = bpy.data.meshes.new(nom); me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(self.mi, "i"))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(self.uv, "f").ravel())
        me.update()
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob.matrix_world = M
        ob["msm_source"] = "intérieur interprété, proposition scénographique (interieurs-a)"
        return ob


def rideau(corps, mat, x0, x1, y, z0, z1, amp=.035, plis=7, resserre=0.):
    """Pan de tissu plissé, pendu dans le plan y ; `resserre` pince le bas vers le bord x0 (embrasse)."""
    n = plis * 6; pts_h = []; pts_b = []; large = abs(x1 - x0) * 1.35       # largeur du tissu à plat, pour des carreaux réguliers
    for i in range(n + 1):
        f = i / n; ondule = amp * math.sin(f * plis * 2 * math.pi)
        xh = x0 + (x1 - x0) * f; xb = x0 + (x1 - x0) * f * (1. - resserre)
        pts_h.append((xh, y + ondule, z1)); pts_b.append((xb, y + ondule * (1. - .5 * resserre), z0))
    for i in range(n):
        u0, u1 = large * i / n, large * (i + 1) / n
        corps.face(mat, [pts_b[i], pts_b[i + 1], pts_h[i + 1], pts_h[i]], uvs=[(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def creuser(ob, M, lo, hi, mats=None):
    """Retire d'un maillage ce qui entre dans la boîte [lo, hi] du repère M, en recoupant les faces aux limites.
    `mats` restreint la découpe aux faces dont le matériau contient l'un des mots donnés. Rend le nombre de faces retirées."""
    me = ob.data
    if not me.polygons:
        return 0
    A = np.array(M.inverted() @ ob.matrix_world)
    co = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
    vi = np.empty(len(me.loops), "i"); me.loops.foreach_get("vertex_index", vi)
    ls = np.empty(len(me.polygons), "i"); me.polygons.foreach_get("loop_start", ls)
    ok = np.ones(len(me.polygons), bool)
    for i in range(3):
        c = co[:, i][vi]
        ok &= np.maximum.reduceat(c, ls) > lo[i] + 1e-5
        ok &= np.minimum.reduceat(c, ls) < hi[i] - 1e-5
        if not ok.any():
            return 0
    if mats:
        mi = np.empty(len(me.polygons), "i"); me.polygons.foreach_get("material_index", mi)
        bons = np.array([bool(m) and any(k in m.name for k in mats) for m in me.materials] or [False])
        ok &= bons[np.clip(mi, 0, len(bons) - 1)]
        if not ok.any():
            return 0
    sel = np.flatnonzero(ok)
    if me.users > 1:                                   # découpe sur un maillage mono-utilisateur seulement
        ob.data = me = me.copy()
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    F = [bm.faces[int(i)] for i in sel]
    Mo = ob.matrix_world.inverted() @ M                # repère de la pièce -> repère de l'objet
    for k in range(3):
        nrm = Vector(A[k, :3]).normalized()
        for x, sgn in ((lo[k], 1.), (hi[k], -1.)):
            p = Vector((0., 0., 0.)); p[k] = x; q = Mo @ p
            coupe = []; garde = []
            for f in F:
                a = [(g.co - q).dot(nrm) * sgn for g in f.verts]
                if min(a) >= -1e-5:
                    garde.append(f)
                elif max(a) > 1e-5:
                    coupe.append(f)
            if coupe:
                ar = set(e for f in coupe for e in f.edges); so = set(s for e in ar for s in e.verts)
                g = bmesh.ops.bisect_plane(bm, geom=list(so) + list(ar) + coupe, plane_no=nrm, plane_co=q, dist=8e-6)["geom"]
                garde.extend(f for f in g if isinstance(f, bmesh.types.BMFace) and (f.calc_center_median() - q).dot(nrm) * sgn >= -1e-5)
            F = garde
            if not F:
                bm.free(); return 0
    nb = len(F)
    bmesh.ops.delete(bm, geom=F, context="FACES"); bm.to_mesh(me); bm.free(); me.update()
    return nb


# ------------------------------------------------------------------ une pièce
class Piece:
    def __init__(self, scene, cfg, coll, rue, p, journal, gabarits, cam_coll):
        self.s = scene; self.cfg = cfg; self.rue = rue; self.p = p; self.j = journal; self.gab = gabarits; self.cam_coll = cam_coll
        v = Vector((p["v"][0], p["v"][1], 0.)).normalized(); X = Vector((v.y, -v.x, 0.)); o = Vector(p["o"])
        self.M0 = Matrix(((X.x, v.x, 0, o.x), (X.y, v.y, 0, o.y), (0, 0, 1, o.z), (0, 0, 0, 1)))
        self.nom = p["nom"]; self.idx = p["idx"]
        self.col = bpy.data.collections.new("%s • %s" % (self.idx, self.nom)); coll.children.link(self.col)
        self.mob = bpy.data.collections.new("Mobilier • " + self.nom); self.col.children.link(self.mob)
        self.x0, self.x1 = p["x"]; self.y0, self.y1 = p["y"]; self.H = p["H"]; self.yf = p.get("y_coque", .2)
        self.sonde = rue.Sonde(scene)
        # plancher : dessus du seuil de pierre, relevé par un rayon devant le vantail
        px = p["porte"]["x"][0] + .3 * (p["porte"]["x"][1] - p["porte"]["x"][0])
        r = self.sonde.rayon(self.M0 @ Vector((px, p["porte"].get("y_seuil", 0.), 1.1)), Vector((0, 0, -1)), 1.6)
        self.sol = (r[0].z - o.z) if r else p.get("sol", .12)
        if "sol" in p:
            self.sol = p["sol"]
        self.M = self.M0 @ Matrix.Translation((0, 0, self.sol))          # repère au niveau du plancher
        self.j.append(dict(piece=self.nom, maison=self.idx, plancher_ngf=round(o.z + self.sol, 3), seuil=r[2].name if r else None,
                           largeur=round(self.x1 - self.x0, 2), profondeur=round(self.y1 - self.y0, 2), hauteur=self.H, etat="repère"))

    # -------- découpes
    def _objets(self, filtre):
        for ob in list(self.s.objects):
            if ob.type == "MESH" and not ob.hide_render and not ob.name.startswith(NEUFS) and ob.get("msm_source") is None and filtre(ob):
                yield ob

    def _note(self, ob, nb, quoi):
        if nb:
            self.j.append(dict(piece=self.nom, decoupe=ob.name, faces_retirees=nb, motif=quoi))

    def reserver(self):
        p = self.p; s = self.sol; H = self.H
        coque = lambda ob: ob.name.startswith((self.idx + "   ", "Moellons • " + self.idx + "   "))
        menuis = lambda ob: ob.name.startswith(("Baies", "Vitrage"))
        Mi = self.M0.inverted()
        def touche(ob, lo, hi):
            m = Mi @ ob.matrix_world; bb = np.array([m @ Vector(c) for c in ob.bound_box])
            return not ((bb.max(0) < lo).any() or (bb.min(0) > hi).any())
        # 1. volume de la pièce : tout ce qui dépasse du plancher jusqu'au plafond (terrain, pavés, coques voisines)
        lo = np.array([self.x0 - .02, self.yf + .03, s - .03]); hi = np.array([self.x1 + .02, self.y1 + .02, s + H + .04])
        for ob in self._objets(lambda ob: True):
            if touche(ob, lo, hi):
                self._note(ob, creuser(ob, self.M0, lo, hi), "volume de la pièce")
        # 2. baies : la coque et son parement derrière les vitrines et la porte ; fonds peints derrière les vitrages
        for b in p["vitrines"] + [dict(p["porte"], z=[s - .02, p["porte"]["z"][1]])]:
            lo = np.array([b["x"][0], self.yf - .16, b["z"][0]]); hi = np.array([b["x"][1], self.yf + .3, b["z"][1]])
            for ob in self._objets(coque):
                if touche(ob, lo, hi):
                    self._note(ob, creuser(ob, self.M0, lo, hi), "baie ouverte dans le mur de façade")
            lo2 = np.array([b["x"][0] - .05, self.yf - .3, b["z"][0] - .05]); hi2 = np.array([b["x"][1] + .05, self.yf + .3, b["z"][1] + .05])
            for ob in self._objets(menuis):
                if touche(ob, lo2, hi2):
                    self._note(ob, creuser(ob, self.M0, lo2, hi2, ("Comptoirs", "Ombre", "Voilages")), "fond peint retiré derrière le vitrage")
            # panneau de fond de la devanture, juste derrière le vitrage : retiré au droit de la baie, menuiseries conservées
            lo3 = np.array([b["x"][0], self.yf - p.get("fond_devanture", .035), b["z"][0]]); hi3 = np.array([b["x"][1], self.yf + .3, b["z"][1]])
            for ob in self._objets(menuis):
                if touche(ob, lo3, hi3):
                    self._note(ob, creuser(ob, self.M0, lo3, hi3), "panneau de fond de la devanture retiré derrière le vitrage")
        # 3. vantail fermé de la porte, remplacé par un vantail ouvert
        d = p["porte"]
        lo = np.array([d["x"][0], d.get("y", [-.02, .32])[0], s + .004]); hi = np.array([d["x"][1], d.get("y", [-.02, .32])[1], d["z"][1]])
        for ob in self._objets(menuis):
            if touche(ob, lo, hi):
                self._note(ob, creuser(ob, self.M0, lo, hi), "vantail fermé retiré (porte ouverte)")

    # -------- enveloppe
    def enveloppe(self):
        p = self.p; H = self.H; x0, x1, y0, y1 = self.x0, self.x1, self.y0, self.y1; s = self.sol; yf = self.yf
        chaux = existant(["Seuils • Chaux", "Ateliers • Chaux"], "Intérieurs • chaux", "#d8cfbb", .9)
        ecru = existant(["Seuils • Écru"], "Intérieurs • écru", "#e2dccb", .85)
        chene = [existant(["Seuils • Chêne %d" % i], "Intérieurs • chêne %d" % i, "#5a3c22", .5) for i in range(7)]
        pierre = existant(["Village  •  Pierre taillée"], "Intérieurs • pierre taillée", "#9a9388", .8)
        moellon = existant(["Village  •  Moellons de granit"], "Intérieurs • moellons", "#77726a", .85)
        mm = self.rue.motif(moellon, (1., 1.))
        ep = .12; g = Corps()
        mur = {"chaux": (chaux, (1., 1.)), "pierre": (moellon, mm)}
        mg, eg = mur[p.get("mur_gauche", "chaux")]; md, ed = mur[p.get("mur_droit", "chaux")]; mf, ef = mur[p.get("mur_fond", "chaux")]
        g.boite(mg, x0 - ep, x0, yf + .02, y1 + ep, -.06, H + .05, eg)
        g.boite(md, x1, x1 + ep, yf + .02, y1 + ep, -.06, H + .05, ed)
        g.boite(mf, x0, x1, y1, y1 + ep, -.06, H + .05, ef)
        # mur de façade vu de l'intérieur : trumeaux, allèges et linteaux autour des baies (cotes des baies données depuis o)
        ouvert = sorted([(b["x"][0], b["x"][1], b["z"][0] - s, b["z"][1] - s, "v") for b in p["vitrines"]] +
                        [(p["porte"]["x"][0], p["porte"]["x"][1], 0., p["porte"]["z"][1] - s, "p")])
        x = x0
        for a, b, z0, z1, t in ouvert:
            g.boite(chaux, x, a, yf + .03, y0, -.06, H + .05)                    # trumeau
            g.boite(chaux, a, b, yf + .03, y0, z1, H + .05)                      # linteau
            if t == "v":
                g.boite(chaux, a, b, yf + .03, y0, -.06, z0 - .036)              # allège, sous la tablette
            x = b
        g.boite(chaux, x, x1, yf + .03, y0, -.06, H + .05)
        g.objet("Doublage • murs et trumeaux • " + self.nom, self.col, self.M)
        # tablettes d'étalage derrière les vitrines (le seuil de pierre de la maquette est conservé)
        g = Corps(); bois_t = chene[p.get("ton_bois", 2)]
        for b in p["vitrines"]:
            g.boite(bois_t, b["x"][0], b["x"][1], yf - .035, y0 + b.get("tablette", .06), b["z"][0] - s - .035, b["z"][0] - s, (1., 1.), "x")
        g.objet("Tablettes d’étalage • " + self.nom, self.col, self.M)
        # sol
        g = Corps()
        if p.get("sol_type") == "tomettes":
            t = carrelage("Intérieurs • tomettes de terre cuite", "#8f4a2c", "#a2583a", "#b9ab93", (.165, .165), .012)
            g.boite(t, x0, x1, yf + .03, y1, -.03, 0.)
        else:
            dalle = [existant(["Seuils • Dalle %d" % i], "Intérieurs • dalle %d" % i, "#8d8478", .6) for i in range(7)]
            rng = random.Random(self.idx); xx = x0
            while xx < x1 - .003:
                X = min(x1, xx + rng.uniform(.42, .62)); yy = yf + .03 - rng.uniform(.0, .4)
                while yy < y1:
                    Y = min(y1, yy + rng.uniform(.5, .95))
                    if Y > yf + .03:
                        g.boite(dalle[rng.randrange(7)], xx, X - .006, max(yf + .03, yy), Y - .006, -.03, rng.uniform(-.003, 0.))
                    yy = Y
                xx = X
            g.boite(existant(["Seuils • Lit de pose"], "Intérieurs • lit de pose", "#3a3026", .9), x0, x1, yf + .03, y1, -.05, -.012)
        g.objet("Sol • " + self.nom, self.col, self.M)
        # plafond
        g = Corps(); sombre = chene[0]
        if p.get("plafond") == "solives":
            g.boite(chene[3], x0, x1, yf + .03, y1, H, H + .03, (1., 1.), "y")              # plancher du premier vu de dessous
            xb = p.get("poutre_x", (x0 + x1) / 2)
            g.boite(sombre, xb - .13, xb + .13, yf + .03, y1, H - .30, H, (1., 1.), "y")    # poutre maîtresse
            n = int((y1 - y0) / .46); pas = (y1 - y0) / n
            for i in range(n + 1):
                yy = y0 + pas * i + (.0 if i else .06)
                g.boite(chene[1 + i % 2], x0, x1, yy - .045, yy + .045, H - .15, H, (1., 1.), "x")
        else:
            g.boite(ecru, x0, x1, yf + .03, y1, H, H + .03)
            for yy in p.get("poutres_y", []):
                g.boite(sombre, x0, x1, yy - .09, yy + .09, H - .20, H, (1., 1.), "x")
        g.objet("Plafond • " + self.nom, self.col, self.M)
        self.j.append(dict(piece=self.nom, etat="enveloppe construite", sol=p.get("sol_type", "dalles"), plafond=p.get("plafond", "enduit")))

    def porte_ouverte(self):
        d = self.p["porte"]; s = self.sol; teinte = bpy.data.materials.get(d.get("materiau", "")) or uni("Intérieurs • menuiserie " + self.nom, d.get("couleur", "#3a2a1e"), .5)
        verre = bpy.data.materials.get("Verre soufflé • air et reflets") or bpy.data.materials.get("L’atelier • vitre") or uni("Intérieurs • verre", "#cfd8d8", .1)
        laiton = existant(["Seuils • Laiton", "Ateliers • Laiton"], "Intérieurs • laiton", "#a8792e", .3)
        a, b = d["x"]; h = d["z"][1] - s; cote = d.get("gond", "d"); y = d.get("y_vantail", .14)
        g = Corps()                                             # huisserie neuve autour de l'ouverture
        g.boite(teinte, a - .012, a + .05, y - .09, y + .09, 0., h)
        g.boite(teinte, b - .05, b + .012, y - .09, y + .09, 0., h)
        g.boite(teinte, a - .012, b + .012, y - .09, y + .09, h - .06, h)
        g.objet("Huisserie • " + self.nom, self.col, self.M)
        L = (b - a) - .11; hv = h - .075; g = Corps(); ep = .022       # vantail : gond sur l'axe X=0, ouvrant vers +X
        for x_, X_ in ((0., .1), (L - .1, L)):
            g.boite(teinte, x_, X_, -ep, ep, .01, hv)
        for z_, Z_ in ((.01, .2), (.95, 1.06), (hv - .11, hv)):
            g.boite(teinte, .1, L - .1, -ep, ep, z_, Z_)
        g.boite(teinte, .1, L - .1, -.012, .012, .2, .95)              # panneau plein
        g.face(verre, [(.1, 0., 1.06), (L - .1, 0., 1.06), (L - .1, 0., hv - .11), (.1, 0., hv - .11)])
        g.boite(teinte, .1, L - .1, -.014, .014, 1.06 + (hv - 1.17) * .5 - .012, 1.06 + (hv - 1.17) * .5 + .012)
        for sg in (-1, 1):
            g.boite(laiton, L - .075, L - .045, sg * ep, sg * (ep + .05), 1.0, 1.04)
            g.boite(laiton, L - .16, L - .045, sg * (ep + .035), sg * (ep + .05), 1.01, 1.03)
        ang = math.radians(d.get("angle", 96.))
        if cote == "d":                                         # gond sur le jambage droit, le vantail part vers −X puis tourne vers +Y
            R = Matrix.Translation((b - .055, y, 0.)) @ Matrix.Rotation(-ang, 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0))
        else:
            R = Matrix.Translation((a + .055, y, 0.)) @ Matrix.Rotation(ang, 4, "Z")
        g.objet("Vantail ouvert • " + self.nom, self.col, self.M @ R)
        self.j.append(dict(piece=self.nom, etat="vantail ouvert posé", angle=d.get("angle", 96.), gond=cote))

    # -------- ouvrages propres
    def ouvrages(self):
        p = self.p; H = self.H; g = Corps(); fait = []
        chaux = existant(["Seuils • Chaux"], "Intérieurs • chaux", "#d8cfbb", .9)
        for o in p.get("conduits", []):                         # manteau de cheminée prolongé jusqu'au plafond
            g.boite(chaux, o["x"][0], o["x"][1], o["y"][0], o["y"][1], o["z"], H); fait.append("conduit")
        g.objet("Conduit de cheminée • " + self.nom, self.col, self.M)
        g = Corps()
        for r in p.get("rideaux", []):
            mat = vichy("Intérieurs • vichy rouge", "#9a1518", "#e9e2d2", .028) if r.get("tissu", "vichy") == "vichy" else existant(["Fournil • Lin écru", "Seuils • Écru"], "Intérieurs • lin", "#ddd4bd", .9)
            rideau(g, mat, r["x"][0], r["x"][1], r["y"], r["z"][0], r["z"][1], r.get("amp", .03), r.get("plis", 6), r.get("resserre", 0.)); fait.append("rideau")
        for t in p.get("tringles", []):
            g.boite(existant(["Seuils • Laiton"], "Intérieurs • laiton", "#a8792e", .3), t["x"][0], t["x"][1], t["y"] - .008, t["y"] + .008, t["z"] - .008, t["z"] + .008)
        g.objet("Rideaux • " + self.nom, self.col, self.M)
        if fait:
            self.j.append(dict(piece=self.nom, etat="ouvrages", liste=sorted(set(fait)), nombre=len(fait)))

    # -------- mobilier
    def meubler(self):
        p = self.p; kit = self.cfg.get("kit", {}); rue = self.rue; M = self.M; R3 = M.to_3x3(); rng = random.Random(p["idx"] + "m")
        passes = [[e for e in p.get("mobilier", []) if not e.get("sur")], [e for e in p.get("mobilier", []) if e.get("sur") == 1], [e for e in p.get("mobilier", []) if e.get("sur") == 2]]
        n = 0
        for lot in passes:
            bpy.context.view_layer.update(); sonde = rue.Sonde(self.s)
            for e in lot:
                fiche = kit[e["glb"]]; gab = rue.importer_gabarit(e["glb"], fiche, self.gab)
                x, y = e["x"], e["y"]; support = None
                vers = Vector((e.get("vers", [0, -1])[0], e.get("vers", [0, -1])[1], 0.)).normalized()
                if "z" in e:
                    z = e["z"]
                elif e.get("sur"):                               # objet de table : dessus du meuble trouvé par un rayon
                    r = sonde.rayon(M @ Vector((x, y, e.get("depuis", 1.9))), Vector((0, 0, -1)), 3.)
                    z = (M.inverted() @ r[0]).z if r else 0.; support = r[2].name if r else None
                else:                                            # meuble de sol : pied sur le plancher, sondé devant lui
                    q = Vector((x, y, 0.)) + vers * .3
                    r = sonde.rayon(M @ Vector((q.x, q.y, .5)), Vector((0, 0, -1)), 3.)
                    z = 0.; support = r[2].name if r else None
                jeu = e.get("jeu", 3.); ang = e.get("angle", 0.) + rng.uniform(-jeu, jeu)
                dx, dy = (rng.uniform(-.012, .012), rng.uniform(-.012, .012)) if e.get("jeu", 1) else (0., 0.)
                ob = rue.poser(self.mob, gab, "%s • %s • %02d" % (e["glb"], self.nom, n), M @ Vector((x + dx, y + dy, z)), R3 @ vers, ang)
                if e.get("echelle"):
                    ob.scale = (e["echelle"],) * 3
                n += 1
                self.j.append(dict(piece=self.nom, objet=e["glb"], pos=[round(x, 2), round(y, 2), round(z, 3)], support=support or ("cote donnée" if "z" in e else "plancher"), etat="posé"))
        self.n_objets = n

    def eclairer(self):
        for i, e in enumerate(self.p.get("lampes", [])):
            L = bpy.data.lights.new("%s • %s" % (self.nom, e["nom"]), e.get("type", "POINT"))
            L.energy = e["w"]; L.color = e.get("couleur", (1., .62, .32))
            if L.type == "POINT":
                L.shadow_soft_size = e.get("rayon", .05)
            else:
                L.shape = "RECTANGLE"; L.size = e["taille"][0]; L.size_y = e["taille"][1]
            ob = bpy.data.objects.new(L.name, L); self.mob.objects.link(ob)
            pos = self.M @ Vector(e["pos"]); ob.location = pos
            if L.type == "AREA":
                d = (self.M.to_3x3() @ Vector(e.get("vers", (0, 0, -1)))).normalized(); ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            self.j.append(dict(piece=self.nom, lampe=e["nom"], watts=e["w"], etat="posée"))

    def cameras(self):
        for c in self.p.get("cameras", []):
            cd = bpy.data.cameras.new("%s • %s" % (self.nom, c["nom"])); cd.lens = c.get("focale", 18.); cd.clip_start = .03; cd.clip_end = 2000.
            ob = bpy.data.objects.new(cd.name, cd); self.cam_coll.objects.link(ob)
            a = self.M @ Vector(c["de"]); b = self.M @ Vector(c["vers"]); ob.location = a
            ob.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler()
            ob["Source"] = "Intérieur interprété. Point de vue repris dans vues-interieurs-a.json."
            self.j.append(dict(piece=self.nom, camera=c["nom"], pos=[round(v, 2) for v in a], focale=cd.lens, etat="posée"))


def construire(scene, cfg, coll, rue):
    journal = []
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    cam = bpy.data.collections.get(CAMERAS)
    if not cam:
        # Retouche d'intégration : la collection des caméras est commune aux trois zones d'intérieurs ; elle se range à la
        # racine de la scène, comme le font interieurs_b.py et interieurs_existants.py, et non sous la collection de cette zone.
        cam = bpy.data.collections.new(CAMERAS); scene.collection.children.link(cam)
    for p in cfg.get("pieces", []):
        P = Piece(scene, cfg, coll, rue, p, journal, gabarits, cam)
        P.reserver(); bpy.context.view_layer.update()
        P.enveloppe(); P.porte_ouverte(); P.ouvrages(); bpy.context.view_layer.update()
        P.meubler(); P.eclairer(); P.cameras()
        rep = bpy.data.objects.new("Repère • " + P.nom, None); rep.empty_display_type = "ARROWS"; rep.empty_display_size = .3
        P.col.objects.link(rep); rep.matrix_world = P.M
        rep["Source"] = "Intérieur interprété. Pièce en mètres. Coordonnées locales depuis le seuil, plancher à Z = 0."
        rep["Dimensions"] = (round(P.x1 - P.x0, 2), round(P.y1 - P.y0, 2), P.H)
        journal.append(dict(piece=P.nom, objets_poses=P.n_objets, lampes=len(p.get("lampes", [])), cameras=len(p.get("cameras", [])), etat="pièce terminée"))
    return journal
