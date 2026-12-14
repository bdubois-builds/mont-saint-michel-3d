"""Porte et logis des Fanils : compléments d'après photos (deuxième vague). Appelé par rue.py (clé "modules" de rue-fanils.json).

Photos consultées (aucun pixel reporté, voir RAPPORT.md) : la porte réelle est un corps de garde bas couvert de dalles,
percé d'une porte charretière à arc surbaissé, placé devant le logis ; la voie traverse ensuite une courette puis passe
SOUS le logis par une arcade à trois arcs en plein cintre, visible sur les deux façades.

1. corps_de_garde : murs, toit de dalles, arc, meurtrières et vantaux, élevés sur la trace des murets de la maquette.
   Le petit volume « 056 » qui occupe la place de sa moitié droite est masqué (jamais supprimé) et journalisé.
2. passage : arcades de granit aux deux bouches du passage du logis, tympans et berceau qui ramènent le tunnel
   rectangulaire de la maquette à sa section cintrée ; lanterne suspendue sous l'arc de la cour.
3. logis : variante claire des moellons de « 107   Maison » (changement de matériau journalisé), chaînes d'angle,
   bandeaux, encadrements harpés des baies, drapeau.

Tout se cale par lancers de rayons sur la maquette. Rien n'est supprimé.
"""
import bpy, bmesh, os, math, json
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))
HAUT = Vector((0, 0, 1))


# ---------------------------------------------------------------- outils de maillage
def newell(pts):
    n = Vector((0, 0, 0))
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    return n


