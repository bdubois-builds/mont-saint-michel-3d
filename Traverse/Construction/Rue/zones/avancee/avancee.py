"""Cour de l'Avancée et début de la Grande Rue : garde-corps de bois de la coursive, Michelettes, poubelles du rempart,
masquage des bannières bleues et de la balustrade de métal noir de la maquette.

Module de rue.py (clé "modules" de rue-avancee.json) ; ses réglages sont dans la clé "avancee" de la configuration.
Formes dessinées d'après les photos consultées (Panoramax thosam 14/07/2024, amcrepin 29/09/2024 ; Wikimedia Commons
pour les Michelettes), sans aucun pixel reporté. Les emprises viennent de la maquette (lancers de rayons). Les ouvrages
remplacés sont masqués (hide_render/hide_viewport ou modificateur Masque) et jamais supprimés ; tout est journalisé.
Les fonctions Bati et masquer_ilots reprennent celles de zones/entree/entree.py (première vague), sans modification.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector

SOURCE = "restitution d’après photos Panoramax 2024 et Wikimedia Commons ; emprise de la maquette, détail interprété"
Z = Vector((0, 0, 1))
PREFIXE = "Avancée"


def matiere(nom, couleur, rugosite=.7):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = couleur; b.inputs["Roughness"].default_value = rugosite; m.diffuse_color = couleur
    return m


class Bati:
    """Pièces rassemblées dans un seul maillage, avec un dépliage métrique (repris d'entree.py)."""

    def __init__(self, rue):
        self.rue = rue; self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def poutre(self, mat, p0, p1, b, h, haut=Z):
        p0 = Vector(p0); p1 = Vector(p1); a = p1 - p0; L = a.length
        if L < 1e-4:
            return
        a /= L; lat = a.cross(Vector(haut))
        if lat.length < 1e-4:
            lat = a.cross(Vector((1, 0, 0)))
        lat.normalize(); up = lat.cross(a).normalized()
        mx, mz = self.rue.motif(mat, (1., 1.)); i = self._mi(mat)
        coins = [(-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2)]
        v0 = [self.bm.verts.new(p0 + lat * x + up * y) for x, y in coins]
        v1 = [self.bm.verts.new(p1 + lat * x + up * y) for x, y in coins]
        per = [0, b, b + h, 2 * b + h, 2 * (b + h)]
        for k in range(4):
            k2 = (k + 1) % 4
            f = self.bm.faces.new([v0[k], v0[k2], v1[k2], v1[k]]); f.material_index = i
            for lp, (u, v) in zip(f.loops, ((per[k], 0), (per[k + 1], 0), (per[k + 1], L), (per[k], L))):
                lp[self.uv].uv = (u / mx, v / mz)
        for vv in (v0[::-1], v1):
            f = self.bm.faces.new(vv); f.material_index = i
            for lp, (x, y) in zip(f.loops, coins):
                lp[self.uv].uv = (x / mx, y / mz)

    def bloc(self, mat, bas, haut):
        """Tronc de pyramide : deux rectangles [(x, y, z) × 4] dans le même ordre (cales de granit, bacs)."""
        mx, mz = self.rue.motif(mat, (1., 1.)); i = self._mi(mat)
        vb = [self.bm.verts.new(Vector(p)) for p in bas]; vh = [self.bm.verts.new(Vector(p)) for p in haut]
        faces = [vb[::-1], vh] + [[vb[k], vb[(k + 1) % 4], vh[(k + 1) % 4], vh[k]] for k in range(4)]
        for fv in faces:
            f = self.bm.faces.new(fv); f.material_index = i
            f.normal_update(); n = f.normal
            for lp in f.loops:
                c = lp.vert.co
                u, v = (c.x, c.y) if abs(n.z) > .7 else ((c.x + c.y), c.z)
                lp[self.uv].uv = (u / mx, v / mz)

    def boule(self, mat, c, r, seg=10):
        i = self._mi(mat)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=seg // 2 + 1, radius=r)
        for v in res["verts"]:
            v.co += Vector(c)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = i
            for lp in f.loops:
                d = (lp.vert.co - Vector(c)).normalized()
                lp[self.uv].uv = (math.atan2(d.y, d.x) * r, d.z * r)

    def objet(self, nom, coll, source=SOURCE):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = source
        return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def trouver(nom):
    ob = bpy.data.objects.get(nom)
    if ob:
        return ob
    return next((o for o in bpy.data.objects if o.name.startswith(nom[:44]) and o.type == "MESH"), None)


def masquer_ilots(ob, boite, journal, materiaux=None, raison="", taille_min=0., taille_max=1e9, portes=False, exclure=None):
    """Masque les îlots contenus dans une boîte (xmin, ymin, zmin, xmax, ymax, zmax), par groupe de sommets et
    modificateur Masque inversé. Le maillage n'est pas modifié (méthode d'entree.py)."""
    me = ob.data; mw = ob.matrix_world; n = len(me.vertices); par = list(range(n))

    def racine(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges:
        i, j = racine(e.vertices[0]), racine(e.vertices[1])
        if i != j:
            par[i] = j
    co = [mw @ v.co for v in me.vertices]; G = {}
    for i in range(n):
        g = G.setdefault(racine(i), dict(lo=[1e9] * 3, hi=[-1e9] * 3, v=[], mats=set(), tri=0)); g["v"].append(i)
        for k in range(3):
            g["lo"][k] = min(g["lo"][k], co[i][k]); g["hi"][k] = max(g["hi"][k], co[i][k])
    for p in me.polygons:
        g = G[racine(p.vertices[0])]; g["tri"] += len(p.vertices) - 2
        if me.materials and me.materials[p.material_index]:
            g["mats"].add(me.materials[p.material_index].name)
    choisis = []; tri = 0; boites = []
    for g in G.values():
        if not all(g["lo"][k] >= boite[k] and g["hi"][k] <= boite[k + 3] for k in range(3)):
            continue
        if materiaux and not (g["mats"] & set(materiaux)):
            continue
        if exclure and any(x in m for m in g["mats"] for x in exclure):
            continue
        t = max(g["hi"][k] - g["lo"][k] for k in range(3))
        if t < taille_min or t > taille_max:
            continue
        if portes and g["hi"][2] - g["lo"][2] > 1.5 and max(g["hi"][0] - g["lo"][0], g["hi"][1] - g["lo"][1]) > .5:
            continue                                                            # vantaux de porte : conservés
        choisis += g["v"]; tri += g["tri"]; boites.append([round(c, 2) for c in g["lo"] + g["hi"]])
    if choisis:
        vg = ob.vertex_groups.get("Avancée • masqué") or ob.vertex_groups.new(name="Avancée • masqué")
        vg.add(choisis, 1., "REPLACE")
        if not any(m.type == "MASK" and m.vertex_group == vg.name for m in ob.modifiers):
            m = ob.modifiers.new("Avancée • masque d’un ouvrage remplacé", "MASK"); m.vertex_group = vg.name; m.invert_vertex_group = True
    journal.append(dict(ouvrage=raison, objet=ob.name, ilots=len(boites), sommets_masques=len(choisis), triangles_masques=tri,
                        boites=boites[:12], etat="îlots masqués par modificateur, non supprimés" if choisis else "rien à masquer dans la boîte"))
    return boites


def masques(p, journal):
    out = []
    for m in p.get("masques", []):
        ob = trouver(m["objet"])
        if not ob:
            journal.append(dict(ouvrage=m.get("raison", ""), objet=m["objet"], etat="objet introuvable")); continue
        out += masquer_ilots(ob, m["boite"], journal, m.get("materiaux"), m.get("raison", "ouvrage remplacé"),
                             m.get("taille_min", 0.), m.get("taille_max", 1e9), m.get("garder_portes", False), m.get("exclure"))
    return out


def du_projet(rue, nom, secours, part=.5):
    base = bpy.data.materials.get(nom)
    return base if base else matiere(PREFIXE + " • " + nom, rue.teinte(secours))


# ---------------------------------------------------------------- coursive
def coursive(scene, p, coll, rue, journal):
    """Coursive de charpente grisée sur l'emprise de la maquette : platelage, rive, poteaux porteurs à contrefiches,
    garde-corps à poteaux, lisses et planchettes verticales serrées (photos t076 à t079, a-f5a6, a-b1f8). La maquette
    y avait des barreaux de 3 cm et des pieds de 9 cm très sombres, lus comme du métal noir : ils sont masqués."""
    masques(p, journal)
    sonde = rue.Sonde(scene)
    bois = rue.variante("Village  •  Bois ancien", "Avancée • chêne grisé de la coursive", p.get("bois", "#9a9183"), p.get("part_bois", .6))
    b = Bati(rue); n_pot = 0; n_bar = 0; n_pl = 0
    for ligne in p["lignes"]:
        pts = [Vector(q) for q in ligne["points"]]
        H = ligne.get("hauteur", 1.0); vers = Vector((ligne.get("interieur", (0, 1))[0], ligne.get("interieur", (0, 1))[1], 0)).normalized()
        for a, c in zip(pts, pts[1:]):
            L = (c.xy - a.xy).length; t = (c - a); t2 = Vector((t.x, t.y, 0)).normalized()
            npan = max(1, round(L / ligne.get("pas", 1.4)))
            def P(f):
                return a + (c - a) * f
            for k in range(npan + 1):                                       # poteaux du garde-corps
                q = P(k / npan); bas = q.z - (ligne.get("rive", .22) if ligne.get("platelage") else 0.)
                b.poutre(bois, (q.x, q.y, bas), (q.x, q.y, q.z + H + .05), .11, .11); n_pot += 1
                if ligne.get("platelage"):                                  # poteau porteur et contrefiche
                    zs = sonde.sol(Vector((q.x, q.y, q.z - .3)), .2, 3.5)
                    b.poutre(bois, (q.x, q.y, zs), (q.x, q.y, bas), .14, .14); n_pot += 1
                    if k < npan:
                        q2 = P((k + .45) / npan)
                        b.poutre(bois, (q.x, q.y, zs + .45 * (bas - zs)), (q2.x, q2.y, bas - .02), .08, .08)
            for k in range(npan):
                q0 = P(k / npan); q1 = P((k + 1) / npan)
                for hh, sec in ((H, (.14, .05)), (.12, (.09, .07))):
                    b.poutre(bois, (q0.x, q0.y, q0.z + hh), (q1.x, q1.y, q1.z + hh), sec[0], sec[1])
                nb = max(1, int((q1.xy - q0.xy).length / p.get("pas_barreau", .13)))
                for j in range(1, nb):
                    q = q0 + (q1 - q0) * (j / nb)
                    b.poutre(bois, (q.x, q.y, q.z + .155), (q.x, q.y, q.z + H - .025), .022, .075, haut=t2); n_bar += 1
            if ligne.get("platelage"):
                lg = ligne.get("largeur", 1.0); e = .16
                b.poutre(bois, (a.x, a.y, a.z - .11), (c.x, c.y, c.z - .11), .24, .045, haut=vers)     # planche de rive
                b.poutre(bois, (a.x + vers.x * .06, a.y + vers.y * .06, a.z - .2), (c.x + vers.x * .06, c.y + vers.y * .06, c.z - .2), .12, .2)
                npl = int(L / (e + .012))
                for j in range(npl):
                    q = P((j + .5) / npl)
                    b.poutre(bois, (q.x, q.y, q.z - .03), (q.x + vers.x * lg, q.y + vers.y * lg, q.z - .03), e, .055); n_pl += 1
    ob = b.objet("Coursive de l’Avancée   ·   charpente et garde-corps de bois", coll)
    journal.append(dict(ouvrage="coursive", objet=ob.name, poteaux=n_pot, planchettes=n_bar, planches=n_pl, triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- Michelettes
def michelettes(scene, p, coll, rue, journal):
    """Deux bombardes de fer couchées sur deux cales trapézoïdales de granit, boulets de pierre au sol (disposition de
    la photo Commons de 2009). Le tube vient de Tripo (kit de la zone) ; cales et boulets sont en bpy."""
    sonde = rue.Sonde(scene)
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    gab = rue.importer_gabarit(p.get("glb", "tube-bombarde"), p["fiche"], gabarits)
    granit = du_projet(rue, "Village  •  Pierre taillée", "#8d8a84")
    b = Bati(rue); rng = random.Random(1434)
    for k, m in enumerate(p["pieces"]):
        c = Vector((m["c"][0], m["c"][1], 0)); ax = Vector((math.cos(math.radians(m["cap"])), math.sin(math.radians(m["cap"])), 0))
        lat = Vector((-ax.y, ax.x, 0)); L = m["longueur"]; D = m["diametre"]
        sol = sonde.sol(Vector((c.x, c.y, p.get("z_ref", 7.5))), 1.5, 3.)
        hc = p.get("hauteur_cales", .62)
        for f in (-.3, .3):                                                  # deux cales, au tiers de chaque bout
            q = c + ax * (L * f); zs = sonde.sol(Vector((q.x, q.y, sol)), 1., 2.)
            lb, lh, eb, eh = .42, .26, D * 1.05, D * .8
            bas = [q + ax * (-lb / 2) + lat * (-eb / 2), q + ax * (lb / 2) + lat * (-eb / 2), q + ax * (lb / 2) + lat * (eb / 2), q + ax * (-lb / 2) + lat * (eb / 2)]
            haut = [q + ax * (-lh / 2) + lat * (-eh / 2), q + ax * (lh / 2) + lat * (-eh / 2), q + ax * (lh / 2) + lat * (eh / 2), q + ax * (-lh / 2) + lat * (eh / 2)]
            b.bloc(granit, [(v.x, v.y, zs - .05) for v in bas], [(v.x, v.y, sol + hc) for v in haut])
        centre = Vector((c.x, c.y, sol + hc + D / 2 - .04))
        # −Y local du gabarit vers la rue : le tube est couché le long de Y, bouche en +Y.
        rue.poser(coll, gab, f"Michelette • {k + 1}", centre, -ax if m.get("bouche_vers_plus", True) else ax)
        journal.append(dict(ouvrage="michelettes", piece=k + 1, centre=[round(v, 2) for v in centre], cap=m["cap"], longueur=L, etat="posé"))
    for bq in p.get("boulets", []):
        zs = sonde.sol(Vector((bq[0], bq[1], p.get("z_ref", 7.5))), 1.5, 3.)
        b.boule(granit, (bq[0], bq[1], zs + bq[2] - .02), bq[2])
    ob = b.objet("Michelettes   ·   cales de granit et boulets", coll)
    journal.append(dict(ouvrage="michelettes", objet=ob.name, boulets=len(p.get("boulets", [])), triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- poubelles
def poubelles(scene, p, coll, rue, journal):
    """Bornes de propreté doubles en acier gris, logées dans les niches du rempart (Grande Rue, t089 et t090)."""
    axe = rue.charger_axe(os.path.join(os.path.dirname(os.path.abspath(__file__)), p["axe"])); sonde = rue.Sonde(scene)
    acier = matiere("Avancée • acier gris des poubelles", rue.teinte(p.get("couleur", "#8d9296")), .45)
    sombre = matiere("Avancée • fente sombre", rue.teinte("#202224"), .6)
    b = Bati(rue)
    for e in p["poses"]:
        o, t = rue.station(axe, e["s"]); d = rue.cote(t, e["cote"]); sol = sonde.sol(o)
        r = sonde.mur(Vector((o.x, o.y, sol + .6)), d)
        if not r:
            journal.append(dict(ouvrage="poubelles", s=e["s"], etat="mur introuvable")); continue
        w, n, sup = r; tg = Vector((-n.y, n.x, 0))
        for k in (-.5, .5):
            c = w + n * (.28 + e.get("ecart", .03)) + tg * (k * .62)
            zs = sonde.sol(Vector((c.x, c.y, sol)), 1., 2.)
            def rect(cc, a, bb, z):
                return [tuple(cc + tg * x + n * y) [:2] + (z,) for x, y in ((-a, -bb), (a, -bb), (a, bb), (-a, bb))]
            b.bloc(acier, rect(c, .29, .26, zs), rect(c, .29, .26, zs + .95))
            b.bloc(acier, rect(c + n * .01, .31, .28, zs + .95), rect(c + n * .01, .30, .27, zs + 1.02))
            b.bloc(sombre, rect(c - n * .262 + Vector((0, 0, 0)), .18, .004, zs + .78), rect(c - n * .262, .18, .004, zs + .84))
        journal.append(dict(ouvrage="poubelles", s=e["s"], support=sup.name if sup else None, pos=[round(v, 2) for v in w], etat="posé"))
    ob = b.objet("Grande Rue   ·   bornes de propreté du rempart", coll, "observé sur photo Panoramax t089 et t090 ; cotes interprétées")
    journal.append(dict(ouvrage="poubelles", objet=ob.name, triangles=triangles(ob), etat="construit"))


def bannieres(scene, p, coll, rue, journal):
    masques(p, journal)


def construire(scene, cfg, coll, rue):
    import traceback
    p = cfg.get("avancee", {}); journal = []
    for cle, ouvrage in (("bannieres", bannieres), ("coursive", coursive), ("michelettes", michelettes), ("poubelles", poubelles)):
        if cle not in p:
            continue
        try:
            ouvrage(scene, p[cle], coll, rue, journal)
        except Exception as ex:
            journal.append(dict(ouvrage=cle, etat="échec", erreur=repr(ex), trace=traceback.format_exc()[-600:]))
    # rue.py écrit la clé de scène « Habillage • <collection> », limitée à 63 octets : la configuration porte un nom
    # court et la collection reçoit ici son nom complet (55 octets).
    nom = p.get("nom_collection")
    if nom and coll.name != nom:
        ancien = coll.name; coll.name = nom
        journal.append(dict(collection=coll.name, nom_court=ancien, etat="renommée"))
    return journal
