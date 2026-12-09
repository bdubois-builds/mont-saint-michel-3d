"""Habillage de la Grande Rue : pans de bois en encorbellement, mobilier de rue et guirlandes de fanions.

Utilisation, depuis une copie de travail contenant Traverse.blend :
    blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P Construction/Rue/rue.py -- Construction/Rue/rue.json Traverse-rue.blend
Plusieurs configurations peuvent se suivre avant le nom du fichier de sortie. Le fichier d'origine n'est jamais réécrit.
Sans nom en .blend, la scène est seulement construite (essai à blanc) et chaque journal est écrit à côté de sa configuration.

Les façades sont retrouvées par lancer de rayons sur la maquette. Les maisons traitées ont été choisies en
comparant les rendus aux photos Panoramax du 14 juillet 2024 (voir LIRE.md). Aucun pixel de photo n'est utilisé.
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
COLLECTION = "Grande Rue • habillage d’après photos"
DOSSIERS_KIT = []          # dossiers kit/ de la configuration en cours, consultés avant le kit commun


# ---------------------------------------------------------------- repères
def charger_axe(chemin):
    return json.load(open(chemin))


def station(axe, s):
    """Position, sol et tangente interpolés sur l'axe de la rue (abscisse en mètres depuis la porte du Roy)."""
    s = max(axe[0]["s"], min(axe[-1]["s"], s))
    i = min(int(s - axe[0]["s"]), len(axe) - 2); a, b = axe[i], axe[i + 1]; f = s - a["s"]
    p = Vector((a["x"] + (b["x"] - a["x"]) * f, a["y"] + (b["y"] - a["y"]) * f, a["z"] + (b["z"] - a["z"]) * f))
    t = Vector((a["tx"] + (b["tx"] - a["tx"]) * f, a["ty"] + (b["ty"] - a["ty"]) * f, 0)).normalized()
    return p, t


def cote(t, c):
    g = Vector((-t.y, t.x, 0))
    return g if c == "g" else -g


def horizontale(n):
    v = Vector((n.x, n.y, 0))
    return v.normalized() if v.length > 1e-6 else None


class Sonde:
    def __init__(self, scene):
        self.s = scene; self.dg = bpy.context.evaluated_depsgraph_get()

    def rayon(self, o, d, dist):
        ok, loc, nor, _, ob, _ = self.s.ray_cast(self.dg, o, d, distance=dist)
        return (loc, nor, ob) if ok else None

    def sol(self, p, haut=2.0, bas=4.0):
        r = self.rayon(Vector((p.x, p.y, p.z + haut)), Vector((0, 0, -1)), haut + bas)
        return r[0].z if r else p.z

    def mur(self, o, d, dist=25.):
        """Premier parement vertical rencontré : point d'impact et normale horizontale tournée vers la rue."""
        r = self.rayon(o, d, dist)
        if not r:
            return None
        n = horizontale(r[1]) or -d
        if n.dot(d) > 0:
            n = -n
        return r[0], n, r[2]


