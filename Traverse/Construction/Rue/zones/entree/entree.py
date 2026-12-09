"""Entrée du Mont, de l'Avancée à la porte du Roy : halle de la cour du Boulevard, pont-levis en bois, devanture
et galerie vitrée rouges du côté nord de la cour.

Module de rue.py (clé "modules" de rue-entree.json) ; ses réglages sont dans la clé "entree" de la configuration.
Les formes sont dessinées d'après les photos Panoramax consultées (aucun pixel reporté sur les maillages). Les
emprises viennent de la maquette. Les ouvrages remplacés sont masqués (hide_render, hide_viewport ou modificateur
Masque sur un groupe de sommets) et jamais supprimés ; chaque masquage est consigné au journal.
"""
import bpy, bmesh, math, os
from mathutils import Vector

SOURCE = "restitution d’après photos Panoramax 2024 ; emprise de la maquette, structure interprétée"
Z = Vector((0, 0, 1))


# ---------------------------------------------------------------- matériaux
def matiere(nom, couleur, rugosite=.7):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = couleur; b.inputs["Roughness"].default_value = rugosite; m.diffuse_color = couleur
    return m


def du_projet(rue, noms, secours):
    for n in noms:
        m = bpy.data.materials.get(n)
        if m:
            return m
    return matiere("Entrée • " + noms[0], rue.teinte(secours))


# ---------------------------------------------------------------- géométrie
class Bati:
    """Pièces de charpente, dalles et lattes rassemblées dans un seul maillage, avec un dépliage métrique."""

    def __init__(self, rue):
        self.rue = rue; self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def poutre(self, mat, p0, p1, b, h, haut=Z):
        """Pièce de section b × h entre deux points ; le fil du bois suit la longueur."""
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

    def prisme(self, mat, poly, z0, z1, uv_haut=None):
        """Volume droit sur un polygone [(x, y), ...] ; z0 et z1 sont des altitudes ou des fonctions de (x, y)."""
        f0 = z0 if callable(z0) else (lambda x, y: z0); f1 = z1 if callable(z1) else (lambda x, y: z1)
        mx, mz = self.rue.motif(mat, (1., 1.)); i = self._mi(mat); n = len(poly)
        bas = [self.bm.verts.new((x, y, f0(x, y))) for x, y in poly]; haut = [self.bm.verts.new((x, y, f1(x, y))) for x, y in poly]
        uvh = uv_haut or (lambda x, y: (x, y))
        for vs, sens in ((haut, 1), (bas, -1)):
            f = self.bm.faces.new(vs[::sens]); f.material_index = i
            for lp in f.loops:
                u, v = uvh(lp.vert.co.x, lp.vert.co.y); lp[self.uv].uv = (u / mx, v / mz)
        s = 0.
        for k in range(n):
            k2 = (k + 1) % n; l = (Vector(poly[k2]) - Vector(poly[k])).length
            f = self.bm.faces.new([bas[k], bas[k2], haut[k2], haut[k]]); f.material_index = i
            for lp, u in zip(f.loops, (s, s + l, s + l, s)):
                lp[self.uv].uv = (u / mx, lp.vert.co.z / mz)
            s += l

    def lame(self, mat, p0, p1, large, normale):
        """Latte plate (une seule face) entre deux points, dans le plan perpendiculaire à la normale."""
        p0 = Vector(p0); p1 = Vector(p1); a = p1 - p0
        if a.length < 1e-3:
            return
        w = a.normalized().cross(Vector(normale)).normalized() * large / 2
        f = self.bm.faces.new([self.bm.verts.new(q) for q in (p0 - w, p1 - w, p1 + w, p0 + w)]); f.material_index = self._mi(mat)
        for lp, uv in zip(f.loops, ((0, 0), (0, a.length), (large, a.length), (large, 0))):
            lp[self.uv].uv = uv

    def objet(self, nom, coll, source=SOURCE):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = source
        return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def enveloppe(pts):
    """Enveloppe convexe 2D, sens trigonométrique."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    def demi(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(p)
        return h
    bas = demi(pts); haut = demi(pts[::-1])
    return bas[:-1] + haut[:-1]


# ---------------------------------------------------------------- masquage
def trouver(nom):
    """Objet par son nom, ou par le début de son nom (Blender tronque les noms à 63 octets)."""
    ob = bpy.data.objects.get(nom)
    if ob:
        return ob
    return next((o for o in bpy.data.objects if o.name.startswith(nom[:44]) and o.type == "MESH"), None)


def rouge_du_projet(rue, p):
    """Le rouge des menuiseries est celui de la devanture déjà présente dans la maquette, pour que la cour reste cohérente."""
    m = bpy.data.materials.get(p.get("rouge_materiau", "Bourg   ·   Carmin"))
    return m or rue.variante("Village  •  Bois ancien", "Entrée • rouge des menuiseries", p.get("rouge", "#8a2623"), .9)


def distance_ligne(x, y, ligne):
    best = 1e9
    for (ax, ay), (bx, by) in zip(ligne, ligne[1:]):
        dx, dy = bx - ax, by - ay; f = max(0., min(1., ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - f * dx, y - ay - f * dy))
    return best
def masquer_objets(fragments, journal, motif_ouvrage):
    noms = []
    for ob in bpy.data.objects:
        if any(f in ob.name for f in fragments) and not ob.name.startswith(("Gabarit", "Entrée")):
            ob.hide_render = True; ob.hide_viewport = True; noms.append(ob.name)
    journal.append(dict(ouvrage=motif_ouvrage, masques=sorted(noms), etat="masqués, non supprimés"))
    return noms


def masquer_ilots(ob, boite, journal, materiaux=None, raison="", exclure=None, taille_min=0., ligne=None, tol=.6):
    """Masque les îlots de maillage contenus dans une boîte (xmin, ymin, zmin, xmax, ymax, zmax), par un groupe de
    sommets et un modificateur Masque inversé. Le maillage n'est pas modifié."""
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
    choisis = []; tri = 0
    for g in G.values():
        dans = all(g["lo"][k] >= boite[k] and g["hi"][k] <= boite[k + 3] for k in range(3))
        if not dans or (materiaux and not (g["mats"] & set(materiaux))) or (exclure and (g["mats"] & set(exclure))):
            continue
        if max(g["hi"][k] - g["lo"][k] for k in range(3)) < taille_min:
            continue
        if ligne and distance_ligne((g["lo"][0] + g["hi"][0]) / 2, (g["lo"][1] + g["hi"][1]) / 2, ligne) > tol:
            continue
        choisis += g["v"]; tri += g["tri"]
    if choisis:
        vg = ob.vertex_groups.get("Entrée • masqué") or ob.vertex_groups.new(name="Entrée • masqué")
        vg.add(choisis, 1., "REPLACE")
        if not any(m.type == "MASK" and m.vertex_group == vg.name for m in ob.modifiers):
            m = ob.modifiers.new("Entrée • masque d’un ouvrage remplacé", "MASK"); m.vertex_group = vg.name; m.invert_vertex_group = True
    journal.append(dict(ouvrage=raison, objet=ob.name, sommets_masques=len(choisis), triangles_masques=tri,
                        etat="îlots masqués par modificateur, non supprimés" if choisis else "rien à masquer dans la boîte"))
    return tri


