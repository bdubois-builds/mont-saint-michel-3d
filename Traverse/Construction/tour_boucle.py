"""Tour Boucle · logis sous comble, parapet à canonnières et guérite (V40).

Remplace, sans rien supprimer, la maison à deux niveaux et le muret bas du bastion :
les objets anciens sont masqués (rendu et vue) ou retirés par un modificateur Masque réversible.

    blender -b Mont-V39.blend --python Traverse/Construction/tour_boucle.py -- Mont-V40.blend

Sources. Emprise du logis : polygone OpenStreetMap déjà présent dans la maquette. Niveaux : relevés
dans le master V39 (chemin de ronde à 18,00 m NGF). Parapet épais de 1,84 m porté en partie par les
corbeaux, comble à deux versants et deux croupes appuyés contre un pignon de pierre, échauguette carrée
à l'extrémité de l'éperon : Paul Gout, 1910, t. 2, p. 570-571. Proportions des baies, des souches et de
la couverture : photographies Wikimedia Commons du dossier References/par-zone/remparts/tour-boucle.
Interprété : baies du mur sud-est et de la croupe, intérieur de la guérite, largeur du chemin de ronde.
`retirer()` rétablit l'état V39.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector

GRAINE = 40
ZW = 18.00          # chemin de ronde du bastion (relevé V39)
EGOUT = 2.35        # hauteur de l'égout au-dessus du chemin de ronde
FAITE = EGOUT + 6.50
SOL_PIGNON = 12.30  # pied du pignon sud-ouest, côté jardin
# Emprise du logis (OSM), sens trigonométrique : O, S, E1, E2, NE, N
LOGIS = [(124.85, 34.77), (131.63, 29.68), (138.91, 34.49), (139.41, 39.16), (137.57, 41.55), (133.25, 41.88)]
R2 = (135.28, 37.505)                       # fin du faîtage, départ des croupes
# Nu extérieur du mur du bastion en tête (relevé V39), sens trigonométrique
BASTION = [(135.90, 25.60), (143.45, 32.40), (144.45, 45.50), (130.90, 46.60), (122.40, 40.50)]
SAILLIE, EPAISSEUR = 0.67, 1.84             # parapet : saillie sur corbeaux, épaisseur (Gout)
H_INT, H_EXT = 1.20, 1.85                   # hauteurs du parapet côté ronde et côté grève
ANCIENS = "Bastion de la Tour Boucle"       # objets de l'ancienne maison
MASQUE = "V40 • Tour Boucle • ancien état masqué"
COLLECTION = "V40 • Tour Boucle • logis, parapet et guérite"
M_MOELLON, M_TAILLE = "Village  •  Moellons et joints de sable", "Village  •  Pierre taillée"
M_ARDOISE, M_MUR, M_COURONNE = "Toitures du bourg • ardoise et lichens", "Estran • Murailles", "Remparts • couronnement en granit roux"
M_BOIS, M_VITRE, M_NOIR, M_ENDUIT, M_FER = "Village  •  Bois ancien", "L’atelier • vitre", "L’atelier • noir", "L’atelier • ivoire", "L’atelier • fer"
M_CHENE, M_BLOND, M_ROUX = M_BOIS, M_TAILLE, M_COURONNE
M_LAUZE = "V40 • Lauzes de schiste • lichens dorés"
ECHELLE = {M_MOELLON: .541, M_TAILLE: .541, M_ARDOISE: .34, M_LAUZE: .34, M_MUR: .435, M_COURONNE: .435, M_BOIS: .541}


def lauzes():
    """Couverture en lauzes de schiste gris, teinte propre à chaque pierre, lichens dorés par plaques."""
    m = bpy.data.materials.get(M_LAUZE)
    if m: return m
    m = bpy.data.materials.new(M_LAUZE); m.use_nodes = True
    t = m.node_tree; N, L = t.nodes, t.links
    for x in list(N): N.remove(x)
    def n(kind, x, y, **k):
        o = N.new(kind); o.location = (x, y)
        for a, b in k.items(): setattr(o, a, b)
        return o
    co = n("ShaderNodeTexCoord", -1400, 0)
    pierre = n("ShaderNodeTexNoise", -1100, 300); pierre.inputs["Scale"].default_value = 1.7; pierre.inputs["Detail"].default_value = 0
    plaque = n("ShaderNodeTexNoise", -1100, 0); plaque.inputs["Scale"].default_value = .55; plaque.inputs["Detail"].default_value = 6; plaque.inputs["Roughness"].default_value = .62
    grain = n("ShaderNodeTexNoise", -1100, -300); grain.inputs["Scale"].default_value = 11; grain.inputs["Detail"].default_value = 4
    fin = n("ShaderNodeTexNoise", -1100, -600); fin.inputs["Scale"].default_value = 85; fin.inputs["Detail"].default_value = 2
    L.new(co.outputs["UV"], pierre.inputs["Vector"])
    for x in (plaque, grain, fin): L.new(co.outputs["Object"], x.inputs["Vector"])
    gris = n("ShaderNodeValToRGB", -800, 300)
    e = gris.color_ramp.elements; e[0].position = .28; e[0].color = (.062, .060, .056, 1); e[1].position = .72; e[1].color = (.150, .142, .128, 1)
    c = gris.color_ramp.elements.new(.5); c.color = (.100, .097, .090, 1)
    L.new(pierre.outputs["Fac"], gris.inputs["Fac"])
    nuance = n("ShaderNodeMapRange", -800, -300); nuance.inputs["To Min"].default_value = .78; nuance.inputs["To Max"].default_value = 1.18
    L.new(grain.outputs["Fac"], nuance.inputs["Value"])
    base = n("ShaderNodeMixRGB", -500, 300, blend_type='MULTIPLY'); base.inputs["Fac"].default_value = 1
    L.new(gris.outputs["Color"], base.inputs["Color1"]); L.new(nuance.outputs["Result"], base.inputs["Color2"])
    dore = n("ShaderNodeMapRange", -800, 0, interpolation_type='SMOOTHSTEP'); dore.inputs["From Min"].default_value = .43; dore.inputs["From Max"].default_value = .60
    L.new(plaque.outputs["Fac"], dore.inputs["Value"])
    mouche = n("ShaderNodeTexNoise", -1100, -750); mouche.inputs["Scale"].default_value = 34; mouche.inputs["Detail"].default_value = 3
    L.new(co.outputs["Object"], mouche.inputs["Vector"])
    crible = n("ShaderNodeMapRange", -800, -600, interpolation_type='SMOOTHSTEP'); crible.inputs["From Min"].default_value = .50; crible.inputs["From Max"].default_value = .60
    L.new(mouche.outputs["Fac"], crible.inputs["Value"])
    masque = n("ShaderNodeMath", -500, -100, operation='MULTIPLY'); L.new(dore.outputs["Result"], masque.inputs[0]); L.new(crible.outputs["Result"], masque.inputs[1])
    geo = n("ShaderNodeNewGeometry", -1400, -500)
    expo = n("ShaderNodeVectorMath", -1100, -1150, operation='DOT_PRODUCT'); expo.inputs[1].default_value = (.45, -.89, 0)
    L.new(geo.outputs["Normal"], expo.inputs[0])
    soleil = n("ShaderNodeMapRange", -800, -1150); soleil.inputs["From Min"].default_value = -.6; soleil.inputs["From Max"].default_value = .7
    soleil.inputs["To Min"].default_value = .30; soleil.inputs["To Max"].default_value = .95
    L.new(expo.outputs["Value"], soleil.inputs["Value"])
    dose = n("ShaderNodeMath", -300, -100, operation='MULTIPLY'); L.new(masque.outputs["Value"], dose.inputs[0]); L.new(soleil.outputs["Result"], dose.inputs[1])
    lichen = n("ShaderNodeMixRGB", -100, 300); lichen.inputs["Color2"].default_value = (.42, .25, .028, 1)
    L.new(dose.outputs["Value"], lichen.inputs["Fac"]); L.new(base.outputs["Color"], lichen.inputs["Color1"])
    pale = n("ShaderNodeTexVoronoi", -1100, -900, feature='F1'); pale.inputs["Scale"].default_value = 4.2; L.new(co.outputs["Object"], pale.inputs["Vector"])
    tache = n("ShaderNodeMapRange", -800, -900, interpolation_type='SMOOTHSTEP'); tache.inputs["From Min"].default_value = .16; tache.inputs["From Max"].default_value = .06; tache.inputs["To Max"].default_value = .38
    L.new(pale.outputs["Distance"], tache.inputs["Value"])
    clair = n("ShaderNodeMixRGB", 150, 300); clair.inputs["Color2"].default_value = (.27, .27, .24, 1)
    L.new(tache.outputs["Result"], clair.inputs["Fac"]); L.new(lichen.outputs["Color"], clair.inputs["Color1"])
    relief = n("ShaderNodeBump", 150, -300); relief.inputs["Strength"].default_value = .35; relief.inputs["Distance"].default_value = .012
    somme = n("ShaderNodeMath", -100, -400, operation='ADD'); L.new(fin.outputs["Fac"], somme.inputs[0]); L.new(grain.outputs["Fac"], somme.inputs[1])
    L.new(somme.outputs["Value"], relief.inputs["Height"])
    b = n("ShaderNodeBsdfPrincipled", 450, 200); b.inputs["Roughness"].default_value = .94
    for cle in ("Specular IOR Level", "Specular"):
        if cle in b.inputs: b.inputs[cle].default_value = .18
    L.new(clair.outputs["Color"], b.inputs["Base Color"]); L.new(relief.outputs["Normal"], b.inputs["Normal"])
    s = n("ShaderNodeOutputMaterial", 750, 200); L.new(b.outputs["BSDF"], s.inputs["Surface"])
    return m


def v2(a, b): return (b[0] - a[0], b[1] - a[1])
def lg(d): return math.hypot(d[0], d[1])
def un(d): l = lg(d); return (d[0] / l, d[1] / l)
def dehors(d): return (d[1], -d[0])        # normale extérieure d'une arête parcourue en sens trigonométrique


class Maille:
    """Accumule des faces planes à sommets propres, avec matériau et coordonnées de texture en mètres."""
    def __init__(self, nom):
        self.nom, self.v, self.f, self.uv, self.m, self.mats = nom, [], [], [], [], []

    def face(self, pts, mat, uv=None, vers=None, loin=None):
        """vers : direction que la normale doit suivre ; loin : point dont la normale doit s'écarter."""
        pts = [Vector(p) for p in pts]
        if len(pts) < 3: return
        n = Vector((0, 0, 0))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-9: return
        n.normalize()
        if (vers is not None and n.dot(Vector(vers)) < 0) or (loin is not None and n.dot(sum(pts, Vector()) / len(pts) - Vector(loin)) < 0):
            pts.reverse(); n = -n
            if uv is not None: uv = list(reversed(uv))
        if uv is None:
            t = Vector((-n.y, n.x, 0))
            t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
            w = n.cross(t); e = ECHELLE.get(mat, .5)
            uv = [(p.dot(t) * e, p.dot(w) * e) for p in pts]
        if mat not in self.mats: self.mats.append(mat)
        k = len(self.v); self.v += [tuple(p) for p in pts]
        self.f.append(list(range(k, k + len(pts)))); self.uv += list(uv); self.m.append(self.mats.index(mat))

    def prisme(self, bas, haut, mat, fonds=True):
        """Solide entre deux polygones de même nombre de sommets (bas vu de dessus en sens trigonométrique)."""
        n = len(bas)
        c = sum((Vector(p) for p in list(bas) + list(haut)), Vector()) / (2 * n)
        for i in range(n):
            j = (i + 1) % n
            self.face([bas[i], bas[j], haut[j], haut[i]], mat, loin=c)
        if fonds:
            self.face(list(haut), mat, loin=c); self.face(list(reversed(bas)), mat, loin=c)

    def boite(self, o, e1, e2, z0, z1, mat):
        """Boîte de base o, o+e1, o+e1+e2, o+e2 (2D) entre z0 et z1 ; e1 puis e2 en sens trigonométrique."""
        b = [o, (o[0] + e1[0], o[1] + e1[1]), (o[0] + e1[0] + e2[0], o[1] + e1[1] + e2[1]), (o[0] + e2[0], o[1] + e2[1])]
        if e1[0] * e2[1] - e1[1] * e2[0] < 0: b.reverse()
        self.prisme([(x, y, z0) for x, y in b], [(x, y, z1) for x, y in b], mat)

    def objet(self, col):
        me = bpy.data.meshes.new(self.nom)
        me.from_pydata(self.v, [], self.f)
        for nom in self.mats:
            me.materials.append(bpy.data.materials.get(nom) or bpy.data.materials.new(nom))
        me.polygons.foreach_set("material_index", self.m)
        couche = me.uv_layers.new(name="UVMap")
        couche.data.foreach_set("uv", [c for uv in self.uv for c in uv])
        me.update()
        ob = bpy.data.objects.new(self.nom, me); col.objects.link(ob)
        ob["source"] = "Traverse/Construction/tour_boucle.py"
        return ob