# ---------------------------------------------------------------- matériaux
def teinte(hexa):
    v = [int(hexa.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1.,)


def variante(base, nom, couleur, part):
    """Copie un matériau du projet et mêle sa couleur à une teinte, pour garder son grain et son relief."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    src = bpy.data.materials.get(base)
    if not src:
        m = bpy.data.materials.new(nom); m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = teinte(couleur)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
        m.diffuse_color = teinte(couleur)
        return m
    m = src.copy(); m.name = nom
    arbre = m.node_tree
    bsdf = next((n for n in arbre.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        entree = bsdf.inputs["Base Color"]
        mix = arbre.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MIX"; mix.label = "Teinte d’après photo"
        mix.inputs[0].default_value = part; mix.inputs[2].default_value = teinte(couleur)
        if entree.is_linked:
            arbre.links.new(entree.links[0].from_socket, mix.inputs[1])
        else:
            mix.inputs[1].default_value = entree.default_value
        arbre.links.new(mix.outputs[0], entree)
    m.diffuse_color = teinte(couleur)
    return m


def motif(mat, defaut):
    v = mat.get("msm_motif_metres") if mat else None
    return (float(v[0]), float(v[1])) if v is not None else defaut


# ---------------------------------------------------------------- géométrie d'une façade
class Peau:
    """Boîtes et bandes dans le repère d'une façade : u le long du mur, z vertical, d en saillie vers la rue."""

    def __init__(self, a, n, longueur):
        self.a = Vector((a.x, a.y, 0)); self.n = n; self.t = Vector((n.y, -n.x, 0)); self.L = longueur
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def _mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _p(self, u, z, d):
        p = self.a + self.t * u + self.n * d
        return Vector((p.x, p.y, z))

    def _faces(self, coins, mat, fil):
        """coins : huit points (u, z, d), d'abord la face arrière puis la face avant, dans le même ordre."""
        mx, mz = motif(mat, (1., 1.)); i = self._mat(mat)
        vs = [self.bm.verts.new(self._p(*c)) for c in coins]
        for q in ((4, 5, 6, 7), (1, 0, 3, 2), (0, 4, 7, 3), (5, 1, 2, 6), (7, 6, 2, 3), (0, 1, 5, 4)):
            try:
                f = self.bm.faces.new([vs[k] for k in q])
            except ValueError:
                continue
            f.material_index = i
            for lp, k in zip(f.loops, q):
                u, z, d = coins[k]
                # Les faces de chant déroulent la saillie pour que le motif ne s'étire pas.
                x, y = (u + d, z) if q in ((4, 5, 6, 7), (1, 0, 3, 2), (0, 4, 7, 3), (5, 1, 2, 6)) else (u, z + d)
                lp[self.uv].uv = (y / mx, x / mz) if fil == "h" else (x / mx, y / mz)

    def boite(self, mat, u0, u1, z0, z1, d0, d1, fil="v"):
        if u1 - u0 < 1e-4 or z1 - z0 < 1e-4:
            return
        c = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
        self._faces([(u, z, d0) for u, z in c] + [(u, z, d1) for u, z in c], mat, fil)

    def bande(self, mat, u0, z0, u1, z1, large, d0, d1):
        """Pièce oblique (écharpe, croix de Saint-André) entre deux points."""
        v = Vector((u1 - u0, z1 - z0)); l = v.length
        if l < 1e-3:
            return
        p = Vector((-v.y, v.x)) / l * large / 2
        c = [(u0 - p.x, z0 - p.y), (u1 - p.x, z1 - p.y), (u1 + p.x, z1 + p.y), (u0 + p.x, z0 + p.y)]
        self._faces([(u, z, d0) for u, z in c] + [(u, z, d1) for u, z in c], mat, "v")

    def console(self, mat, u, z, large, haut, d0, d1):
        """Corbeau sous la sablière : prisme triangulaire entre le nu du niveau inférieur et la saillie."""
        c = [(u - large / 2, z - haut, d0), (u + large / 2, z - haut, d0), (u + large / 2, z, d0), (u - large / 2, z, d0),
             (u - large / 2, z - .04, d1), (u + large / 2, z - .04, d1), (u + large / 2, z, d1), (u - large / 2, z, d1)]
        self._faces(c, mat, "v")

    def pente(self, mat, u0, u1, z_haut, z_bas, d0, d1, ep=.035):
        """Petit égout d'ardoise qui couvre la tête du pan de bois."""
        c = [(u0, z_haut - ep, d0), (u1, z_haut - ep, d0), (u1, z_haut, d0), (u0, z_haut, d0),
             (u0, z_bas - ep, d1), (u1, z_bas - ep, d1), (u1, z_bas, d1), (u0, z_bas, d1)]
        self._faces(c, mat, "v")

    def objet(self, nom, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob)
        return ob


def relever_facade(sonde, o, d, rdc, limite=(6., 6.)):
    """Retrouve l'étendue, le sol et l'égout d'une façade à partir d'un point de la rue et d'une direction."""
    sol0 = sonde.sol(o)
    z = sol0 + rdc + 1.25
    r = sonde.mur(Vector((o.x, o.y, z)), d)
    if not r:
        return None
    p0, n, ob = r
    t = Vector((n.y, -n.x, 0))
    def tient(u, zz, tol=.38):
        q = sonde.rayon(Vector((p0.x, p0.y, zz)) + t * u + n * 1.0, -n, 2.2)
        return q is not None and abs((q[0] - (Vector((p0.x, p0.y, zz)) + t * u + n * 1.0)).length - 1.0) < tol
    bornes = []
    for sens, borne in ((-1, limite[0]), (1, limite[1])):
        u = 0.; rate = 0; dernier = 0.
        while abs(u) < borne:
            u += sens * .15
            if tient(u, z) or tient(u, z + .9):
                dernier = u; rate = 0
            else:
                rate += 1
                if rate >= 4:
                    break
        bornes.append(dernier)
    u0, u1 = bornes
    milieu = (u0 + u1) / 2
    haut = z; rate = 0; zz = z
    while zz < z + 14.:
        zz += .2
        if tient(milieu, zz, .5) or tient(u0 + (u1 - u0) * .25, zz, .5) or tient(u0 + (u1 - u0) * .75, zz, .5):
            haut = zz; rate = 0
        else:
            rate += 1
            if rate >= 3:
                break
    a = p0 + t * u0; pied = sonde.sol(Vector((p0.x, p0.y, sol0)) + t * milieu + n * .7)
    return dict(a=a, n=n, L=u1 - u0, sol=pied, haut=haut, objet=ob.name if ob else None)


def pan_de_bois(coll, nom, f, spec, mats):
    """Étages à pans de bois posés devant le mur existant, du plancher du premier à l'égout."""
    rng = random.Random(spec.get("graine", nom))
    bois, torchis, verre, ardoise = mats
    L = f["L"]; z0 = f["sol"] + spec.get("rdc", 3.15); z1 = f["haut"] + spec.get("rehausse", 0.)
    if L < 1.6 or z1 - z0 < 1.9:
        return None
    n = spec.get("niveaux") or max(1, round((z1 - z0) / 2.75)); h = (z1 - z0) / n
    g = Peau(f["a"], f["n"], L)
    enc0 = spec.get("encorbellement", .28); pas = spec.get("ressaut", .14); ep = .045
    essente = spec.get("type") == "essentage"                # bardage de bardeaux : ni poteaux ni décharges apparents
    trame = max(2, round(L / spec.get("trame", 1.15)))
    axes = [.09 + (L - .18) * i / trame for i in range(trame + 1)]
    for k in range(n):
        zb = z0 + k * h; zh = zb + h; d = enc0 + k * pas
        g.boite(torchis, 0, L, zb, zh, -.06, d)                                  # hourdis clair
        g.boite(bois, -.05, L + .05, zb - .11, zb + .13, -.02, d + ep + .02, "h")  # sablière de chambrée
        g.boite(bois, -.03, L + .03, zb - .17, zb - .11, -.02, d * .55, "h")       # moulure d'entretoise
        for u in axes:
            g.console(bois, u, zb - .11, .13, .34 if k == 0 else .22, -.02 if k == 0 else d - pas + ep - .01, d + ep)
        g.boite(bois, 0, L, zh - .15, zh, d, d + ep, "h")                         # sablière haute
        appui = zb + .13 + min(.92, (h - .28) * .36); linteau = min(zh - .15 - .32, appui + 1.22)
        if not essente:
            g.boite(bois, 0, L, appui - .055, appui + .055, d, d + ep - .008, "h")
            g.boite(bois, 0, L, linteau - .055, linteau + .055, d, d + ep - .008, "h")
        for u in ([] if essente else axes):                                       # poteaux
            g.boite(bois, u - .075, u + .075, zb + .13, zh - .15, d, d + ep)
        for i in range(trame):
            A, B = axes[i] + .075, axes[i + 1] - .075; bout = i in (0, trame - 1) and trame >= 4
            baie = not bout and (trame < 3 or rng.random() < spec.get("vitrage", .45 if essente else .72))
            if baie:
                g.boite(verre, A, B, appui + .055, linteau - .055, d, d + .012)
                for q in (1, 2):                                                  # petits bois
                    um = A + (B - A) * q / 3
                    g.boite(bois, um - .018, um + .018, appui + .055, linteau - .055, d + .012, d + .03)
                for q in (1, 2, 3):
                    zm = appui + (linteau - appui) * q / 4
                    g.boite(bois, A, B, zm - .014, zm + .014, d + .012, d + .028, "h")
                g.boite(bois, A - .05, B + .05, appui - .05, appui + .05, d, d + ep, "h")
                g.boite(bois, A - .05, B + .05, linteau - .05, linteau + .05, d, d + ep, "h")
                if essente:
                    for ub in (A - .03, B + .03):
                        g.boite(bois, ub - .03, ub + .03, appui - .05, linteau + .05, d, d + ep)
                elif rng.random() < .55:                                          # croix de Saint-André en allège
                    g.bande(bois, A, zb + .13, B, appui - .055, .07, d, d + ep - .012)
                    g.bande(bois, B, zb + .13, A, appui - .055, .07, d, d + ep - .012)
                else:
                    um = (A + B) / 2; g.boite(bois, um - .04, um + .04, zb + .13, appui - .055, d, d + ep - .012)
            elif not essente:
                if bout:                                                          # écharpe vers l'angle
                    (ua, ub) = (A, B) if i == 0 else (B, A)
                    g.bande(bois, ub, zb + .13, ua, zh - .15, .085, d, d + ep - .01)
                else:
                    um = (A + B) / 2; g.boite(bois, um - .04, um + .04, zb + .13, zh - .15, d, d + ep - .012)
            um = (A + B) / 2
            if not essente:
                g.boite(bois, um - .035, um + .035, linteau + .055, zh - .15, d, d + ep - .014)  # potelet d'imposte
        for u_bord, sens in ((0., -1), (L, 1)):                                   # poteaux corniers en retour
            g.boite(bois, min(u_bord, u_bord + sens * ep), max(u_bord, u_bord + sens * ep), zb - .11, zh, -.02, d + ep)
    dh = enc0 + (n - 1) * pas
    g.pente(ardoise, -.08, L + .08, z1 + .16, z1 - .04, -.06, dh + ep + .14)
    ob = g.objet(("Essentage   ·   " if essente else "Pan de bois   ·   ") + nom, coll)
    ob["msm_source"] = "restitution d’après photos Panoramax 2024, structure dessinée pour la visite"
    return ob


# ---------------------------------------------------------------- mobilier
def importer_gabarit(nom, fiche, coll_gabarits, dossiers=()):
    """Importe un GLB du kit, l'oriente, le met à l'échelle et place son origine au point d'accroche."""
    chemin = next((c for c in (os.path.join(d, nom + ".glb") for d in list(dossiers) + DOSSIERS_KIT + [os.path.join(ICI, "kit")]) if os.path.exists(c)), None)
    assert chemin, "objet introuvable dans les dossiers kit : " + nom
    # Un objet propre à une zone garde son gabarit, même s'il porte le nom d'un objet de la bibliothèque commune.
    propre = os.path.dirname(os.path.abspath(chemin)) != os.path.abspath(os.path.join(ICI, "kit"))
    cle = "Gabarit • " + nom + (" • " + os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(chemin)))) if propre else "")
    if cle in bpy.data.collections:
        return bpy.data.collections[cle]
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    mailles = [o for o in neufs if o.type == "MESH"]
    bpy.context.view_layer.update()
    rot = Matrix.Rotation(math.radians(fiche.get("tourner", 0.)), 4, "Z")
    for o in mailles:
        o.data.transform(rot @ o.matrix_world); o.matrix_world = Matrix.Identity(4); o.parent = None
    pts = [Vector(v.co) for o in mailles for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    axe = {"x": 0, "y": 1, "z": 2}[fiche.get("mesure", "z")]
    k = fiche["taille"] / (hi[axe] - lo[axe])
    anc = fiche.get("ancre", [.5, .5, 0.])                       # fractions de la boîte englobante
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
    return c


def poser(coll, gab, nom, p, n, angle=0.):
    """Instance d'un gabarit : −Y local du gabarit vers la rue, Z vertical."""
    e = bpy.data.objects.new(nom, None); e.instance_type = "COLLECTION"; e.instance_collection = gab
    e.empty_display_size = .2
    cap = math.atan2(n.y, n.x) + math.pi / 2 + math.radians(angle)
    e.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(cap, 4, "Z")
    coll.objects.link(e)
    return e


# ---------------------------------------------------------------- fanions
def guirlande(coll, nom, a, b, fleche, couleurs, rng):
    bm = bmesh.new(); N = max(8, int((b - a).length / .27))
    t = (b - a); h = Vector((t.x, t.y, 0)).normalized(); lat = Vector((-h.y, h.x, 0))
    def pt(f):
        p = a + t * f; p.z -= fleche * 4 * f * (1 - f)
        return p
    prec = None
    for i in range(N + 1):                                          # drisse : ruban fin
        p = pt(i / N); v = [bm.verts.new(p + Vector((0, 0, .004))), bm.verts.new(p - Vector((0, 0, .004)))]
        if prec:
            bm.faces.new([prec[0], v[0], v[1], prec[1]]).material_index = 0
        prec = v
    for i in range(1, N):
        if i % 2:
            continue
        p = pt(i / N); w = .105; tomb = .27 + rng.uniform(-.02, .02); vent = lat * rng.uniform(-.05, .05)
        f = bm.faces.new([bm.verts.new(p - h * w), bm.verts.new(p + h * w), bm.verts.new(p - Vector((0, 0, tomb)) + vent)])
        f.material_index = 1 + (i // 2) % len(couleurs)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in couleurs_mats(["#3a3a36"] + couleurs):
        me.materials.append(m)
    ob = bpy.data.objects.new(nom, me); coll.objects.link(ob)
    return ob


def couleurs_mats(liste):
    out = []
    for c in liste:
        nom = "Rue • toile " + c
        m = bpy.data.materials.get(nom)
        if not m:
            m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = teinte(c); b.inputs["Roughness"].default_value = .82
            m.use_backface_culling = False; m.diffuse_color = teinte(c)
        out.append(m)
    return out


# ---------------------------------------------------------------- assemblage
def appliquer(scene, chemin_config):
    cfg = json.load(open(chemin_config)); base = os.path.dirname(os.path.abspath(chemin_config))
    axe = charger_axe(os.path.join(base, cfg.get("axe", "axe_grande_rue.json")))
    DOSSIERS_KIT[:] = [os.path.join(base, "kit")]
    nom_coll = cfg.get("collection", COLLECTION)
    if nom_coll in bpy.data.collections:
        print("RUE déjà appliquée :", nom_coll); return []
    coll = bpy.data.collections.new(nom_coll); scene.collection.children.link(coll)
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    if not gabarits:
        gabarits = bpy.data.collections.new("Habillage • gabarits du mobilier"); scene.collection.children.link(gabarits)
        gabarits.hide_render = True; gabarits.hide_viewport = True
    sonde = Sonde(scene); rng = random.Random(cfg.get("graine", 2024)); journal = []
    ardoise = bpy.data.materials.get("Toitures du bourg • ardoise et lichens")
    verre = bpy.data.materials.get("Verre soufflé • grisaille et filets de plomb") or bpy.data.materials.get("L’atelier • vitre")

    def depart(e):
        if "o" in e:
            return Vector((e["o"][0], e["o"][1], e.get("z", 0.))), Vector((e["d"][0], e["d"][1], 0)).normalized(), None
        p, t = station(axe, e["s"]); return p, cote(t, e["cote"]), t

    # Les relevés précèdent toute construction : chaque rayon lit la maquette d'origine.
    plans = []
    for e in cfg.get("facades", []):
        o, d, _ = depart(e)
        if "o" in e and "z" not in e:
            o.z = station(axe, e.get("s_ref", 50))[0].z
        f = relever_facade(sonde, o, d, e.get("rdc", 3.15), tuple(e.get("limite", (6., 6.))))
        plans.append((e, f))
    for e, f in plans:
        if not f:
            journal.append(dict(facade=e["nom"], etat="mur introuvable")); continue
        bois = variante("Village  •  Bois ancien", "Rue • pan de bois " + e["bois"], e["bois"], e.get("part_bois", .72))
        if e.get("type") == "essentage":
            torchis = variante("Bardeaux gris • efflorescences et lichens", "Rue • essentes " + e["bois"], e["bois"], e.get("part_torchis", .45))
        else:
            torchis = variante("Village  •  Enduit de chaux", "Rue • hourdis " + e["torchis"], e["torchis"], e.get("part_torchis", .8))
        ob = pan_de_bois(coll, e["nom"], f, e, (bois, torchis, verre, ardoise))
        journal.append(dict(facade=e["nom"], mur=f["objet"], longueur=round(f["L"], 2), sol=round(f["sol"], 2), egout=round(f["haut"], 2),
                            a=[round(c, 2) for c in f["a"]], normale=[round(c, 3) for c in f["n"]],
                            triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons) if ob else 0, etat="construit" if ob else "trop petit"))
    bpy.context.view_layer.update(); sonde = Sonde(scene)                 # le mobilier s'accroche aussi aux pans de bois neufs
    poses = []
    for e in cfg.get("objets", []):
        # Un cadre posé à hauteur d'œil cherche un trumeau : on glisse le long de la rue tant que le rayon touche un vitrage.
        r = None
        for ds in ((0.,) if e.get("sol") or e.get("h", 9.) > 2.2 or "s" not in e else (0., .7, -.7, 1.4, -1.4, 2.1, -2.1)):
            o, d, t = depart(dict(e, s=e["s"] + ds) if "s" in e else e); sol = sonde.sol(o)
            r = sonde.mur(Vector((o.x, o.y, sol + (0.6 if e.get("sol") else e["h"]))), d)
            if r is None or not (r[2] and r[2].name.startswith("Vitrage")):
                break
        poses.append((e, sol, r))
    cordes = []
    for e in cfg.get("fanions", []):
        o, t = station(axe, e["s"]); sol = sonde.sol(o); z = sol + e.get("h", 6.)
        g = sonde.mur(Vector((o.x, o.y, z)), cote(t, "g")); dr = sonde.mur(Vector((o.x, o.y, z)), cote(t, "d"))
        cordes.append((e, g, dr))

    kit = cfg.get("kit", {})
    for i, (e, sol, r) in enumerate(poses):
        if not r:
            journal.append(dict(objet=e["glb"], s=e.get("s"), etat="mur introuvable")); continue
        p, n, ob = r; fiche = kit[e["glb"]]
        if (Vector((p.x, p.y, 0)) - Vector((station(axe, e["s"])[0].x, station(axe, e["s"])[0].y, 0))).length > e.get("portee_max", 5.5):
            # Le rayon est passé par une porte ouverte ou une venelle : rien à accrocher à cet endroit.
            journal.append(dict(objet=e["glb"], s=e.get("s"), etat="ouverture, objet écarté")); continue
        gab = importer_gabarit(e["glb"], fiche, gabarits, [os.path.join(base, "kit")])
        if e.get("sol"):
            q = p + n * e.get("ecart", .32); q.z = sonde.sol(Vector((q.x, q.y, sol)))
        else:
            q = p + n * e.get("ecart", 0.)
        poser(coll, gab, f"{e['glb']} • {i:02d}", q, n, e.get("angle", rng.uniform(-6, 6) if e.get("sol") else 0.))
        journal.append(dict(objet=e["glb"], s=e.get("s"), pos=[round(c, 2) for c in q], support=ob.name if ob else None, etat="posé"))
    for i, (e, g, dr) in enumerate(cordes):
        if not g or not dr:
            journal.append(dict(fanions=e["s"], etat="mur introuvable")); continue
        a = g[0] + g[1] * .05; b = dr[0] + dr[1] * .05
        guirlande(coll, f"Fanions • {i:02d}", a, b, e.get("fleche", .35), cfg.get("couleurs_fanions", ["#2c4c86", "#ece9e0", "#b3262c"]), rng)
        journal.append(dict(fanions=e["s"], portee=round((b - a).length, 2), etat="tendu"))
    for fichier in cfg.get("modules", []):
        # Ouvrages propres à une zone : un module voisin de la configuration, avec construire(scene, cfg, coll, rue) -> journal.
        import importlib.util
        sp = importlib.util.spec_from_file_location(os.path.splitext(fichier)[0], os.path.join(base, fichier))
        mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
        journal += mod.construire(scene, cfg, coll, sys.modules[__name__]) or []
    scene["Habillage • " + nom_coll] = True
    for j in journal:
        print("RUE", json.dumps(j, ensure_ascii=False), flush=True)
    return journal


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sortie = a.pop() if a and a[-1].endswith(".blend") else None
    sc = bpy.context.scene; sc.frame_set(398)
    for config in a:                                     # plusieurs zones s'appliquent à la suite
        j = appliquer(sc, config)
        json.dump(j, open(os.path.splitext(config)[0] + ".journal.json", "w"), ensure_ascii=False, indent=1)
        bpy.context.view_layer.update()
    if sortie:
        assert os.path.abspath(sortie) != os.path.abspath(bpy.data.filepath), "choisir un nouveau nom de fichier"
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sortie), copy=True, compress=True)
        print("ENREGISTRÉ", sortie)