def masques(p, journal, ouvrage):
    for m in p.get("masques", []):
        ob = trouver(m["objet"])
        if ob:
            masquer_ilots(ob, m["boite"], journal, m.get("materiaux"), ouvrage + " : " + m.get("raison", "ouvrage remplacé"), m.get("exclure"),
                          m.get("taille_min", 0.), m.get("ligne"), m.get("tol", .6))
        else:
            journal.append(dict(ouvrage=ouvrage, objet=m["objet"], etat="objet introuvable"))


# ---------------------------------------------------------------- halle de la cour du Boulevard
def halle(scene, p, coll, rue, axe, journal):
    src = bpy.data.objects.get(p["emprise"])
    if "polygone" in p:
        H = [tuple(q) for q in p["polygone"]]
    elif src:
        monde = [src.matrix_world @ v.co for v in src.data.vertices]; zmin = min(q.z for q in monde)
        H = enveloppe([(q.x, q.y) for q in monde if q.z < zmin + 1.])               # pied des murs, sans les débords de toit
    else:
        journal.append(dict(ouvrage="halle", etat="emprise introuvable")); return
    # Rive sur cour : la plus longue arête de l'enveloppe tournée vers l'axe de la voie.
    centre = Vector((sum(x for x, _ in H) / len(H), sum(y for _, y in H) / len(H)))
    pa = min(axe, key=lambda st: (st["x"] - centre.x) ** 2 + (st["y"] - centre.y) ** 2); vers = (Vector((pa["x"], pa["y"])) - centre).normalized()
    best = None
    for k in range(len(H)):
        a, b = Vector(H[k]), Vector(H[(k + 1) % len(H)]); e = b - a
        if e.length < 1e-3:
            continue
        no = Vector((e.y, -e.x)).normalized(); note = e.length * max(0., no.dot(vers))
        if best is None or note > best[0]:
            best = (note, a, b, no)
    _, a, b, n2 = best
    if (b - a).dot(Vector((pa["tx"], pa["ty"]))) < 0:
        a, b = b, a
    A = a + (b - a).normalized() * p.get("retrait_ouest", 0.); B = b - (b - a).normalized() * p.get("retrait_est", 0.)
    t2 = (B - A).normalized(); L = (B - A).length
    t = Vector((t2.x, t2.y, 0)); n = Vector((n2.x, n2.y, 0))
    loc = [((Vector(q) - A).dot(t2), (Vector(q) - A).dot(n2)) for q in H]          # emprise en (u, d), d < 0 vers le fond
    # L'emprise de la maquette s'arrête avant la courtine : la halle réelle s'y adosse, on prolonge donc le fond.
    loc = [(u, d - p.get("recul_fond", 0.) if d < -1. else d) for u, d in loc]

    def fond(u):
        ds = []
        for k in range(len(loc)):
            (u1, d1), (u2, d2) = loc[k], loc[(k + 1) % len(loc)]
            if abs(u2 - u1) > 1e-6 and min(u1, u2) - 1e-6 <= u <= max(u1, u2) + 1e-6:
                ds.append(d1 + (d2 - d1) * (u - u1) / (u2 - u1))
        return max(0.6, min(p.get("profondeur_max", 99.), -min(ds))) if ds else 0.6

    def P(u, d, z):
        return Vector((A.x + t.x * u + n.x * d, A.y + t.y * u + n.y * d, z))

    sonde = rue.Sonde(scene)                                                        # sols relevés avant tout masquage
    nb = max(2, round(L / p.get("trame", 2.9))); us = [L * k / nb for k in range(nb + 1)]
    sols = [sonde.sol(P(u, .7, pa["z"])) for u in us]
    z_sab = max(sols) + p.get("sabliere", 3.0)

    def z_sol(u):                                                                   # le sol de la halle suit la pente de la cour, une marche plus haut
        return sols[0] + (sols[-1] - sols[0]) * u / L + p.get("marche", .2)

    def z_mur(u):
        return z_sol(u) + p.get("muret", .5)
    prof = max(fond(u) for u in us); pente = min(math.radians(p.get("pente", 17.)), math.atan(p.get("montee_max", 2.6) / max(prof, 1.)))
    tan = math.tan(pente); deb = p.get("debord", .65); ax = -.2                      # axe de la file de poteaux
    journal.append(dict(ouvrage="halle", emprise=[[round(c, 2) for c in q] for q in H], rive=[[round(c, 2) for c in A], [round(c, 2) for c in B]],
                        longueur=round(L, 2), profondeur=[round(fond(u), 2) for u in us], sols=[round(z, 2) for z in sols],
                        sol_halle=[round(z_sol(0.), 2), round(z_sol(L), 2)], sabliere=round(z_sab, 2), pente_deg=round(math.degrees(pente), 1)))
    masquer_objets(p.get("masquer", ["La Terrasse"]), journal, "halle : bâtiment de pierre fermé remplacé par la halle ouverte")

    bois = rue.variante("Village  •  Bois ancien", "Entrée • chêne de la halle", p.get("bois", "#6a5644"), p.get("part_bois", .5))
    rouge = rouge_du_projet(rue, p)
    pierre = du_projet(rue, ["Village  •  Pierre taillée"], "#b9b0a0")
    pave = du_projet(rue, ["Village  •  Pavés de la rue", "Sols • granit de chaussée"], "#8d8a84")
    ardoise = du_projet(rue, ["Toitures du bourg • ardoise et lichens", "Village  •  Ardoises bleu foncé"], "#3c4249")
    g = Bati(rue)

    def toit(d):                                                                    # dessus des chevrons
        return z_sab + .11 + (ax - d) * tan

    def quad(u0, u1, d0, d1):
        return [tuple(P(u, d, 0).xy) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]

    # Sol de la halle et muret sur cour, interrompu à la travée d'entrée
    A3 = Vector((A.x, A.y, 0))

    def u_de(x, y):
        return (Vector((x, y, 0)) - A3).dot(t)
    g.prisme(pave, [tuple(P(u, d, 0).xy) for u, d in loc], min(sols) - p.get("fondation", 2.8), lambda x, y: z_sol(u_de(x, y)))
    entree = p.get("travee_entree", nb - 1); ep = .4
    for k in range(nb):
        if k == entree:
            for q in (-1, 1):                                                       # jouées de l'entrée
                uu = us[k] if q < 0 else us[k + 1]
                g.prisme(pierre, quad(uu - .14, uu + .14, -ep, 0), min(sols) - .4, lambda x, y: z_mur(u_de(x, y)))
            continue
        g.prisme(pierre, quad(us[k], us[k + 1], -ep, 0), min(sols) - .4, lambda x, y: z_mur(u_de(x, y)) - .07)
        g.prisme(pierre, quad(us[k], us[k + 1], -ep - .03, .03), lambda x, y: z_mur(u_de(x, y)) - .07, lambda x, y: z_mur(u_de(x, y)))   # tablette
    # Retours latéraux : muret et rive de toit
    for cote_u, nom_cote in ((0., "ouest"), (L, "est")):
        if not p.get("retours", {}).get(nom_cote, True):
            continue
        f_ = fond(cote_u + (.05 if cote_u == 0 else -.05)); lg = min(f_, p.get("retour_max", 3.2))
        s_ = 1 if cote_u == 0 else -1
        g.prisme(pierre, quad(cote_u, cote_u + s_ * ep, -lg, -ep) if s_ > 0 else quad(cote_u - ep, cote_u, -lg, -ep), min(sols) - .4, z_mur(cote_u))
        g.poutre(bois, P(cote_u + s_ * .2, ax, z_mur(cote_u)), P(cote_u + s_ * .2, ax, z_sab - .24), .2, .2, t)
        g.poutre(bois, P(cote_u + s_ * .2, -lg + .1, z_mur(cote_u)), P(cote_u + s_ * .2, -lg + .1, toit(-lg + .1) - .2), .2, .2, t)
        g.poutre(bois, P(cote_u + s_ * .2, ax, z_sab - .12), P(cote_u + s_ * .2, -f_ - .2, z_sab - .12), .18, .22)
    # File de poteaux, sablière, aisseliers, entraits
    for k, u in enumerate(us):
        uu = min(max(u, .2), L - .2)
        g.poutre(bois, P(uu, ax, z_mur(uu) - .02), P(uu, ax, z_sab - .24), .2, .2, t)
        for q in (-1, 1):
            if 0 <= k + q <= nb:
                g.poutre(bois, P(uu + q * .1, ax, z_sab - 1.12), P(uu + q * .92, ax, z_sab - .2), .15, .09, n)
        f_ = fond(uu)
        g.poutre(bois, P(uu, ax, z_sab - .12), P(uu, -f_ - .2, z_sab - .12), .17, .22)                      # entrait
        g.poutre(bois, P(uu, ax - .1, z_sab - 1.05), P(uu, ax - .95, z_sab - .2), .14, .09, t)              # lien vers l'entrait
        if f_ > p.get("portee_max", 4.6):                                                                   # file intermédiaire
            dm = -f_ * .52
            g.poutre(bois, P(uu, dm, z_sol(uu) - .05), P(uu, dm, toit(dm) - .11 - .2), .2, .2, t)
            g.poutre(bois, P(uu, dm, z_sab + .01), P(uu, dm, toit(dm) - .11 - .2), .16, .16, t)
    g.poutre(bois, P(-.1, ax, z_sab - .12), P(L + .1, ax, z_sab - .12), .2, .24)                             # sablière
    if prof > p.get("portee_max", 4.6):                                                                      # panne intermédiaire
        pts = [(min(max(u, .2), L - .2), -fond(min(max(u, .2), L - .2)) * .52) for u in us if fond(min(max(u, .2), L - .2)) > p.get("portee_max", 4.6)]
        for (u0, d0), (u1, d1) in zip(pts, pts[1:]):
            g.poutre(bois, P(u0, d0, toit(d0) - .11 - .1), P(u1, d1, toit(d1) - .11 - .1), .18, .2)
    # Chevrons, voliges, ardoise, planche de rive
    nc = max(2, round(L / p.get("chevrons", .62)))
    for k in range(nc + 1):
        u = .12 + (L - .24) * k / nc; f_ = fond(u) + .25
        g.poutre(bois, P(u, deb, toit(deb) - .055), P(u, -f_, toit(-f_) - .055), .07, .11)
    def z_toit(x, y):
        return toit((Vector((x, y, 0)) - A3).dot(n))
    couv = []
    for u, d in loc:                                                                # débord sur cour, engravure au fond
        uu = u - .25 if u < L / 2 else u + .25
        couv.append(tuple(P(uu, deb if d > -.3 else max(d - .3, -p.get("profondeur_max", 99.) - .3), 0).xy))
    uvt = lambda x, y: ((Vector((x, y, 0)) - A3).dot(t), -(Vector((x, y, 0)) - A3).dot(n) / math.cos(pente))
    g.prisme(bois, couv, lambda x, y: z_toit(x, y), lambda x, y: z_toit(x, y) + .025, uvt)
    g.prisme(ardoise, couv, lambda x, y: z_toit(x, y) + .025, lambda x, y: z_toit(x, y) + .07, uvt)
    g.poutre(bois, P(-.25, deb + .012, toit(deb) - .05), P(L + .25, deb + .012, toit(deb) - .05), .028, .19)
    ob = g.objet("Halle de la cour du Boulevard   ·   charpente et appentis", coll)
    journal.append(dict(ouvrage="halle", objet=ob.name, travees=nb, chevrons=nc + 1, triangles=triangles(ob), etat="construit"))

    # Garde-corps rouges en croix de Saint-André, entre poteaux, sur la tablette du muret
    r = Bati(rue); hg = p.get("garde_corps", .72); croix = 0
    for k in range(nb):
        if k == entree:
            continue
        u0 = min(max(us[k], .2), L - .2) + .1; u1 = min(max(us[k + 1], .2), L - .2) - .1; npan = max(1, round((u1 - u0) / p.get("panneau", 1.35)))
        r.poutre(rouge, P(u0, ax, z_mur(u0) + .05), P(u1, ax, z_mur(u1) + .05), .06, .07)
        r.poutre(rouge, P(u0, ax, z_mur(u0) + hg), P(u1, ax, z_mur(u1) + hg), .07, .08)
        for q in range(npan + 1):
            uq = u0 + (u1 - u0) * q / npan
            if 0 < q < npan:
                r.poutre(rouge, P(uq, ax, z_mur(uq) + .08), P(uq, ax, z_mur(uq) + hg - .04), .06, .06, t)
            if q < npan:
                ua = uq + .03; ub = u0 + (u1 - u0) * (q + 1) / npan - .03
                r.poutre(rouge, P(ua, ax, z_mur(ua) + .09), P(ub, ax, z_mur(ub) + hg - .045), .055, .045, n)
                r.poutre(rouge, P(ua, ax, z_mur(ua) + hg - .045), P(ub, ax, z_mur(ub) + .09), .055, .045, n); croix += 1
    ob = r.objet("Halle de la cour du Boulevard   ·   garde-corps en croix de Saint-André", coll)
    journal.append(dict(ouvrage="halle", objet=ob.name, croix=croix, triangles=triangles(ob), etat="construit"))
    lampes = []
    for k in p.get("lampes_travees", []):                                           # la halle est éclairée sur les photos de 2024
        um = (us[k] + us[k + 1]) / 2; dm = -fond(um) * .4
        ld = bpy.data.lights.new("Halle • lumière d’ambiance", "POINT"); ld.energy = p.get("lampes_watts", 110.); ld.color = (1., .8, .58); ld.shadow_soft_size = .22
        lo = bpy.data.objects.new(f"Halle de la cour du Boulevard   ·   lumière {k + 1}", ld); lo.location = P(um, dm, toit(dm) - .55); coll.objects.link(lo)
        lo["msm_source"] = "interprétation : éclairage d’ambiance visible sur les photos Panoramax de 2024"; lampes.append([round(c, 2) for c in lo.location])
    if lampes:
        journal.append(dict(ouvrage="halle", lumieres=lampes, watts=p.get("lampes_watts", 110.), etat="posées (interprétation)"))