# ───────────────────────────── Logis ─────────────────────────────
def repere(a, b):
    d = un(v2(a, b)); return d, dehors(d), lg(v2(a, b))


def mur(M, T, B, a, b, z0, z1, baies, ep=.5, rampe=None):
    """Parement extérieur d'un mur a→b percé de baies (u0, u1, h0, h1, genre). rampe : (z_egout, z_faite) pour un pignon."""
    d, n, L = repere(a, b)
    P = lambda u, z, s=0.0: (a[0] + d[0] * u + n[0] * s, a[1] + d[1] * u + n[1] * s, z)
    us = sorted({0.0, L} | {x for o in baies for x in o[:2]})
    zs = sorted({z0, z1} | {ZW + x for o in baies for x in o[2:4]} | ({rampe[0]} if rampe else set()))
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            u0, u1, za, zb = us[i], us[i + 1], zs[j], zs[j + 1]
            uc, zc = (u0 + u1) / 2, (za + zb) / 2 - ZW
            if any(o[0] < uc < o[1] and o[2] < zc < o[3] for o in baies): continue
            poly = [(u0, za), (u1, za), (u1, zb), (u0, zb)]
            if rampe and zb > rampe[0] + 1e-6:
                ze, zf = rampe
                for k, sgn in ((0.0, 1.0), (L, -1.0)):       # deux rampants
                    lim = lambda u: ze + (zf - ze) * (sgn * (u - k)) / (L / 2)
                    nv = []
                    for q in range(len(poly)):
                        p, r = poly[q], poly[(q + 1) % len(poly)]
                        ip, ir = p[1] <= lim(p[0]) + 1e-9, r[1] <= lim(r[0]) + 1e-9
                        if ip: nv.append(p)
                        if ip != ir:
                            fp, fr = p[1] - lim(p[0]), r[1] - lim(r[0]); t = fp / (fp - fr)
                            nv.append((p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t))
                    poly = nv
                    if len(poly) < 3: break
            if len(poly) >= 3: M.face([P(u, z) for u, z in poly], M_MOELLON)
    for o in baies:
        baie(M, T, B, P, *o)