class Chantier:
    """Maillage en cours. Les UV sont en mètres divisés par le motif du matériau (comme rue.Peau)."""

    def __init__(self, rue):
        self.rue = rue; self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def face(self, pts, m, vers=None):
        pts = [Vector(p) for p in pts]; n = newell(pts)
        if n.length < 1e-9:
            return
        if vers is not None and n.dot(vers) < 0:
            pts.reverse(); n = -n
        n.normalize()
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return
        if m not in self.mats:
            self.mats.append(m)
        f.material_index = self.mats.index(m)
        mx, mz = self.rue.motif(m, (1., 1.))
        if abs(n.z) > .6:
            for lp in f.loops:
                lp[self.uv].uv = (lp.vert.co.x / mx, lp.vert.co.y / mz)
        else:
            h = Vector((-n.y, n.x, 0)).normalized()
            for lp in f.loops:
                lp[self.uv].uv = (lp.vert.co.dot(h) / mx, lp.vert.co.z / mz)

    def pave(self, c8, m, sauf=""):
        """Huit coins : le bas (0 à 3) puis le haut (4 à 7) dans le même sens. Faces b, h, 0, 1, 2, 3."""
        c8 = [Vector(p) for p in c8]; ctr = sum(c8, Vector()) / 8
        for nom, q in (("b", (0, 1, 2, 3)), ("h", (4, 5, 6, 7)), ("0", (0, 1, 5, 4)), ("1", (1, 2, 6, 5)), ("2", (2, 3, 7, 6)), ("3", (3, 0, 4, 7))):
            if nom in sauf:
                continue
            pts = [c8[k] for k in q]
            self.face(pts, m, sum(pts, Vector()) / 4 - ctr)

    def tube(self, a, b, r, m, n=8):
        d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
        ra = [a + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
        rb = [p + (b - a) for p in ra]
        for k in range(n):
            q = [ra[k], ra[(k + 1) % n], rb[(k + 1) % n], rb[k]]
            self.face(q, m, sum(q, Vector()) / 4 - (a + b) / 2)
        self.face(ra, m, a - b); self.face(rb, m, b - a)

    def triangles(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    def objet(self, nom, coll, source):
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = source
        return ob


class Mur:
    """Repère d'un parement : u le long du mur, z absolu, d en profondeur derrière le nu (négatif : en saillie)."""

    def __init__(self, o, u, n):
        self.o = Vector((o.x, o.y, 0)); self.u = Vector((u.x, u.y, 0)).normalized(); self.n = Vector((n.x, n.y, 0)).normalized()

    def P(self, u, z, d=0.):
        p = self.o + self.u * u - self.n * d
        return Vector((p.x, p.y, z))


def panneau(ch, M, u0, u1, z0, z1, m, trous=(), fond=None, tableau=None, d=0.):
    """Rectangle de mur percé de trous rectangulaires (ua, ub, za, zb, profondeur) traités en niches."""
    us = sorted({u0, u1} | {v for t in trous for v in t[:2] if u0 < v < u1}); zs = sorted({z0, z1} | {v for t in trous for v in t[2:4] if z0 < v < z1})
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            cu, cz = (us[i] + us[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(t[0] < cu < t[1] and t[2] < cz < t[3] for t in trous):
                continue
            ch.face([M.P(us[i], zs[j], d), M.P(us[i + 1], zs[j], d), M.P(us[i + 1], zs[j + 1], d), M.P(us[i], zs[j + 1], d)], m, M.n)
    for ta, tb, tza, tzb, prof in trous:
        ch.face([M.P(ta, tza, d + prof), M.P(tb, tza, d + prof), M.P(tb, tzb, d + prof), M.P(ta, tzb, d + prof)], fond, M.n)
        ch.face([M.P(ta, tza, d), M.P(tb, tza, d), M.P(tb, tza, d + prof), M.P(ta, tza, d + prof)], tableau, HAUT)
        ch.face([M.P(ta, tzb, d), M.P(tb, tzb, d), M.P(tb, tzb, d + prof), M.P(ta, tzb, d + prof)], tableau, -HAUT)
        ch.face([M.P(ta, tza, d), M.P(ta, tzb, d), M.P(ta, tzb, d + prof), M.P(ta, tza, d + prof)], tableau, M.u)
        ch.face([M.P(tb, tza, d), M.P(tb, tzb, d), M.P(tb, tzb, d + prof), M.P(tb, tza, d + prof)], tableau, -M.u)


def bloc(ch, M, u0, u1, z0, z1, d0, d1, m, sauf="", dos=False):
    """Pavé dans le repère d'un mur, de la profondeur d0 à d1 (d0 < d1, d0 côté rue). Le dos, contre le mur, n'est maillé que sur demande."""
    sauf = sauf if dos else sauf + "2"
    c = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    q = [M.P(u, z0, d0) for u in (u0, u1)] + [M.P(u, z0, d1) for u in (u1, u0)] + [M.P(u, z1, d0) for u in (u0, u1)] + [M.P(u, z1, d1) for u in (u1, u0)]
    ch.pave(q, m, sauf)


def arc(c, zn, demi, fleche, n, plus=0.):
    """Points (u, z) d'un arc surbaissé (ou plein cintre si fleche = demi), de la naissance u = c − demi à u = c + demi."""
    r = (demi * demi + fleche * fleche) / (2 * fleche); zc = zn + fleche - r; a = math.asin(min(1., demi / r))
    return [(c + (r + plus) * math.sin(-a + 2 * a * k / n), zc + (r + plus) * math.cos(-a + 2 * a * k / n)) for k in range(n + 1)]


def tympan(ch, M, pts, z_haut, m, d=0.):
    """Mur plein entre un arc et une ligne haute."""
    for (ua, za), (ub, zb) in zip(pts, pts[1:]):
        ch.face([M.P(ua, za, d), M.P(ub, zb, d), M.P(ub, max(z_haut, zb), d), M.P(ua, max(z_haut, za), d)], m, M.n)


def claveaux(ch, M, spec, n, large, saillie, mats, d=0.):
    """Archivolte : claveaux alternés en légère saillie, avec leur chant extérieur."""
    c, zn, demi, fleche = spec; pi = arc(c, zn, demi, fleche, n); pe = arc(c, zn, demi, fleche, n, large)
    for k in range(n):
        m = mats[k % len(mats)] if k != n // 2 else mats[0]
        ch.face([M.P(*pi[k], d - saillie), M.P(*pi[k + 1], d - saillie), M.P(*pe[k + 1], d - saillie), M.P(*pe[k], d - saillie)], m, M.n)
        ch.face([M.P(*pe[k], d - saillie), M.P(*pe[k + 1], d - saillie), M.P(*pe[k + 1], d), M.P(*pe[k], d)], m, HAUT)
    for k in (0, n):                                                         # dessous des sommiers
        ch.face([M.P(*pi[k], d - saillie), M.P(*pe[k], d - saillie), M.P(*pe[k], d), M.P(*pi[k], d)], mats[0], -HAUT)


def berceau(ch, M, spec, n, d0, d1, m, dz=0.):
    """Intrados d'un arc ou berceau entre deux profondeurs ; dz relève la voûte à la profondeur d1."""
    c, zn, demi, fleche = spec; pts = arc(c, zn, demi, fleche, n); bas = M.P(c, zn - 1., (d0 + d1) / 2)
    for (ua, za), (ub, zb) in zip(pts, pts[1:]):
        q = [M.P(ua, za, d0), M.P(ub, zb, d0), M.P(ub, zb + dz, d1), M.P(ua, za + dz, d1)]
        ch.face(q, m, bas - sum(q, Vector()) / 4)


def harpe(ch, M, u, z0, z1, cote, m, long_=.52, court=.30, assise=.34, saillie=.03, d=0.):
    """Chaîne ou jambage harpé : plaques de pierre de taille alternées, posées sur le nu du mur. cote = +1 : vers les u croissants."""
    k = 0; z = z0
    while z < z1 - .05:
        h = min(assise, z1 - z); l = long_ if k % 2 == 0 else court
        ua, ub = (u, u + l) if cote > 0 else (u - l, u)
        bloc(ch, M, ua, ub, z + .008, z + h - .008, d - saillie, d, m, sauf="b" if k else "")
        z += h; k += 1


# ---------------------------------------------------------------- matériaux
def mat_simple(nom, couleur, metal=0., rug=.6):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = couleur
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rug; m.diffuse_color = couleur
    return m


def premier(*noms):
    for n in noms:
        m = bpy.data.materials.get(n)
        if m:
            return m
    return None


def palette(rue, tons):
    P = {}
    P["moellon"] = rue.variante("Village  •  Moellons de granit", "Fanils • moellons blonds du corps de garde", tons["moellons"], tons.get("part_moellons", .45))
    P["taille"] = [rue.variante("Village  •  Pierre taillée", f"Fanils • granit de taille {i}", t, tons.get("part_taille", .55)) for i, t in enumerate(tons["taille"])]
    base_dalle = "Estran • Dalles de couverture • Saint-Aubert" if bpy.data.materials.get("Estran • Dalles de couverture • Saint-Aubert") else "Village  •  Pierre taillée"
    P["dalle"] = rue.variante(base_dalle, "Fanils • dalles de couverture", tons["dalles"], tons.get("part_dalles", .35))
    P["dalles"] = [P["dalle"], rue.variante(base_dalle, "Fanils • dalles de couverture claires", tons.get("dalles_claires", tons["dalles"]), tons.get("part_dalles", .35))]
    P["fond"] = premier("Fond sombre • abat-sons et meurtrières") or mat_simple("Fanils • fond sombre", (.012, .011, .01, 1.), 0., .9)
    P["bois"] = rue.variante("Village  •  Bois ancien", "Fanils • chêne des vantaux", tons["bois"], tons.get("part_bois", .6))
    P["fer"] = premier("L’atelier • fer") or mat_simple("Fanils • fer", (.02, .02, .022, 1.), .85, .55)
    P["voute"] = rue.variante("Village  •  Moellons et joints de sable", "Fanils • voûte du passage", tons["voute"], tons.get("part_voute", .4))
    return P


def enduit_clair(rue, base, nom, ton, part, z0, fondu, relief):
    """Variante d'un matériau de moellons : teinte claire au-dessus de z0 (soubassement laissé en pierre), relief adouci."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = rue.variante(base, nom, ton, part); arbre = m.node_tree
    mix = next((n for n in arbre.nodes if n.type == "MIX_RGB" and n.label == "Teinte d’après photo"), None)
    if mix:
        geo = arbre.nodes.new("ShaderNodeNewGeometry"); sep = arbre.nodes.new("ShaderNodeSeparateXYZ")
        mr = arbre.nodes.new("ShaderNodeMapRange"); mr.clamp = True; mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = z0 - fondu / 2; mr.inputs["From Max"].default_value = z0 + fondu / 2
        mr.inputs["To Min"].default_value = 0.; mr.inputs["To Max"].default_value = part
        arbre.links.new(geo.outputs["Position"], sep.inputs[0]); arbre.links.new(sep.outputs["Z"], mr.inputs["Value"])
        arbre.links.new(mr.outputs["Result"], mix.inputs[0])
    for n in arbre.nodes:
        if n.type in ("BUMP", "NORMAL_MAP") and not n.inputs["Strength"].is_linked:
            n.inputs["Strength"].default_value *= relief
    return m


# ---------------------------------------------------------------- 1. corps de garde
def decale(W, N, off):
    """Polyligne décalée vers l'intérieur (onglets aux sommets)."""
    Q = [W[0] - N[0] * off]
    for i in range(1, len(W) - 1):
        a, b = N[i - 1], N[i]; Q.append(W[i] - (a + b) / (1 + a.dot(b)) * off)
    Q.append(W[-1] - N[-1] * off)
    return Q


def dans_polygone(x, y, poly):
    import numpy as np
    ins = np.zeros(x.shape, bool); n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if abs(y1 - y2) < 1e-9:
            continue
        ins ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return ins


def masquer_dans_emprise(noms, poly, zmax, journal, raison, zmin=-1e9):
    """Masque, par groupe de sommets et modificateur Masque inversé, ce qu'un objet fusionné a dans l'emprise. Rien n'est supprimé."""
    import numpy as np
    for nom in noms:
        ob = bpy.data.objects.get(nom)
        if not ob or ob.type != "MESH":
            journal.append(dict(ouvrage=raison, objet=nom, etat="objet introuvable")); continue
        me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
        mw = np.array(ob.matrix_world, dtype=np.float32); co = co @ mw[:3, :3].T + mw[:3, 3]
        idx = np.nonzero(dans_polygone(co[:, 0], co[:, 1], poly) & (co[:, 2] < zmax) & (co[:, 2] > zmin))[0].tolist()
        if idx:
            vg = ob.vertex_groups.get("Fanils • masqué") or ob.vertex_groups.new(name="Fanils • masqué")
            vg.add(idx, 1., "REPLACE")
            if not any(m.type == "MASK" and m.vertex_group == vg.name for m in ob.modifiers):
                m = ob.modifiers.new("Fanils • murets remplacés par le corps de garde", "MASK"); m.vertex_group = vg.name; m.invert_vertex_group = True
        journal.append(dict(ouvrage=raison, objet=nom, sommets_masques=len(idx), etat="masqués par modificateur, non supprimés" if idx else "rien dans l'emprise"))
    bpy.context.view_layer.update()                                       # les rayons suivants lisent l'état masqué


def versant(ch, a0, a1, b0, b1, mats, n=7, e=.05):
    """Versant de dalles : rangs en léger recouvrement, de l'égout (a0, a1) au faîte (b0, b1)."""
    nrm = (a1 - a0).cross(b0 - a0).normalized()
    if nrm.z < 0:
        nrm = -nrm
    aval = ((a0 + a1) - (b0 + b1)); aval.normalize()
    for q in range(n):
        f0, f1 = q / n, (q + 1) / n
        l0, l1, u0, u1 = a0.lerp(b0, f0), a1.lerp(b1, f0), a0.lerp(b0, f1), a1.lerp(b1, f1)
        ch.face([l0 + nrm * e, l1 + nrm * e, u1, u0], mats[q % len(mats)], HAUT)
        ch.face([l0, l1, l1 + nrm * e, l0 + nrm * e], mats[q % len(mats)], aval)


def corps_de_garde(scene, cfg, coll, rue, P, sonde):
    """Bâtiment bas en équerre : aile de la porte, en travers de la voie, et aile de la mer jusqu'au logis.
    La trace suit le nu extérieur des murets doubles de la maquette, qui dessinent son emprise."""
    c = cfg["corps_de_garde"]; axe = rue.charger_axe(os.path.join(ICI, cfg["axe"])); j = []
    p5, t = rue.station(axe, c["s_ref"]); t = Vector((t.x, t.y, 0)).normalized(); g = Vector((-t.y, t.x, 0))
    W = [Vector((x, y, 0)) for x, y in c["trace"]]                       # de la roche au saillant, puis le long de la mer jusqu'au logis
    dirs = [(W[i + 1] - W[i]).normalized() for i in range(len(W) - 1)]; N = [HAUT.cross(d) for d in dirs]
    if N[0].dot(t) > 0:
        N = [-n for n in N]
    D = c["profondeur"]; uc = (Vector((p5.x, p5.y, 0)) - W[0]).dot(g) / dirs[0].dot(g)
    X = W[0] + dirs[0] * uc                                              # la voie coupe ici le nu extérieur
    sol = sonde.sol(Vector((X.x, X.y, p5.z)) + t * c.get("recul_sol", 4.5))
    ze = sol + c["h_mur"]; zf = ze + D / 2 * math.tan(math.radians(c["pente"])); zb = c["base"]
    Qi = decale(W, N, D); Qf = decale(W, N, D / 2); Qe = decale(W, N, -c.get("corniche", .12))
    k = dirs[0].dot(t) / dirs[0].dot(g); Dt = D / abs(N[0].dot(t))       # biais de la voie sur le mur, longueur du passage
    w = c["porte"]["demi"]; wu = w / abs(dirs[0].dot(g)); zn = sol + c["porte"]["naissance"]; fl = c["porte"]["fleche"]; n = 11
    V = lambda p, z: Vector((p.x, p.y, z))
    Pl = lambda b, z, e: V(X + g * b + t * (b * k + e), z)                # repère de la voie dans le passage
    emprise = [(p.x, p.y) for p in (W + Qi[::-1])]
    masquer_dans_emprise(c.get("murets", []), emprise, ze, j, "murets de la maquette remplacés par les murs du corps de garde")
    ch = Chantier(rue)
    for i in range(len(W) - 1):
        L = (W[i + 1] - W[i]).length; M = Mur(W[i], dirs[i], N[i]); Li = (Qi[i + 1] - Qi[i]).length; Mi = Mur(Qi[i], dirs[i], -N[i])
        trous = []
        for e in c.get("meurtrieres", []):
            if e["seg"] == i:
                u = uc + e["u_porte"] if "u_porte" in e else e["u"]
                trous.append((u, u + e["l"], sol + e["z"], sol + e["z"] + e["h"], e.get("prof", .5)))
        if i == 0:
            sp = (uc, zn, wu, fl)
            panneau(ch, M, 0, uc - wu, zb, ze, P["moellon"], [x for x in trous if x[1] < uc - wu], P["fond"], P["taille"][1])
            panneau(ch, M, uc + wu, L, zb, ze, P["moellon"], [x for x in trous if x[0] > uc + wu], P["fond"], P["taille"][1])
            tympan(ch, M, arc(*sp, n), ze, P["moellon"])
            claveaux(ch, M, sp, n, c["porte"].get("claveau", .44), .04, P["taille"])
            for cote, u in ((-1, uc - wu), (1, uc + wu)):
                harpe(ch, M, u, sol - .15, zn, cote, P["taille"][0], .62, .36, .36, .04)
            # passage biais : piédroits et berceau surbaissé dans le repère de la voie
            for cote in (-1, 1):
                b = cote * w
                ch.face([Pl(b, zb, 0), Pl(b, zb, Dt), Pl(b, zn, Dt), Pl(b, zn, 0)], P["moellon"], -g * cote)
            pts = arc(0., zn, w, fl, n)
            for (ba, za), (bb, zb2) in zip(pts, pts[1:]):
                q = [Pl(ba, za, 0), Pl(bb, zb2, 0), Pl(bb, zb2, Dt), Pl(ba, za, Dt)]
                ch.face(q, P["voute"], Pl(0, zn - 1., Dt / 2) - sum(q, Vector()) / 4)
            uci = (X + t * Dt - Qi[0]).dot(dirs[0])
            panneau(ch, Mi, 0, uci - wu, zb, ze, P["moellon"]); panneau(ch, Mi, uci + wu, Li, zb, ze, P["moellon"])
            tympan(ch, Mi, arc(uci, zn, wu, fl, n), ze, P["moellon"]); claveaux(ch, Mi, (uci, zn, wu, fl), n, .38, .03, P["taille"])
            for cote, u in ((-1, uci - wu), (1, uci + wu)):
                harpe(ch, Mi, u, sol - .15, zn, cote, P["taille"][1], .55, .32, .36, .03)
            j.append(dict(ouvrage="porte charretière du corps de garde", pos=[round(X.x, 2), round(X.y, 2)], sol=round(sol, 2), largeur=round(2 * w, 2),
                          naissance=round(zn - sol, 2), clef=round(zn + fl - sol, 2), tirant_d_air_mini=round(zn - sol, 2), longueur=round(Dt, 2),
                          biais_degres=round(math.degrees(math.atan(k)), 1), etat="construit"))
        else:
            panneau(ch, M, 0, L, zb, ze, P["moellon"], trous, P["fond"], P["taille"][1])
            panneau(ch, Mi, 0, Li, zb, ze, P["moellon"])
            harpe(ch, M, 0, sol - 1.6, ze, 1, P["taille"][0], .8, .46, .36, .035)                         # chaîne d'angle du saillant
            harpe(ch, Mur(W[i - 1], dirs[i - 1], N[i - 1]), (W[i] - W[i - 1]).length, sol - 1.6, ze, -1, P["taille"][0], .46, .8, .36, .035)
        for x in trous:                                                   # linteau et appui des meurtrières
            bloc(ch, M, x[0] - .22, x[1] + .22, x[3], x[3] + .3, -.03, 0, P["taille"][0])
            bloc(ch, M, x[0] - .12, x[1] + .12, x[2] - .2, x[2], -.03, 0, P["taille"][1])
        # corniche de dalles, deux versants, faîtière
        e0, e1 = Qe[i], Qe[i + 1]; f0, f1 = Qf[i], Qf[i + 1]; i0, i1 = Qi[i], Qi[i + 1]
        ch.pave([V(W[i], ze), V(W[i + 1], ze), V(e1, ze), V(e0, ze), V(W[i], ze + .14), V(W[i + 1], ze + .14), V(e1, ze + .14), V(e0, ze + .14)], P["taille"][1])
        versant(ch, V(e0, ze + .14), V(e1, ze + .14), V(f0, zf), V(f1, zf), P["dalles"], c.get("rangs", 7))
        versant(ch, V(i0, ze + .14), V(i1, ze + .14), V(f0, zf), V(f1, zf), P["dalles"], c.get("rangs", 7))
        bloc(ch, Mur(f0, f1 - f0, N[i]), 0, (f1 - f0).length, zf - .05, zf + .11, -.15, .15, P["taille"][0], sauf="b", dos=True)
    for q, sens in ((0, -1), (len(W) - 1, 1)):                           # pignons noyés dans la roche et dans le logis
        ch.face([V(W[q], zb), V(Qi[q], zb), V(Qi[q], ze + .14), V(Qf[q], zf), V(W[q], ze + .14)], P["moellon"], dirs[0 if q == 0 else -1] * sens)
    ob = ch.objet("Porte des Fanils • corps de garde", coll, "restitution d’après la photo Commons de 2022 (O. Meister), une vue Tripadvisor non datée et la photo Commons de la grève")
    j.append(dict(ouvrage="corps de garde", trace=[[round(p.x, 2), round(p.y, 2)] for p in W], profondeur=D, egout=round(ze, 2), faite=round(zf, 2), sol=round(sol, 2),
                  triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    v = c.get("vantaux")
    if v:                                                                 # vantaux ouverts contre les piédroits, derrière l'arc
        ch = Chantier(rue); Lv, Hv, ep, jeu = v["largeur"], v["hauteur"], v.get("epaisseur", .06), v.get("jeu", .02)
        for cote in (-1, 1):
            Mv = Mur(X + g * (cote * w) + t * (cote * w * k + v.get("retrait", .7)), t, -g * cote); d0 = -(jeu + ep)
            bloc(ch, Mv, 0, Lv, sol + .06, sol + Hv, d0, d0 + ep, P["bois"])
            for q in range(6):
                u = .1 + q * (Lv - .2) / 5
                bloc(ch, Mv, u - .04, u + .04, sol + .1, sol + Hv - .04, d0 - .012, d0, P["bois"], sauf="b")
            for zz in (.42, Hv / 2, Hv - .42):
                bloc(ch, Mv, .02, Lv - .06, sol + zz - .035, sol + zz + .035, d0 - .02, d0 - .012, P["fer"])
        ob = ch.objet("Porte des Fanils • vantaux", coll, "un vantail de bois ouvert se voit sur la photo Commons de 2022 ; dessin interprété")
        j.append(dict(ouvrage="vantaux du corps de garde", largeur=Lv, hauteur=Hv, passage_libre=round(2 * w - 2 * (jeu + ep + .02), 2),
                      triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    return j


# ---------------------------------------------------------------- 2. passage sous le logis
def loft(ch, M, pts0, d0, pts1, d1, m, bas):
    for k in range(len(pts0) - 1):
        q = [M.P(*pts0[k], d0), M.P(*pts0[k + 1], d0), M.P(*pts1[k + 1], d1), M.P(*pts1[k], d1)]
        ch.face(q, m, bas - sum(q, Vector()) / 4)


def remplir_arc(ch, M, spec, n, z_bas, m, d):
    """Panneau plein de la forme d'une baie cintrée (fond sombre d'un arc aveugle)."""
    for (ua, za), (ub, zb) in zip(arc(*spec, n), arc(*spec, n)[1:]):
        ch.face([M.P(ua, z_bas, d), M.P(ub, z_bas, d), M.P(ub, zb, d), M.P(ua, za, d)], m, M.n)


def touche_baie(sonde, M, u, z):
    r = sonde.rayon(M.P(u, z, -1.6), -M.n, 2.4)
    return bool(r and r[2] and r[2].name.startswith(("Baies", "Vitrage")))


def arcade(ch, sonde, M, sol, plafond, w, c, P, enduit, nom, j):
    """Arcade à trois arcs sur une façade du logis : arc central sur la bouche du passage, arcs latéraux aveugles."""
    nais = c["naissance"]; fl = min(w, plafond - sol - nais - .12); sp = (0., sol + nais, w, fl); n = 14
    tympan(ch, M, arc(*sp, n), plafond + .35, enduit, d=.04)
    claveaux(ch, M, sp, n, c.get("claveau", .42), .05, P["taille"])
    clef = sol + nais + fl; lat = []
    wl, tr, nl = c["lateral"]["demi"], c["lateral"]["trumeau"], c["lateral"]["naissance"]
    zb = clef + c.get("bandeau", .5); demi = w + tr + 2 * wl + .45; pas = [-demi + .2 + q * .4 for q in range(int((2 * demi - .4) / .4) + 1)]
    genes = {cote: any(touche_baie(sonde, M, cote * (w + tr + wl) + du, sol + zz) for du in (-wl * .6, 0, wl * .6) for zz in (.9, 1.8, 2.6)) for cote in (-1, 1)}
    libres = [not any(touche_baie(sonde, M, u, zb + dz) for dz in (.02, .2)) for u in pas]            # relevés faits avant tout masquage
    for cote in (-1, 1):
        harpe(ch, M, cote * w, sol - .3, sol + nais, cote, P["taille"][0], tr, tr * .62, .36, .05)
        bloc(ch, M, min(cote * w, cote * (w + tr + .04)), max(cote * w, cote * (w + tr + .04)), sol + nais - .02, sol + nais + .2, -.075, 0, P["taille"][1])
        uc = cote * (w + tr + wl); etat = "arc aveugle"
        if genes[cote]:
            if not c.get("remplacer_baies"):
                lat.append("baie existante, arc non posé"); continue
            u0, u1 = uc - wl - .5, uc + wl + .5; poly = [tuple(M.P(u, 0, d).xy) for u, d in ((u0, -.9), (u1, -.9), (u1, .9), (u0, .9))]
            masquer_dans_emprise(c.get("baies", []), poly, sol + c.get("h_baie_masquee", 4.55), j, f"baie du rez-de-chaussée remplacée par un arc de l'arcade ({nom})", zmin=sol - .6)
            etat = "arc aveugle à la place d'une baie de la maquette"
        spl = (uc, sol + nl, wl, wl)
        remplir_arc(ch, M, spl, 9, sol - .3, P["fond"], -.02)
        claveaux(ch, M, spl, 9, .3, .035, P["taille"], d=-.02)
        harpe(ch, M, uc + cote * wl, sol - .3, sol + nl, cote, P["taille"][1], .42, .26, .36, .05)
        lat.append(etat)
    bande = []; q = 0
    while q < len(pas):                                                    # bandeau interrompu au droit des baies de l'étage
        if libres[q]:
            r = q
            while r + 1 < len(pas) and libres[r + 1]:
                r += 1
            ua, ub = pas[q] - .2, pas[r] + .2
            if ub - ua > .7:
                bloc(ch, M, ua, ub, zb, zb + .22, -.06, 0, P["taille"][0]); bande.append([round(ua, 2), round(ub, 2)])
            q = r + 1
        else:
            q += 1
    j.append(dict(ouvrage="arcade du logis", face=nom, sol=round(sol, 2), plafond_maquette=round(plafond - sol, 2), naissance=nais, clef=round(clef - sol, 2),
                  lateraux=lat, bandeau=bande, etat="construit"))
    return demi, clef + 1.1


def passage(scene, cfg, coll, rue, P, sonde, enduit, gabarits, reperes):
    c = cfg["passage"]; axe = rue.charger_axe(os.path.join(ICI, cfg["axe"])); j = []
    dg = sonde.dg; dedans = []; s = c["s_min"]
    while s <= c["s_max"]:
        p, _ = rue.station(axe, s); sol = sonde.sol(p)
        ok, loc, _, _, ob, _ = scene.ray_cast(dg, Vector((p.x, p.y, sol + 1.6)), HAUT, distance=12)
        if ok and ob.name.startswith(c["objet"]) and loc.z - sol < c.get("plafond_max", 9.):   # sous la voûte, pas sous l'égout
            dedans.append((s, p, sol, loc.z))
        s += .1
    if len(dedans) < 20:
        return [dict(ouvrage="passage du logis", etat="voûte introuvable")]
    (sA, pA, solA, plafA), (sB, pB, solB, plafB) = dedans[0], dedans[-1]
    t = pB - pA; t.z = 0; L = t.length; t.normalize(); g = Vector((-t.y, t.x, 0))
    pm = (pA + pB) / 2; zm = sonde.sol(pm) + 1.3; lat = []
    for d in (g, -g):
        r = sonde.rayon(Vector((pm.x, pm.y, zm)), d, 6.)
        lat.append((r[0] - Vector((pm.x, pm.y, zm))).length if r else 1.75)
    w = (lat[0] + lat[1]) / 2; cb = (lat[0] - lat[1]) / 2
    oA = Vector((pA.x, pA.y, 0)) + g * cb; oB = Vector((pB.x, pB.y, 0)) + g * cb
    ch = Chantier(rue)
    faces = []
    for nom, o, vers, sol, plaf in (("sud-est", oA, -t, solA, plafA), ("cour", oB, t, solB, plafB)):
        nf = vers.copy(); df = 0.; support = None
        for cote, hh in ((1, 4.4), (-1, 4.4), (1, 2.2), (-1, 2.2), (-1, 5.6), (1, 5.6)):      # un trumeau sans baie, de part et d'autre de la bouche
            r = sonde.rayon(Vector((o.x, o.y, sol + hh)) + vers * 4. + g * (cote * (w + 1.1)), -vers, 9.)
            if r and r[2] and r[2].name.startswith(c["objet"]) and abs(r[1].z) < .3:
                nf = Vector((r[1].x, r[1].y, 0)).normalized()
                if nf.dot(vers) < 0:
                    nf = -nf
                df = (Vector((r[0].x, r[0].y, 0)) - o).dot(nf) / vers.dot(nf); support = r[2].name; break
        of = o + vers * df; uf = HAUT.cross(nf)
        if uf.dot(g) < 0:
            uf = -uf
        M = Mur(of, uf, nf); wf = w / max(.5, abs(uf.dot(g)))
        demi, zh = arcade(ch, sonde, M, sol, plaf, wf, c, P, enduit, nom, j); j[-1]["support"] = support; j[-1]["demi_largeur"] = round(wf, 2)
        reperes[nom] = (M, sol, wf, demi, zh)
        faces.append((sol, plaf, df))
    # berceau qui suit la pente de la voie, sous le plafond plat de la maquette
    Mt = Mur(oA, g, -t); nA, nB = c["naissance"], c["naissance"]
    flA = min(w, plafA - solA - nA - .12); flB = min(w, plafB - solB - nB - .12)
    bas = Mt.P(0, (solA + solB) / 2, L / 2)
    loft(ch, Mt, arc(0, solA + nA, w, flA, 14), .02, arc(0, solB + nB, w, flB, 14), L - .02, premier("Enduit de chaux • voûtes") or P["voute"], bas)
    ob = ch.objet("Logis des Fanils • arcades et berceau du passage", coll, "restitution d’après le cliché ancien MAP APMH00015007, une vue Tripadvisor de la cour et la photo Commons de 2022")
    j.append(dict(ouvrage="berceau du passage", s=[round(sA, 1), round(sB, 1)], longueur=round(L, 2), largeur=round(2 * w, 2), decalage_axe=round(cb, 2),
                  tirant_d_air_mini=round(min(nA, nB), 2), clef=[round(nA + flA, 2), round(nB + flB, 2)],
                  triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    # lanterne suspendue sous la voûte, côté cour
    e = c.get("lanterne")
    if e:
        fiche = cfg["kit"][e["glb"]]; gab = rue.importer_gabarit(e["glb"], fiche, gabarits, [os.path.join(ICI, "kit")])
        d = L - e.get("retrait", 1.4); zc = solA + nA + flA + (solB + nB + flB - solA - nA - flA) * d / L
        q = Mt.P(0, zc - .03, d); rue.poser(coll, gab, e["glb"] + " • passage du logis", q, -t)
        zsol = solA + (solB - solA) * d / L
        j.append(dict(objet=e["glb"], pos=[round(v, 2) for v in q], sous_lanterne=round(zc - .03 - fiche["taille"] - zsol, 2), support="berceau du passage", etat="posé"))
    return j


# ---------------------------------------------------------------- 3. logis : enduit clair, chaînes, bandeaux, encadrements
def ilots(ob, marge=.2):
    """Regroupe les îlots d'un maillage de baies en fenêtres : liste de (points du groupe)."""
    me = ob.data; mw = ob.matrix_world; n = len(me.vertices); par = list(range(n))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges:
        x, y = f(e.vertices[0]), f(e.vertices[1])
        if x != y:
            par[x] = y
    co = [mw @ v.co for v in me.vertices]; comp = {}
    for i in range(n):
        comp.setdefault(f(i), []).append(i)
    B = []
    for vs in comp.values():
        lo = Vector([min(co[i][k] for i in vs) for k in range(3)]); hi = Vector([max(co[i][k] for i in vs) for k in range(3)])
        B.append((lo, hi, vs))
    m = len(B); pg = list(range(m))

    def fg(i):
        while pg[i] != i:
            pg[i] = pg[pg[i]]; i = pg[i]
        return i
    cases = {}
    for i, (lo, hi, _) in enumerate(B):
        for cx in range(int(math.floor((lo.x - marge) / 2)), int(math.floor((hi.x + marge) / 2)) + 1):
            for cy in range(int(math.floor((lo.y - marge) / 2)), int(math.floor((hi.y + marge) / 2)) + 1):
                cases.setdefault((cx, cy), []).append(i)
    for lst in cases.values():
        for a in range(len(lst)):
            for b in range(a + 1, len(lst)):
                i, k = lst[a], lst[b]
                if all(B[i][0][q] - marge <= B[k][1][q] and B[k][0][q] - marge <= B[i][1][q] for q in range(3)):
                    x, y = fg(i), fg(k)
                    if x != y:
                        pg[x] = y
    G = {}
    for i in range(m):
        G.setdefault(fg(i), []).extend(co[v] for v in B[i][2])
    return list(G.values())


def facades(ob, zmin_haut=3.):
    """Pans de mur verticaux d'un volume, regroupés par plan : normale, origine, étendue en u et en z."""
    me = ob.data; mw = ob.matrix_world; rot = mw.to_3x3(); F = []
    for p in me.polygons:
        n = rot @ p.normal
        if abs(n.z) > .12 or p.area < .05:
            continue
        n = Vector((n.x, n.y, 0)).normalized(); pts = [mw @ me.vertices[i].co for i in p.vertices]; d = pts[0].dot(n)
        for f in F:
            if f["n"].dot(n) > .995 and abs(f["d"] - d) < .08:
                f["pts"] += pts; break
        else:
            F.append(dict(n=n, d=d, pts=pts))
    out = []
    for f in F:
        u = HAUT.cross(f["n"]); us = [p.dot(u) for p in f["pts"]]; zs = [p.z for p in f["pts"]]
        if max(zs) - min(zs) < zmin_haut or max(us) - min(us) < 1.2:
            continue
        o = f["n"] * f["d"] + u * min(us); a, b = min(us), max(us)
        za = max(z for q, z in zip(us, zs) if q < a + .5); zb = max(z for q, z in zip(us, zs) if q > b - .5)
        out.append(dict(n=f["n"], u=u, o=o, L=b - a, z0=min(zs), z1=max(zs), zfin0=za, zfin1=zb, egout=min(za, zb), pignon=max(zs) - min(za, zb) > .8))
    return out


def logis(scene, cfg, coll, rue, P, enduits, reperes, sonde):
    c = cfg["logis"]; j = []; ob = bpy.data.objects.get(c["objet"])
    if not ob:
        return [dict(ouvrage="logis", etat="objet introuvable")]
    # -- matériaux : variante claire, journalisée
    if ob.data.users > 1:
        ob.data = ob.data.copy(); j.append(dict(ouvrage="logis", objet=ob.name, note="maillage partagé, copié avant le changement de matériau"))
    for i, m in enumerate(ob.data.materials):
        if m and m.name in enduits:
            j.append(dict(ouvrage="enduit clair du logis", objet=ob.name, materiau_origine=m.name, materiau_pose=enduits[m.name].name, etat="matériau remplacé dans la copie"))
            ob.data.materials[i] = enduits[m.name]
    F = []
    for f in facades(ob):
        if f["z1"] <= c.get("z_min_facade", 12.) or f["z0"] > c.get("z_pied_max", 5.):
            continue                                                       # lucarnes, souches et murs hauts : pas des façades
        m = f["o"] + f["u"] * (f["L"] / 2) + f["n"] * .3; r = sonde.rayon(Vector((m.x, m.y, min(f["z1"] - 1., max(f["z0"], 9.) + 4.))), f["n"], 7.)
        if r and r[2] and r[2].name == ob.name:
            continue                                                       # parois du passage et retours intérieurs
        f["interdits"] = []
        for nom, (M, sol, wf, demi, zh) in reperes.items():
            if abs(f["n"].dot(M.n)) > .98 and abs((M.o - f["o"]).dot(f["n"])) < .4:
                uc = (M.o - f["o"]).dot(f["u"]); f["interdits"].append((uc - demi - .1, uc + demi + .1, zh))
        F.append(f)
    ch = Chantier(rue); pierre = P["taille"]; nb = 0; zc = c.get("z_enduit", 9.2)
    # -- baies : encadrement harpé autour de chaque fenêtre existante
    bo = bpy.data.objects.get(c["baies"]); rects = {}
    for pts in (ilots(bo) if bo else []):
        ctr = sum(pts, Vector()) / len(pts); best = None
        for k, f in enumerate(F):
            dist = ctr.dot(f["n"]) - f["o"].dot(f["n"]); u = (ctr - f["o"]).dot(f["u"])
            if abs(dist) < .6 and -.2 < u < f["L"] + .2 and f["z0"] - .5 < ctr.z < f["z1"] + .5 and (best is None or abs(dist) < abs(best[1])):
                best = (k, dist)
        if best is None:
            continue
        f = F[best[0]]; us = [(p - f["o"]).dot(f["u"]) for p in pts]; zs = [p.z for p in pts]
        u0, u1, z0, z1 = min(us), max(us), min(zs), max(zs)
        if u1 - u0 < .5 or z1 - z0 < .7 or u1 - u0 > 3.2 or z1 - z0 > 4.5 or z1 > (f["z1"] if f["pignon"] else f["egout"]) + .15:
            continue                                                       # lucarnes, souches, portes larges : laissées telles quelles
        if any(a < u1 and u0 < b and z0 < zh for a, b, zh in f["interdits"]):
            continue                                                       # baies prises dans l'arcade
        rects.setdefault(best[0], []).append((u0, u1, z0, z1))
    for k, f in enumerate(F):
        M = Mur(f["o"], f["u"], f["n"])
        for u0, u1, z0, z1 in rects.get(k, []):
            if z0 < zc - .6:
                continue                                                   # baies du soubassement, sous l'enduit
            e = c.get("jeu", .02); s = c.get("saillie", .035); nh = c.get("harpes", 3); h3 = (z1 - z0) / nh
            bloc(ch, M, u0 - .34, u1 + .34, z1 + e, z1 + e + .3, -s, 0, pierre[0], sauf="h")             # linteau
            bloc(ch, M, u0 - .26, u1 + .26, z0 - .17, z0 - e, -s - .02, 0, pierre[1])                    # appui
            for cote, ub in ((-1, u0 - e), (1, u1 + e)):
                for q in range(nh):                                        # harpes : long, court, long
                    l = .32 if q % 2 == 0 else .19
                    ua, uc = (ub - l, ub) if cote < 0 else (ub, ub + l)
                    bloc(ch, M, ua, uc, z0 - e + q * h3 + .006, z0 - e + (q + 1) * h3 - .006, -s, 0, pierre[q % 2], sauf="b" if q else "")
            nb += 1
    j.append(dict(ouvrage="encadrements harpés", baies=nb, facades=len(F), etat="construit"))
    # -- bandeaux d'appui par niveau, corniche sous l'égout
    nbd = 0
    for k, f in enumerate(F):
        M = Mur(f["o"], f["u"], f["n"]); R = rects.get(k, []); niveaux = []
        for z0 in sorted(r[2] for r in R):
            if z0 > zc and (not niveaux or z0 - niveaux[-1] > 1.2):
                niveaux.append(z0)
        for z0 in niveaux:
            za, zb = z0 - .45, z0 - .25; u = 0.; debut = None
            while u < f["L"] - .01:
                ub = min(f["L"], u + .5)
                libre = not any(r[0] - .3 < ub and u < r[1] + .3 and r[2] - .2 < zb and za < r[3] + .35 for r in R) and not any(a < ub and u < b and za < zh for a, b, zh in f["interdits"])
                if libre and debut is None:
                    debut = u
                if debut is not None and (not libre or ub >= f["L"] - .01):
                    fin = ub if libre else u
                    if fin - debut > .4:
                        bloc(ch, M, debut, fin, za, zb, -.045, 0, pierre[k % 2], sauf="b"); nbd += 1
                    debut = None
                u = ub
        if c.get("corniche", True) and f["L"] > 2.5 and not f["pignon"]:
            bloc(ch, M, 0, f["L"], f["egout"] - .3, f["egout"] - .04, -.09, 0, pierre[0])
    j.append(dict(ouvrage="bandeaux d’appui et corniche", elements=nbd, etat="construit"))
    # -- chaînes d'angle aux arêtes saillantes
    nch = 0
    for a in range(len(F)):
        for b in range(len(F)):
            if a == b or abs(F[a]["n"].dot(F[b]["n"])) > .9:
                continue
            fa, fb = F[a], F[b]; fin_a = fa["o"] + fa["u"] * fa["L"]                # fin de a, début de b
            if (Vector((fin_a.x, fin_a.y, 0)) - Vector((fb["o"].x, fb["o"].y, 0))).length > .25 or fa["n"].dot(fb["u"]) > -.2:
                continue                                                   # arête rentrante ou murs disjoints
            if max(fa["L"], fb["L"]) < c.get("chaine_mur_min", 4.):
                continue
            z0 = max(fa["z0"], fb["z0"], c.get("z_chaine", 7.)); z1 = min(fa["zfin1"], fb["zfin0"]) - .32
            if z1 - z0 < 2.:
                continue
            harpe(ch, Mur(fa["o"], fa["u"], fa["n"]), fa["L"], z0, z1, -1, pierre[0], .66, .38, c.get("assise_chaine", .52), .04)
            harpe(ch, Mur(fb["o"], fb["u"], fb["n"]), 0, z0, z1, 1, pierre[0], .38, .66, c.get("assise_chaine", .52), .04)
            nch += 1
    obj = ch.objet("Logis des Fanils • encadrements, bandeaux et chaînes", coll, "observés sur les photos Commons (2022), restitués sur les baies de la maquette")
    j.append(dict(ouvrage="chaînes d’angle", aretes=nch, triangles=sum(len(p.vertices) - 2 for p in obj.data.polygons), etat="construit"))
    # -- drapeau à la façade sud-est
    d = c.get("drapeau"); rp = reperes.get("sud-est")
    if d and rp:
        M, sol = rp[0], rp[1]; ch = Chantier(rue); fer = P["fer"]; u = d["u"]; z = sol + d["h"]
        a = M.P(u, z, -.05); b = M.P(u, z + d["hampe"] * math.cos(math.radians(d["inclinaison"])), -.05 - d["hampe"] * math.sin(math.radians(d["inclinaison"])))
        ch.tube(a, b, .022, fer, 8); ch.tube(b, b + (b - a).normalized() * .06, .04, fer, 8)
        axe_h = (b - a).normalized(); L, H = d["longueur"], d["guindant"]; haut = b - axe_h * .08
        tons = [mat_simple("Fanils • drapeau bleu", rue.teinte(d["tons"][0]), 0., .8), mat_simple("Fanils • drapeau blanc", rue.teinte(d["tons"][1]), 0., .8),
                mat_simple("Fanils • drapeau rouge", rue.teinte(d["tons"][2]), 0., .8)]
        n = 9                                                               # étoffe tombante : le guindant suit la hampe, les plis pendent
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n
            def pt(fr, bas):
                p = haut - axe_h * (H * bas) ; chute = Vector((M.u.x, M.u.y, 0)) * (L * fr * .35) - HAUT * (L * fr * .94) - M.n * (.05 * math.sin(fr * 7.))
                return p + chute
            ch.face([pt(f0, 0), pt(f1, 0), pt(f1, 1), pt(f0, 1)], tons[min(2, k * 3 // n)])
        o2 = ch.objet("Logis des Fanils • drapeau", coll, "drapeau tricolore visible à la façade sur trois des photos consultées ; emplacement approché")
        j.append(dict(ouvrage="drapeau", pos=[round(v, 2) for v in a], triangles=sum(len(p.vertices) - 2 for p in o2.data.polygons), etat="construit"))
    return j


# ---------------------------------------------------------------- entrée du module
def construire(scene, cfg, coll, rue):
    c = cfg["fanils"]; c["axe"] = cfg["axe"]; c["kit"] = cfg.get("kit", {}); j = []
    sonde = rue.Sonde(scene); P = palette(rue, c["tons"])
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    e = c["logis"]["enduit"]
    enduits = {base: enduit_clair(rue, base, "Fanils • enduit clair • " + base.split("•")[-1].strip(), e["ton"], e["part"], e["z0"], e["fondu"], e["relief"]) for base in e["bases"]
               if bpy.data.materials.get(base)}
    # Objet de la première vague que les photos déplacent : les vantaux posés dans le passage du logis (voir corrections/).
    for nom in c.get("masquer_si_present", []):
        ob = bpy.data.objects.get(nom)
        if ob and not ob.hide_render:
            ob.hide_render = True; ob.hide_viewport = True
            j.append(dict(ouvrage="vantaux de la première vague", masque=nom, raison="les photos montrent une arcade ouverte sous le logis ; les vantaux sont reportés à la porte du corps de garde"))
    bpy.context.view_layer.update(); sonde = rue.Sonde(scene)
    reperes = {}
    j += corps_de_garde(scene, c, coll, rue, P, sonde)
    jp = passage(scene, c, coll, rue, P, sonde, next(iter(enduits.values()), P["moellon"]), gabarits, reperes)
    j += jp
    bpy.context.view_layer.update()
    j += logis(scene, c, coll, rue, P, enduits, reperes, rue.Sonde(scene))
    if c.get("collection_finale") and c["collection_finale"] not in bpy.data.collections:
        coll.name = c["collection_finale"]                                 # voir note_collection dans la configuration
    j.append(dict(collection=coll.name, objets=len(coll.objects), triangles_neufs=sum(len(p.vertices) - 2 for o in coll.objects if o.type == "MESH" for p in o.data.polygons)))
    return j