# ---------------------------------------------------------------- pont-levis de la porte du Roy
def garde_corps_bois(g, bois, latte, pts, h=1.08, pas=1.5, normale_haut=None):
    """Garde-corps en bois sur une polyligne de points 3D posés au sol : poteaux, main courante, lisse, treillis bas."""
    panneaux = 0
    for p0, p1 in zip(pts, pts[1:]):
        p0 = Vector(p0); p1 = Vector(p1); a = p1 - p0; L = Vector((a.x, a.y, 0)).length
        if L < .3:
            continue
        tt = Vector((a.x, a.y, 0)).normalized(); nn = Vector((-tt.y, tt.x, 0)); npan = max(1, round(L / pas))
        for q in range(npan + 1):
            c = p0 + a * (q / npan)
            g.poutre(bois, c - Z * .05, c + Z * (h + .05), .11, .11, tt)
        for q in range(npan):
            c0 = p0 + a * (q / npan) + tt * .055; c1 = p0 + a * ((q + 1) / npan) - tt * .055
            g.poutre(bois, c0 + Z * h, c1 + Z * h, .13, .05)                         # main courante à plat
            g.poutre(bois, c0 + Z * .70, c1 + Z * .70, .035, .13)                   # lisse médiane en planche
            g.poutre(bois, c0 + Z * .56, c1 + Z * .56, .05, .06)                    # cadre haut du treillis
            g.poutre(bois, c0 + Z * .13, c1 + Z * .13, .05, .06)                    # cadre bas
            zb, zt = .16, .53; Hh = zt - zb; lp = (c1 - c0).length; s = .085; pente = (c1.z - c0.z) / max(lp, 1e-3)
            for sens, dec in ((1, .006), (-1, -.006)):
                k = -int(Hh / s) - 1
                while k * s < lp:
                    ua = max(0., k * s); ub = min(lp, k * s + Hh)
                    if ub - ua > .03:
                        za = (ua - k * s) if sens > 0 else Hh - (ua - k * s); zc = (ub - k * s) if sens > 0 else Hh - (ub - k * s)
                        g.lame(latte, c0 + tt * ua + Z * (zb + za + pente * ua) + nn * dec, c0 + tt * ub + Z * (zb + zc + pente * ub) + nn * dec, .024, nn)
                    k += 1
            panneaux += 1
    return panneaux