def baie(M, T, B, P, u0, u1, h0, h1, genre):
    z0, z1 = ZW + h0, ZW + h1
    r = .24 if genre != "porte" else .20                      # profondeur du tableau
    for pts in ([P(u0, z0), P(u0, z1), P(u0, z1, -r), P(u0, z0, -r)], [P(u1, z1), P(u1, z0), P(u1, z0, -r), P(u1, z1, -r)],
                [P(u0, z1), P(u1, z1), P(u1, z1, -r), P(u0, z1, -r)], [P(u1, z0), P(u0, z0), P(u0, z0, -r), P(u1, z0, -r)]):
        M.face(pts, M_BLOND)
    c = .15 if genre == "porte" else .11                       # encadrement de granit, à peine saillant
    cadres = [(u0 - c, u0, z0 - (0 if genre == "porte" else c), z1 + c), (u1, u1 + c, z0 - (0 if genre == "porte" else c), z1 + c), (u0, u1, z1, z1 + c + .06)]
    if genre != "porte": cadres.append((u0, u1, z0 - c, z0))
    for ua, ub, za, zb in cadres:
        j = random.uniform(.008, .018)
        T.prisme([P(ua, za, j), P(ua, za, -.02), P(ub, za, -.02), P(ub, za, j)], [P(ua, zb, j), P(ua, zb, -.02), P(ub, zb, -.02), P(ub, zb, j)], M_BLOND)
    if genre == "porte":
        n = max(4, round((u1 - u0) / .19)); w = (u1 - u0) / n
        B.face([P(u0, z0, -r - .03), P(u1, z0, -r - .03), P(u1, z1, -r - .03), P(u0, z1, -r - .03)], M_NOIR)
        for i in range(n):                                     # planches jointives, légèrement désaffleurées
            s = -r + random.uniform(0, .012); g = .004
            ua, ub = u0 + i * w + g, u0 + (i + 1) * w - g
            B.prisme([P(ua, z0 + .02, s), P(ua, z0 + .02, s - .04), P(ub, z0 + .02, s - .04), P(ub, z0 + .02, s)],
                     [P(ua, z1 - .01, s), P(ua, z1 - .01, s - .04), P(ub, z1 - .01, s - .04), P(ub, z1 - .01, s)], M_CHENE)
        for zc in (z0 + .38, z1 - .42):                        # pentures
            B.prisme([P(u0 + .03, zc, -r + .02), P(u0 + .03, zc, -r), P(u1 - .25, zc, -r), P(u1 - .25, zc, -r + .02)],
                     [P(u0 + .03, zc + .07, -r + .02), P(u0 + .03, zc + .07, -r), P(u1 - .25, zc + .07, -r), P(u1 - .25, zc + .07, -r + .02)], M_FER)
        return
    s = -r + .08
    B.face([P(u0, z0, s - .10), P(u1, z0, s - .10), P(u1, z1, s - .10), P(u0, z1, s - .10)], M_NOIR)
    B.face([P(u0, z0, s - .02), P(u1, z0, s - .02), P(u1, z1, s - .02), P(u0, z1, s - .02)], M_VITRE)
    e = .045
    barres = [(u0, u0 + e, z0, z1), (u1 - e, u1, z0, z1), (u0, u1, z0, z0 + e), (u0, u1, z1 - e, z1)]
    if genre == "croisee":
        um, zm = (u0 + u1) / 2, z0 + (z1 - z0) * .62
        for ua, ub, za, zb in ((um - .06, um + .06, z0, z1), (u0, u1, zm - .06, zm + .06)):   # meneau et traverse de pierre
            T.prisme([P(ua, za, -.03), P(ua, za, -r), P(ub, za, -r), P(ub, za, -.03)], [P(ua, zb, -.03), P(ua, zb, -r), P(ub, zb, -r), P(ub, zb, -.03)], M_BLOND)
    else:
        barres.append(((u0 + u1) / 2 - .02, (u0 + u1) / 2 + .02, z0, z1))
    for ua, ub, za, zb in barres:
        B.prisme([P(ua, za, s), P(ua, za, s - .04), P(ub, za, s - .04), P(ub, za, s)], [P(ua, zb, s), P(ua, zb, s - .04), P(ub, zb, s - .04), P(ub, zb, s)], M_BOIS)


def chaine(T, c, da, db, z0, z1, longs=(.56, .32)):
    """Chaîne d'angle harpée : da et db partent de l'angle c le long des deux murs."""
    na, nb = dehors(da), (-dehors(db)[0], -dehors(db)[1])
    z, i = z0, 0
    while z < z1 - .05:
        h = min(random.uniform(.21, .35), z1 - z)
        la, lb = (longs if i % 2 == 0 else longs[::-1])
        la += random.uniform(-.10, .10); lb += random.uniform(-.08, .08); j = random.uniform(.003, .011)
        for d, n, l in ((da, na, la), (db, nb, lb)):
            o = (c[0] + n[0] * j - d[0] * j, c[1] + n[1] * j - d[1] * j)
            T.boite(o, (d[0] * (l + j), d[1] * (l + j)), (-n[0] * .05, -n[1] * .05), z + .005, z + h - .005, M_ROUX)
        z += h; i += 1


def ardoises(C, a, b, d, c, n, haut0=.27, haut1=.14):
    """Rangs d'ardoises épaisses entre l'égout a→b et le haut d→c (d au-dessus de a ; c = d pour une croupe)."""
    a, b, c, d = Vector(a), Vector(b), Vector(c), Vector(d); n = Vector(n).normalized()
    pente = ((d - a).length + (c - b).length) / 2
    v = 0.0
    while v < 1 - 1e-4:
        hh = haut0 + (haut1 - haut0) * v
        v1 = min(1.0, v + hh / pente)
        g0, d0 = a.lerp(d, v), b.lerp(c, v)
        g1, d1 = a.lerp(d, min(1, v1 + .35 * hh / pente)), b.lerp(c, min(1, v1 + .35 * hh / pente))
        L = (d0 - g0).length
        if L < .12: break
        x = -random.uniform(0, .2)
        while x < L - .03:
            w = random.uniform(.22, .40) * (1.20 - .45 * v)
            x0, x1 = max(0.0, x) / L, min(L, x + w - .006) / L
            x += w
            if x1 - x0 < .06 / L: continue
            ep = random.uniform(.022, .036); lev = ep + random.uniform(0, .008)
            bas = (a - d).normalized() * random.uniform(-.012, .018)
            p0, p1 = g0.lerp(d0, x0) + n * lev + bas, g0.lerp(d0, x1) + n * lev + bas
            q1, q0 = g1.lerp(d1, x1) + n * .004, g1.lerp(d1, x0) + n * .004
            du, dv = random.uniform(0, 7), random.uniform(0, 7); e = ECHELLE[M_LAUZE]
            lw, lh = (p1 - p0).length * e, (q0 - p0).length * e
            C.face([p0, p1, q1, q0], M_LAUZE, [(du, dv), (du + lw, dv), (du + lw, dv + lh), (du, dv + lh)], vers=n)
            C.face([p0 - n * ep, p1 - n * ep, p1, p0], M_LAUZE, [(du, dv), (du + lw, dv), (du + lw, dv + .01), (du, dv + .01)])
        v = v1


def souche(S, T, c, d, lx, ly, z0, z1, ressaut=None):
    """Souche de moellons, bandeau et couronnement de granit ; d = direction du grand côté."""
    n = (-d[1], d[0])
    def cadre(lx, ly, za, zb, M, mat):
        o = (c[0] - d[0] * lx / 2 - n[0] * ly / 2, c[1] - d[1] * lx / 2 - n[1] * ly / 2)
        M.boite(o, (d[0] * lx, d[1] * lx), (n[0] * ly, n[1] * ly), za, zb, mat)
    if ressaut:
        cadre(lx + .24, ly + .24, z0, ressaut, S, M_MOELLON); cadre(lx + .30, ly + .30, ressaut, ressaut + .09, T, M_TAILLE); z0 = ressaut + .09
    cadre(lx, ly, z0, z1 - .22, S, M_MOELLON)
    cadre(lx + .10, ly + .10, z1 - .22, z1 - .14, T, M_TAILLE)
    cadre(lx, ly, z1 - .14, z1 - .05, S, M_MOELLON)
    cadre(lx + .16, ly + .16, z1 - .05, z1 + .05, T, M_TAILLE)