def pont(scene, p, coll, rue, axe, journal):
    sonde = rue.Sonde(scene)
    a = Vector((p["a"][0], p["a"][1], 0)); b = Vector((p["b"][0], p["b"][1], 0)); tt = (b - a).normalized(); nn = Vector((-tt.y, tt.x, 0))
    W = p["largeur"]; z = p["z"] + p.get("surepaisseur", .03)
    bois = rue.variante("Village  •  Bois ancien", "Entrée • chêne grisé du pont-levis", p.get("bois", "#a39c92"), p.get("part", .7))
    bois_gc = rue.variante("Village  •  Bois ancien", "Entrée • bois des garde-corps du pont-levis", p.get("bois_garde_corps", p.get("bois", "#a39c92")), p.get("part", .7))
    fer = du_projet(rue, ["L’atelier • fer", "Bourg   ·   Fer"], "#2b2b2e")
    masques(p, journal, "pont-levis")                                                # ancien tablier sombre et garde-corps de métal
    g = Bati(rue); nl = max(4, round(W / p.get("planche", .21))); lw = W / nl
    for k in range(nl):                                                              # platelage dans le sens de la marche
        off = -W / 2 + lw * (k + .5)
        g.poutre(bois, a + nn * off + Z * (z - .03), b + nn * off + Z * (z - .03), lw - p.get("joint", .014), .06)
    for f_ in p.get("ferrures", [.12, .5, .88]):                                     # plats de fer boulonnés en travers
        c = a + (b - a) * f_
        g.poutre(fer, c - nn * (W / 2 - .04) + Z * (z + .003), c + nn * (W / 2 - .04) + Z * (z + .003), p.get("ferrure", .045), .006)
    ob = g.objet("Pont-levis   ·   platelage de chêne grisé", coll)
    journal.append(dict(ouvrage="pont-levis", objet=ob.name, planches=nl, triangles=triangles(ob), etat="construit"))
    gc = Bati(rue); n_p = 0; lignes = []
    for ligne in p.get("garde_corps", []):
        pts = []
        for x, y, *reste in ligne:
            zz = reste[0] if reste else sonde.sol(Vector((x, y, p["z"] + .3)), haut=1.2, bas=2.5)
            pts.append(Vector((x, y, zz)))
        n_p += garde_corps_bois(gc, bois_gc, bois_gc, pts, p.get("hauteur", 1.08), p.get("pas", 1.5))
        lignes.append([[round(c, 2) for c in q] for q in pts])
    ob = gc.objet("Pont-levis   ·   garde-corps de bois à treillis", coll)
    journal.append(dict(ouvrage="pont-levis", objet=ob.name, panneaux=n_p, lignes=lignes, triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- devanture et galerie rouges, côté nord
class Mur:
    """Peau de rue.py adressée depuis l'extrémité ouest : w le long du mur vers l'est, z vertical, d en saillie."""

    def __init__(self, rue, ouest, est, vers):
        o = Vector((ouest[0], ouest[1], 0)); e = Vector((est[0], est[1], 0)); self.L = (e - o).length
        tt = (e - o).normalized(); n = Vector((-tt.y, tt.x, 0))
        if n.dot(vers - o) < 0:
            n = -n
        self.n = n; self.t = tt; self.o = o
        # Peau : t = (n.y, -n.x) ; selon le côté, w croît dans le sens de t ou à rebours.
        self.g = rue.Peau(e if Vector((n.y, -n.x, 0)).dot(tt) < 0 else o, n, self.L); self.rebours = Vector((n.y, -n.x, 0)).dot(tt) < 0

    def _u(self, w0, w1):
        return (self.L - w1, self.L - w0) if self.rebours else (w0, w1)

    def boite(self, mat, w0, w1, z0, z1, d0, d1, fil="v"):
        u0, u1 = self._u(w0, w1); self.g.boite(mat, u0, u1, z0, z1, d0, d1, fil)

    def pente(self, mat, w0, w1, zh, zb, d0, d1, ep=.035):
        u0, u1 = self._u(w0, w1); self.g.pente(mat, u0, u1, zh, zb, d0, d1, ep)

    def point(self, w, d, z):
        return Vector((self.o.x + self.t.x * w + self.n.x * d, self.o.y + self.t.y * w + self.n.y * d, z))


def vitrage(m, mats, w0, w1, z0, z1, d, colonnes, rangs, montant=.03):
    """Châssis à petits bois : fond sombre, verre, grille de bois peint."""
    rouge, verre, ombre = mats
    m.boite(ombre, w0, w1, z0, z1, d - .07, d - .045)
    m.boite(verre, w0, w1, z0, z1, d - .012, d - .004)
    for q in range(1, colonnes):
        wq = w0 + (w1 - w0) * q / colonnes; m.boite(rouge, wq - montant / 2, wq + montant / 2, z0, z1, d - .004, d + .018)
    for q in range(1, rangs):
        zq = z0 + (z1 - z0) * q / rangs; m.boite(rouge, w0, w1, zq - montant / 2, zq + montant / 2, d - .004, d + .016, "h")


def devanture(scene, p, coll, rue, axe, journal):
    sonde = rue.Sonde(scene)
    rouge = rouge_du_projet(rue, p)
    verre = du_projet(rue, ["Verre soufflé • air et reflets", "L’atelier • vitre"], "#20262a")
    ombre = du_projet(rue, ["Bourg   ·   Ombre", "Abbatiale · Ombre"], "#0c0c0d")
    pierre = du_projet(rue, ["Village  •  Pierre taillée"], "#b9b0a0")
    zinc = du_projet(rue, ["Bourg   ·   Zinc", "Zinc • patine des toits"], "#77797c")
    mats = (rouge, verre, ombre)
    masques(p, journal, "devanture")
    for i, seg in enumerate(p.get("segments", [])):
        o, e = seg["ouest"], seg["est"]; mil = Vector(((o[0] + e[0]) / 2, (o[1] + e[1]) / 2, 0))
        pa = min(axe, key=lambda st: (st["x"] - mil.x) ** 2 + (st["y"] - mil.y) ** 2)
        m = Mur(rue, o, e, Vector((pa["x"], pa["y"], 0))); L = m.L
        zs = [sonde.sol(m.point(w, .45, pa["z"])) for w in (0., L / 2, L)]; z0 = min(zs) - .05; zr = max(zs)
        if seg.get("type", "devanture") == "devanture":
            hs = seg.get("soubassement", .78); hv = seg.get("linteau", 2.78); hb = seg.get("bandeau", 3.2); sa = seg.get("saillie", .36)
            piliers = sorted((q if isinstance(q, list) else [q, .5]) for q in seg.get("piliers", [])); sections = []; deb = 0.
            zr_haut = zr

            def sol_w(w):
                return zs[0] + (zs[1] - zs[0]) * w / (L / 2) if w < L / 2 else zs[1] + (zs[2] - zs[1]) * (w - L / 2) / (L / 2)
            for w, lg in piliers:                                                                         # trumeaux de granit
                zr = sol_w(w)
                m.boite(pierre, w - lg / 2, w + lg / 2, z0, zr + hb + .02, -.03, sa + .08)
                m.boite(pierre, w - lg / 2 - .04, w + lg / 2 + .04, zr + hb + .02, zr + hb + .14, -.03, sa + .12, "h")
                m.boite(pierre, w - lg / 2 - .03, w + lg / 2 + .03, z0, zr + .22, -.03, sa + .11, "h")
                sections.append((deb, w - lg / 2)); deb = w + lg / 2
            sections.append((deb, L)); portes = seg.get("portes", []); nbt = 0
            for a_, b_ in sections:
                if b_ - a_ < .5:
                    continue
                nb = max(1, round((b_ - a_) / seg.get("trame", 1.15))); pas = (b_ - a_) / nb; nbt += nb; zr = sol_w((a_ + b_) / 2)
                m.boite(rouge, a_, b_, zr + hv, zr + hb, -.03, sa + .03, "h")                               # bandeau
                m.boite(rouge, a_, b_, zr + hb, zr + hb + .07, -.03, sa + .1, "h")                          # corniche
                m.boite(rouge, a_, b_, zr + hv - .06, zr + hv, -.03, sa + .05, "h")
                for k in range(nb + 1):                                                                   # montants
                    wk = a_ + pas * k; lg = .1 if k in (0, nb) else .085
                    m.boite(rouge, max(a_, wk - lg / 2), min(b_, wk + lg / 2), z0, zr + hv, -.03, sa + .02)
                for k in range(nb):
                    w0 = a_ + pas * k + .045; w1 = a_ + pas * (k + 1) - .045; porte = any(w0 <= q <= w1 for q in portes); hp = .34 if porte else hs
                    m.boite(rouge, w0, w1, z0, zr + hp, -.03, sa - .02)                                    # allège pleine
                    m.boite(rouge, w0 + .09, w1 - .09, zr + .12, zr + hp - .1, sa - .02, sa)               # panneau en table
                    m.boite(rouge, w0, w1, zr + hp, zr + hp + .06, -.03, sa + .03, "h")                    # pièce d'appui
                    zi = zr + seg.get("imposte", 2.2)
                    m.boite(rouge, w0, w1, zi - .035, zi + .035, -.03, sa + .01, "h")                      # traverse d'imposte
                    vitrage(m, mats, w0, w1, zr + hp + .06, zi - .035, sa, 2 if porte else 3, 3 if porte else 4)
                    vitrage(m, mats, w0, w1, zi + .035, zr + hv - .06, sa, 2 if porte else 3, 1)
            for j, pm in enumerate(seg.get("porte_menus", [])):                                           # cadre porte-menu du kit, sur un trumeau
                fiche = pm.get("fiche") or p.get("kit", {}).get(pm.get("glb", "porte-menu"))
                gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
                if fiche and gabarits:
                    gab = rue.importer_gabarit(pm.get("glb", "porte-menu"), fiche, gabarits)
                    q = m.point(pm["w"], sa + .08, sol_w(pm["w"]) + pm.get("h", 1.5)); rue.poser(coll, gab, f"porte-menu • entrée {j:02d}", q, m.n)
                    journal.append(dict(ouvrage="devanture", objet="porte-menu", pos=[round(c, 2) for c in q], support="trumeau de granit", etat="posé"))
            nom = f"Cour du Boulevard   ·   devanture rouge {i + 1:02d}"
        else:                                                                                             # galerie vitrée d'étage
            zb = zr + seg.get("bas", 3.5); zh = zr + seg.get("haut", 5.95); D = seg.get("saillie", .5); ha = seg.get("allege", .82)
            nb = max(2, round(L / seg.get("trame", .78)))
            m.boite(rouge, -.05, L + .05, zb - .12, zb, -.03, D + .05, "h")                               # plancher mouluré
            for k in range(max(2, round(L / 1.5)) + 1):                                                   # consoles
                wk = .1 + (L - .2) * k / max(2, round(L / 1.5))
                u0, u1 = m._u(wk - .06, wk + .06); m.g.console(rouge, (u0 + u1) / 2, zb - .12, .12, .42, -.03, D)
            m.boite(rouge, 0, L, zb, zb + ha, -.03, D - .02)                                              # allège
            m.boite(rouge, -.02, L + .02, zb + ha, zb + ha + .06, -.03, D + .03, "h")
            m.boite(rouge, 0, L, zh - .3, zh, -.03, D + .02, "h")                                         # entablement
            m.boite(rouge, -.04, L + .04, zh, zh + .06, -.03, D + .09, "h")
            m.pente(zinc, -.04, L + .04, zh + .3, zh + .06, -.03, D + .09)
            m.boite(ombre, .03, L - .03, zb + ha + .06, zh - .3, -.03, D - .1)                            # volume sombre de la galerie
            for k in range(nb + 1):
                wk = L * k / nb; lg = .1 if k in (0, nb) else .07
                m.boite(rouge, max(0, wk - lg / 2), min(L, wk + lg / 2), zb + ha + .06, zh - .3, D - .1, D + .02)
            for k in range(nb):
                w0 = L * k / nb + .035; w1 = L * (k + 1) / nb - .035
                m.boite(rouge, w0 + .07, w1 - .07, zb + .1, zb + ha - .1, D - .02, D)                     # panneaux d'allège
                vitrage(m, mats, w0, w1, zb + ha + .06, zh - .3, D, 2, 4)
            nom = f"Cour du Boulevard   ·   galerie vitrée rouge {i + 1:02d}"
        ob = m.g.objet(nom, coll); ob["msm_source"] = SOURCE
        journal.append(dict(ouvrage="devanture", objet=ob.name, type=seg.get("type", "devanture"), longueur=round(L, 2), sol=[round(z, 2) for z in zs],
                            normale=[round(c, 3) for c in m.n], triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- entrée du module
def construire(scene, cfg, coll, rue):
    p = cfg.get("entree", {}); journal = []
    axe = rue.charger_axe(os.path.join(os.path.dirname(os.path.abspath(__file__)), cfg.get("axe", "axe-entree.json")))
    for cle, ouvrage in (("devanture", devanture), ("pont", pont), ("halle", halle)):
        if cle not in p or p[cle].get("inactif"):
            continue
        try:
            ouvrage(scene, p[cle], coll, rue, axe, journal)
        except Exception as ex:                                                      # un ouvrage en échec n'empêche pas les autres
            import traceback
            journal.append(dict(ouvrage=cle, etat="échec", erreur=repr(ex), trace=traceback.format_exc()[-600:]))
        bpy.context.view_layer.update()
    return journal