def logis(col):
    random.seed(GRAINE); lauzes()
    M, T, B, C, S = (Maille("V40 • Logis • " + x) for x in ("murs de moellons", "granit taillé", "menuiseries", "couverture d’ardoise", "souches"))
    O, Sd, E1, E2, NE, N = LOGIS
    ze, zf = ZW + EGOUT, ZW + FAITE
    # pignon sud-ouest : croisée, jour de comble, petit jour
    mur(M, T, B, O, Sd, SOL_PIGNON, zf, [(3.70, 4.70, .95, 2.20, "croisee"), (3.30, 3.85, 4.40, 5.15, "jour"), (1.65, 2.10, .60, 1.15, "jour")], rampe=(ze, zf))
    # mur nord-ouest (084, 087, 089) : porte à l'angle ouest et quatre petits jours ; parcouru de N vers O
    Lno = lg(v2(N, O))
    mur(M, T, B, N, O, ZW - .4, ze, [(Lno - 1.65, Lno - .55, 0, 2.05, "porte")] + [(Lno - u - .23, Lno - u + .23, 1.20, 1.74, "jour") for u in (3.3, 5.2, 7.1, 9.0)])
    # mur sud-est (073, 077) : porte à l'angle sud ; les trois jours sont interprétés
    mur(M, T, B, Sd, E1, ZW - .4, ze, [(.60, 1.80, 0, 2.05, "porte")] + [(u - .23, u + .23, 1.20, 1.74, "jour") for u in (3.6, 5.5, 7.4)])
    mur(M, T, B, E1, E2, ZW - .4, ze, [(2.1, 2.6, 1.15, 1.75, "jour")])
    mur(M, T, B, E2, NE, ZW - .4, ze, [])
    mur(M, T, B, NE, N, ZW - .4, ze, [(1.2, 1.7, 1.15, 1.75, "jour")])
    # chaînes d'angle
    P = LOGIS
    for i, c in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]
        da, db = un(v2(c, b)), un(v2(c, a))                       # da suit l'arête suivante, db remonte la précédente
        bas = SOL_PIGNON if i in (0, 1) else ZW - .2
        chaine(T, c, da, db, bas, ze - .02, (.48, .28) if i in (0, 1) else (.38, .24))
    # couverture : deux versants gauches à faîtage de niveau, trois pans de croupe
    R1 = ((O[0] + Sd[0]) / 2, (O[1] + Sd[1]) / 2)
    deb = .17
    def egout(a, b, k=1.0):
        d, n, L = repere(a, b)
        return (a[0] + n[0] * deb, a[1] + n[1] * deb, ze - .24), (b[0] + n[0] * deb, b[1] + n[1] * deb, ze - .24)
    dg = un(v2(O, Sd)); rg = .33                                  # le versant s'arrête au revers du pignon
    R1i = (R1[0] + .8 * rg, R1[1] + .6 * rg, zf)
    r2 = (R2[0], R2[1], zf)
    def versant(a, b, c3, d3):
        A, Bb = egout(a, b); n = (Vector(Bb) - Vector(A)).cross(Vector(d3) - Vector(A))
        if n.z < 0: n = -n
        ardoises(C, A, Bb, d3, c3, n)
    # NO : égout de O vers N vu de l'extérieur → a = N, b = O pour garder la normale sortante
    (nN, nO) = egout(N, O); nO = (nO[0] + .8 * rg, nO[1] + .6 * rg, nO[2])
    n = (Vector(nO) - Vector(nN)).cross(Vector(r2) - Vector(nN)); n = n if n.z > 0 else -n
    ardoises(C, nN, nO, r2, R1i, n)
    (sS, sE) = egout(Sd, E1); sS = (sS[0] + .8 * rg, sS[1] + .6 * rg, sS[2])
    n = (Vector(sE) - Vector(sS)).cross(Vector(R1i) - Vector(sS)); n = n if n.z > 0 else -n
    ardoises(C, sS, sE, R1i, r2, n)
    for a, b in ((E1, E2), (E2, NE), (NE, N)):
        A, Bb = egout(a, b); n = (Vector(Bb) - Vector(A)).cross(Vector(r2) - Vector(A)); n = n if n.z > 0 else -n
        ardoises(C, A, Bb, r2, r2, n)
    # faîtage et arêtiers : ardoises à cheval
    def cheval(p, q, larg=.20):
        p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize()
        lat = Vector((-d.y, d.x, 0)).normalized(); x = 0.0
        while x < L:
            w = min(random.uniform(.30, .46), L - x); a, b = p + d * x + Vector((0, 0, .045)), p + d * (x + w + .03) + Vector((0, 0, .05))
            for sg in (1, -1):
                C.face([a, b, b + lat * sg * larg - Vector((0, 0, larg * 1.15)), a + lat * sg * larg - Vector((0, 0, larg * 1.15))], M_LAUZE, vers=(0, 0, 1))
            x += w
    cheval(R1i, r2)
    for c in (E1, E2, NE, N):
        d, n, L = repere(c, R2)
        cheval((c[0], c[1], ze - .1), r2, .16)
    # rampants du pignon : dalles de granit en retraite d'un rang, crossettes à l'égout
    d, n, L = repere(O, Sd)
    for k, sg in ((0.0, 1.0), (L, -1.0)):
        u = 0.0
        while u < L / 2 - .01:
            w = min(random.uniform(.42, .78), L / 2 - u); j = random.uniform(-.02, .02)
            ua, ub = k + sg * u, k + sg * (u + w - .012)
            za, zb = ze + (zf - ze) * u / (L / 2), ze + (zf - ze) * (u + w - .012) / (L / 2)
            Pq = lambda uu, zz, s: (O[0] + d[0] * uu + n[0] * s, O[1] + d[1] * uu + n[1] * s, zz)
            bas = [Pq(ua, za + .01 + j, .035), Pq(ub, zb + .01 + j, .035), Pq(ub, zb + .01 + j, -.36), Pq(ua, za + .01 + j, -.36)]
            haut = [(x, y, z + .10) for x, y, z in bas]
            if sg < 0: bas.reverse(); haut.reverse()
            T.prisme(bas, haut, M_COURONNE)
            u += w
        c = O if k == 0 else Sd                                   # crossette
        o = (c[0] + n[0] * .08 - sg * d[0] * .10, c[1] + n[1] * .08 - sg * d[1] * .10)
        T.boite(o, (sg * d[0] * .46, sg * d[1] * .46), (-n[0] * .54, -n[1] * .54), ze - .26, ze + .08, M_ROUX)
    # souches : sur le faîtage, et haute souche à l'angle nord
    ax = (.8, .6)
    souche(S, T, (R1[0] + ax[0] * 5.4, R1[1] + ax[1] * 5.4), ax, 1.00, .74, zf - 1.0, zf + .95)
    souche(S, T, (135.55, 41.30), un(v2(NE, N)), .60, .60, ZW - .2, ZW + 7.0, ressaut=ZW + 3.9)
    # outeaux de ventilation : deux par versant
    for (a, b, sgn) in ((N, O, 1), (Sd, E1, 1)):
        d2, n2, L2 = repere(a, b)
        for f in (.36, .62):
            base = Vector((a[0] + d2[0] * L2 * f - n2[0] * 1.55, a[1] + d2[1] * L2 * f - n2[1] * 1.55, ze + 2.45))
            t = Vector((d2[0], d2[1], 0)); nn = Vector((n2[0], n2[1], 0))
            p0, p1, p2 = base - t * .17, base + t * .17, base + Vector((0, 0, .17)) + nn * .02
            q = base - nn * .30 + Vector((0, 0, .44))
            C.face([p0, p2, q], M_LAUZE, vers=(0, 0, 1)); C.face([p2, p1, q], M_LAUZE, vers=(0, 0, 1)); B.face([p0, p1, p2], M_NOIR)
    return [x.objet(col) for x in (M, T, B, C, S)]


# ───────────────────────────── Parapet ─────────────────────────────
def parapet(col):
    random.seed(GRAINE + 1)
    W, K, T = Maille("V40 • Bastion • parapet à canonnières"), Maille("V40 • Bastion • couvertine en glacis"), Maille("V40 • Bastion • encadrements des canonnières")
    n_f = len(BASTION) - 1
    for i in range(n_f):
        a, b = BASTION[i], BASTION[i + 1]
        d, n, L = repere(a, b)
        # prolongement jusqu'à l'onglet aux angles saillants
        def onglet(j):
            if j <= 0 or j >= n_f: return 0.0
            d0, d1 = un(v2(BASTION[j - 1], BASTION[j])), un(v2(BASTION[j], BASTION[j + 1]))
            ang = math.acos(max(-1, min(1, d0[0] * d1[0] + d0[1] * d1[1])))
            return SAILLIE * math.tan(ang / 2)
        a0, a1 = -onglet(i), L + onglet(i + 1)
        P = lambda u, s, z: (a[0] + d[0] * u + n[0] * s, a[1] + d[1] * u + n[1] * s, z)
        si, se = SAILLIE - EPAISSEUR, SAILLIE
        def bloc(u0, u1, profil, mat=M_MUR, M=W):
            """profil : polygone (s, z) vu depuis le bout u0, sens horaire quand on regarde vers +u."""
            f0 = [P(u0, s, z) for s, z in profil]; f1 = [P(u1, s, z) for s, z in profil]
            c = sum((Vector(p) for p in f0 + f1), Vector()) / (2 * len(profil))
            for q in range(len(profil)):
                r = (q + 1) % len(profil)
                M.face([f0[q], f1[q], f1[r], f0[r]], mat, loin=c)
            M.face(f0, mat, loin=c); M.face(f1, mat, loin=c)
        zb, zt = ZW + .12, ZW + 1.00
        # assise basse continue (repose sur les corbeaux conservés) et tête en glacis
        bloc(a0, a1, [(si, ZW - .45), (si, zb), (se, zb), (se, ZW - .42)])
        bloc(a0, a1, [(si, zt), (si, ZW + H_INT), (se, ZW + H_EXT), (se, zt)])
        # canonnières dans des niches ouvertes côté ronde, piles pleines entre elles
        nb = max(1, round((L - 2.4) / 2.7)); pas = L / nb
        centres = [pas * (q + .5) for q in range(nb)]
        u = a0
        for cu in centres + [None]:
            fin = a1 if cu is None else cu - .45
            bloc(u, fin, [(si, zb), (si, zt), (se, zt), (se, zb)])
            if cu is None: break
            c0, c1, sn = cu - .45, cu + .45, se - .42            # niche : coque extérieure percée
            z0p, z1p, hw = ZW + .47, ZW + .81, .17
            bloc(c0, cu - hw, [(sn, zb), (sn, zt), (se, zt), (se, zb)]); bloc(cu + hw, c1, [(sn, zb), (sn, zt), (se, zt), (se, zb)])
            bloc(cu - hw, cu + hw, [(sn, zb), (sn, z0p), (se, z0p), (se, zb)]); bloc(cu - hw, cu + hw, [(sn, z1p), (sn, zt), (se, zt), (se, z1p)])
            for ua, ub, za, zc in ((cu - hw - .09, cu - hw, z0p - .08, z1p + .08), (cu + hw, cu + hw + .09, z0p - .08, z1p + .08),
                                   (cu - hw, cu + hw, z1p, z1p + .09), (cu - hw, cu + hw, z0p - .09, z0p)):
                j = random.uniform(.006, .016)
                bloc(ua, ub, [(se - .05, za), (se - .05, zc), (se + j, zc), (se + j, za)], M_TAILLE, T)
            u = c1
        # couvertine : dalles en glacis vers le chemin de ronde, de longueurs et d'affleurements inégaux
        u = a0
        while u < a1 - .01:
            w = min(random.uniform(.55, 1.15), a1 - u); j = random.uniform(-.018, .018); ep = random.uniform(.11, .15)
            bloc(u + .008, u + w - .008, [(si - .07, ZW + H_INT + j - .02), (si - .07, ZW + H_INT + j + ep), (se + .06, ZW + H_EXT + j + ep), (se + .06, ZW + H_EXT + j - .02)], M_COURONNE, K)
            u += w
    return [x.objet(col) for x in (W, K, T)]


# ───────────────────────────── Guérite ─────────────────────────────
def guerite(col):
    random.seed(GRAINE + 2); lauzes()
    G = Maille("V40 • Guérite de l’éperon")
    c = BASTION[2]                                               # angle de l'éperon
    dE, nE, _ = repere(BASTION[1], BASTION[2]); dN, nN, _ = repere(BASTION[2], BASTION[3])
    # sommet extérieur à l'onglet des deux faces, côté 2,30 m
    ang = math.acos(max(-1, min(1, dE[0] * dN[0] + dE[1] * dN[1])))
    k = SAILLIE / math.cos(ang / 2); bis = un((nE[0] + nN[0], nE[1] + nN[1]))
    A = (c[0] + bis[0] * k, c[1] + bis[1] * k)                    # angle extérieur
    c0 = 2.30
    ex, ey = (-dE[0], -dE[1]), dN                                # ex longe la face est vers le sud, ey la face nord vers l'ouest
    Q = lambda x, y, z: (A[0] + ex[0] * x + ey[0] * y, A[1] + ex[1] * x + ey[1] * y, z)
    z0, ze, zf = ZW - .40, ZW + 3.25, ZW + 4.35
    centre = Q(c0 / 2, c0 / 2, ZW + 1.6)
    face0 = G.face
    G.face = lambda pts, mat, uv=None, **k: face0(pts, mat, uv, loin=centre)
    # murs de pierre : faces nord (y… ) et est en plein, retours sud et ouest percés
    def pan(p, q, za, zb, mat=M_MOELLON):
        G.face([(p[0], p[1], za), (q[0], q[1], za), (q[0], q[1], zb), (p[0], p[1], zb)], mat)
    coins = [Q(0, 0, 0)[:2], Q(c0, 0, 0)[:2], Q(c0, c0, 0)[:2], Q(0, c0, 0)[:2]]   # A, sud-est, intérieur, nord-ouest
    # face est (A → sud) et face nord (nord-ouest → A), vues de l'extérieur
    pan(coins[1], coins[0], z0, ze); pan(coins[0], coins[3], z0, ze)
    # face sud : pierre avec un jour
    for xa, xb, za, zb in ((0, .85, z0, ze), (1.35, c0, z0, ze), (.85, 1.35, z0, ZW + 1.2), (.85, 1.35, ZW + 1.8, ze)):
        G.face([Q(c0, c0 - xa, za), Q(c0, c0 - xb, za), Q(c0, c0 - xb, zb), Q(c0, c0 - xa, zb)], M_MOELLON)
    G.face([Q(c0 - .2, c0 - .85, ZW + 1.2), Q(c0 - .2, c0 - 1.35, ZW + 1.2), Q(c0 - .2, c0 - 1.35, ZW + 1.8), Q(c0 - .2, c0 - .85, ZW + 1.8)], M_NOIR)
    # face ouest (088) : soubassement de pierre avec porte, étage et pignon à pan de bois
    zs = ZW + 1.95
    for xa, xb, za, zb in ((0, .45, z0, zs), (1.25, c0, z0, zs), (.45, 1.25, ZW + 1.82, zs)):
        G.face([Q(xb, c0, za), Q(xa, c0, za), Q(xa, c0, zb), Q(xb, c0, zb)], M_MOELLON)
    G.face([Q(1.25, c0 - .25, ZW), Q(.45, c0 - .25, ZW), Q(.45, c0 - .25, ZW + 1.82), Q(1.25, c0 - .25, ZW + 1.82)], M_NOIR)
    for pts in ([Q(.45, c0, ZW), Q(.45, c0 - .25, ZW), Q(.45, c0 - .25, ZW + 1.82), Q(.45, c0, ZW + 1.82)], [Q(1.25, c0 - .25, ZW), Q(1.25, c0, ZW), Q(1.25, c0, ZW + 1.82), Q(1.25, c0 - .25, ZW + 1.82)],
                [Q(.45, c0 - .25, ZW + 1.82), Q(1.25, c0 - .25, ZW + 1.82), Q(1.25, c0, ZW + 1.82), Q(.45, c0, ZW + 1.82)]):
        G.face(pts, M_TAILLE)
    xm = c0 / 2
    torchis = [Q(c0, c0 + .03, zs), Q(0, c0 + .03, zs), Q(0, c0 + .03, ze), Q(xm, c0 + .03, zf), Q(c0, c0 + .03, ze)]
    G.face(torchis, M_ENDUIT)
    def bois(xa, za, xb, zb, l=.11):
        p, q = Vector(Q(xa, c0 + .05, za)), Vector(Q(xb, c0 + .05, zb)); d = (q - p).normalized()
        up = Vector((0, 0, 1)); lat = d.cross(Vector((ey[0], ey[1], 0))).normalized() * l / 2; pr = Vector((ey[0], ey[1], 0)) * .03
        G.prisme([p - lat, p + lat, q + lat, q - lat], [p - lat + pr, p + lat + pr, q + lat + pr, q - lat + pr], M_BOIS)
    for x in (.06, .78, 1.52, c0 - .06): bois(x, zs, x, ze if x in (.06, c0 - .06) else ze + (zf - ze) * (1 - abs(x - xm) / xm))
    bois(0, zs + .06, c0, zs + .06, .14); bois(0, ze, c0, ze, .12); bois(0, ze, xm, zf, .12); bois(c0, ze, xm, zf, .12); bois(.78, zs + .75, 1.52, zs + .75, .09)
    G.face([Q(1.46, c0 + .045, zs + .13), Q(.84, c0 + .045, zs + .13), Q(.84, c0 + .045, zs + .70), Q(1.46, c0 + .045, zs + .70)], M_VITRE)
    G.face([Q(1.46, c0 + .035, zs + .13), Q(.84, c0 + .035, zs + .13), Q(.84, c0 + .035, zs + .70), Q(1.46, c0 + .035, zs + .70)], M_NOIR)
    # pignon est en pierre
    G.face([Q(0, 0, ze), Q(c0, 0, ze), Q(xm, 0, zf)][::-1], M_MOELLON)
    # couverture à deux versants, faîtage est-ouest
    C = Maille("V40 • Guérite • couverture")
    for sg, x0 in ((1, 0.0), (-1, c0)):
        a, b = Q(x0 - sg * .12, c0 + .16, ze - .12), Q(x0 - sg * .12, -.14, ze - .12)
        d, cc = Q(xm, c0 + .16, zf + .03), Q(xm, -.14, zf + .03)
        if sg < 0: a, b, d, cc = b, a, cc, d
        n = (Vector(b) - Vector(a)).cross(Vector(d) - Vector(a)); n = n if n.z > 0 else -n
        ardoises(C, a, b, d, cc, n, .26, .18)
    return [G.objet(col), C.objet(col)]


# ───────────────────────────── Ancien état ─────────────────────────────
def dans_bande(x, y):
    """Vrai dans l'emprise du parapet neuf : bande le long des quatre faces, entre les deux abouts."""
    for i in range(len(BASTION) - 1):
        a, b = BASTION[i], BASTION[i + 1]; d, n, L = repere(a, b)
        u = (x - a[0]) * d[0] + (y - a[1]) * d[1]; s = (x - a[0]) * n[0] + (y - a[1]) * n[1]
        if -.9 <= u <= L + .9 and SAILLIE - EPAISSEUR - .05 <= s <= SAILLIE + .30:
            if i == 0 and u < .0: continue
            if i == len(BASTION) - 2 and u > L: continue
            return True
    return False


def masquer(ob, test):
    """Retirer du rendu les îles de maillage dont le centre répond au test, par un modificateur Masque."""
    me = ob.data
    if me.library: return 0
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); mw = ob.matrix_world
    vu, pris = set(), []
    for v in bm.verts:
        if v.index in vu: continue
        pile, comp = [v], []; vu.add(v.index)
        while pile:
            a = pile.pop(); comp.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o.index not in vu: vu.add(o.index); pile.append(o)
        c = sum((mw @ a.co for a in comp), Vector()) / len(comp)
        if test(c): pris += [a.index for a in comp]
    bm.free()
    if not pris: return 0
    g = ob.vertex_groups.get(MASQUE) or ob.vertex_groups.new(name=MASQUE)
    g.add(pris, 1.0, 'REPLACE')
    m = ob.modifiers.get(MASQUE) or ob.modifiers.new(MASQUE, 'MASK')
    m.vertex_group = MASQUE; m.invert_vertex_group = True
    return len(pris)


def ancien_etat(scene):
    bilan = {}
    for ob in scene.objects:
        if ob.type != 'MESH': continue
        if ANCIENS in ob.name and not ob.name.startswith("V40"):
            ob.hide_render = ob.hide_viewport = True; bilan[ob.name] = "masqué"
        elif ob.name.startswith("V25 •") and any(x in ob.name for x in ("Courtines • blocage", "Couvre-murs", "Archères", "Moellons • parement extérieur", "Moellons • chemin de ronde")):
            k = masquer(ob, lambda c: c.z > 17.44 and dans_bande(c.x, c.y))
            if k: bilan[ob.name] = k
        elif ob.name == "Souches de cheminée • bourg":
            k = masquer(ob, lambda c: 124 < c.x < 140 and 29 < c.y < 42.5 and c.z > 20)
            if k: bilan[ob.name] = k
        elif ob.name == "Tours, échauguettes et clochetons":
            k = masquer(ob, lambda c: (141.2 < c.x < 145.0 and 42.6 < c.y < 46.2 and c.z > 17.6) or (134.9 < c.x < 136.5 and 40.7 < c.y < 42.3 and c.z > 22.0))
            if k: bilan[ob.name] = k
    return bilan


def retirer(scene=None):
    """Revenir à l'état V39 : ôter les ouvrages neufs, les masques et réafficher l'ancienne maison."""
    scene = scene or bpy.context.scene
    col = bpy.data.collections.get(COLLECTION)
    if col:
        for ob in list(col.objects): bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(col)
    for ob in scene.objects:
        if ob.type != 'MESH': continue
        m = ob.modifiers.get(MASQUE)
        if m: ob.modifiers.remove(m)
        g = ob.vertex_groups.get(MASQUE)
        if g: ob.vertex_groups.remove(g)
        if ANCIENS in ob.name: ob.hide_render = ob.hide_viewport = False


def construire(scene=None):
    scene = scene or bpy.context.scene
    col = bpy.data.collections.get(COLLECTION)
    if col:
        for ob in list(col.objects): bpy.data.objects.remove(ob, do_unlink=True)
    else:
        col = bpy.data.collections.new(COLLECTION); scene.collection.children.link(col)
    obs = logis(col) + parapet(col) + guerite(col)
    return obs, ancien_etat(scene)


if __name__ == "__main__":
    obs, bilan = construire()
    print("V40 • Tour Boucle :", len(obs), "objets,", sum(len(o.data.polygons) for o in obs), "faces")
    for k, v in bilan.items(): print("   ", k, v)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        bpy.ops.wm.save_as_mainfile(filepath=args[0], compress=True)
        print("enregistré", args[0])
