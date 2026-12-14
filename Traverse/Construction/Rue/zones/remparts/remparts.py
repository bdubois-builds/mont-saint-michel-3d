"""Remparts : habillage des chemins de ronde d'après photos.

Module appelé par rue.py (clé "modules" de rue-remparts.json). Il ajoute, dans la collection de la zone :
  - le parement de moellons et les grandes baies en plein cintre du bâtiment qui borde le chemin de ronde de la Barbacane,
    et le mur de clôture qui le précède, posés devant les murs enduits de la maquette ;
  - les ferronneries du chemin des Remparts : lampadaires en crosse, main courante d'escalier, garde-corps à lisses ;
  - les objets du kit : lanternes en applique, goélands perchés sur les parapets, touffes de valériane au pied des murs.
Rien n'est supprimé ni masqué dans la maquette. Aucun pixel de photo n'est utilisé : les photos ont servi à observer.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

HAUT = Vector((0, 0, 1))


# ---------------------------------------------------------------- relevé des parapets
def relever_parapet(sonde, p, vers, sol, hmin=.45, hmax=1.75, portee=6., emax=1.3):
    """Parement intérieur, sommet et épaisseur d'un parapet vu depuis le chemin. None si c'est un mur haut ou une terrasse."""
    r = sonde.rayon(Vector((p.x, p.y, sol + .38)), vers, portee)
    if not r:
        return None
    q, nor, ob = r
    nh = Vector((nor.x, nor.y, 0))
    if nh.length < .45:
        return None                                   # marche, rocher ou glacis : pas un parement
    nh.normalize()
    if nh.dot(vers) > 0:
        nh = -nh
    dehors = -nh
    z0 = sol + hmax + .7
    r2 = sonde.rayon(Vector((q.x, q.y, z0)) + dehors * .09, -HAUT, hmax + .7)
    if not r2:
        return None
    top = r2[0].z
    if not (hmin <= top - sol <= hmax):
        return None
    e = None; haut = top
    for i in range(3, int(emax / .05) + 2):
        d = .05 * i
        r3 = sonde.rayon(Vector((q.x, q.y, z0 + 1.2)) + dehors * d, -HAUT, hmax + 4.)
        if r3 is None or r3[0].z < top - .2:
            e = d - .025; break
        if r3[0].z > top + .35:
            return None                               # le mur monte derrière : banquette au pied d'un mur, pas un parapet
        haut = max(haut, r3[0].z)
    if e is None or e < .18:
        return None
    return dict(q=Vector((q.x, q.y, 0)), dehors=dehors, top=top, e=e, ob=ob.name if ob else None, sol=sol)


# ---------------------------------------------------------------- maillage
class Chantier:
    def __init__(self):
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def mat(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)

    def face(self, pts, m, ech=1.):
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return
        f.material_index = self.mat(m); f.normal_update(); n = f.normal
        for lp in f.loops:
            c = lp.vert.co
            if abs(n.z) > .7: u, v = c.x, c.y
            elif abs(n.x) > abs(n.y): u, v = c.y, c.z
            else: u, v = c.x, c.z
            lp[self.uv].uv = (u / ech, v / ech)

    def hexa(self, bas, haut, m, ech=1.):
        """Prisme entre deux quadrilatères (4 points chacun, même sens)."""
        self.face(list(reversed(bas)), m, ech); self.face(haut, m, ech)
        for i in range(4):
            j = (i + 1) % 4
            self.face([bas[i], bas[j], haut[j], haut[i]], m, ech)

    def boite(self, o, ax, ay, az, m, ech=1.):
        """Boîte d'origine o et d'arêtes ax, ay, az (vecteurs)."""
        b = [o, o + ax, o + ax + ay, o + ay]
        self.hexa(b, [p + az for p in b], m, ech)

    def tube(self, pts, rayon, m, cotes=6, rayons=None):
        """Tube le long d'une polyligne (section constante ou effilée)."""
        N = len(pts); anneaux = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
            a = t.cross(HAUT)
            if a.length < 1e-3: a = t.cross(Vector((1, 0, 0)))
            a.normalize(); b = t.cross(a).normalized(); r = rayons[i] if rayons else rayon
            anneaux.append([self.bm.verts.new(p + (a * math.cos(2 * math.pi * k / cotes) + b * math.sin(2 * math.pi * k / cotes)) * r) for k in range(cotes)])
        i = self.mat(m)
        for A, B in zip(anneaux, anneaux[1:]):
            for k in range(cotes):
                try:
                    f = self.bm.faces.new([A[k], A[(k + 1) % cotes], B[(k + 1) % cotes], B[k]]); f.material_index = i; f.smooth = True
                except ValueError:
                    pass
        for A in (anneaux[0], anneaux[-1]):
            try:
                self.bm.faces.new(A).material_index = i
            except ValueError:
                pass

    def objet(self, nom, coll, source):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = source
        return ob


def tri(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- parements de moellons et baies en plein cintre
class Mur:
    """Repère d'une façade relevée : u le long du mur, z vertical, d en saillie vers le chemin."""

    def __init__(self, ch, a, n, rue):
        self.ch = ch; self.a = Vector((a.x, a.y, 0)); self.n = n; self.t = Vector((n.y, -n.x, 0)); self.rue = rue

    def P(self, u, z, d):
        p = self.a + self.t * u + self.n * d
        return Vector((p.x, p.y, z))

    def poly(self, pts, m, plan="f"):
        mx, mz = self.rue.motif(m, (1., 1.))
        try:
            f = self.ch.bm.faces.new([self.ch.bm.verts.new(self.P(*c)) for c in pts])
        except ValueError:
            return
        f.material_index = self.ch.mat(m)
        for lp, (u, z, d) in zip(f.loops, pts):
            lp[self.ch.uv].uv = ((u + d) / mx, z / mz) if plan == "f" else (u / mx, (z + d) / mz)

    def boite(self, m, u0, u1, z0, z1, d0, d1, zb=None, zh=None):
        """Boîte ; zb et zh donnent, si besoin, le bas et le haut à l'extrémité u1 (assise en pente)."""
        zb = z0 if zb is None else zb; zh = z1 if zh is None else zh
        A = [(u0, z0), (u1, zb), (u1, zh), (u0, z1)]
        self.poly([(u, z, d1) for u, z in A], m); self.poly([(u, z, d0) for u, z in reversed(A)], m)
        self.poly([(u0, z0, d0), (u0, z0, d1), (u0, z1, d1), (u0, z1, d0)], m); self.poly([(u1, zb, d1), (u1, zb, d0), (u1, zh, d0), (u1, zh, d1)], m)
        self.poly([(u0, z1, d1), (u1, zh, d1), (u1, zh, d0), (u0, z1, d0)], m, "h"); self.poly([(u0, z0, d0), (u1, zb, d0), (u1, zb, d1), (u0, z0, d1)], m, "h")


def parement(ch, rue, sonde, f, spec, M, rng):
    """Peau de moellons devant un mur relevé, percée de baies en plein cintre à encadrement de pierre de taille."""
    L = f["L"]; mur = Mur(ch, f["a"], f["n"], rue); e = spec.get("epaisseur", .24); ar = spec.get("arriere", 0.); N = 12
    sol = lambda u: sonde.sol(mur.P(u, f["sol"] + .6, e + .5), 1.6, 3.5)
    g0, g1 = sol(.3), sol(L - .3); zb = min(g0, g1) - .3
    if "hauteur" in spec: t0, t1 = g0 + spec["hauteur"], g1 + spec["hauteur"]
    else: t0 = t1 = f["haut"] + spec.get("rehausse", 0.)
    top = lambda u: t0 + (t1 - t0) * u / L
    trame = spec.get("trame", []); baies = []; ecartes = 0
    for i, typ in enumerate(trame):
        if typ == "plein": continue
        cell = L / len(trame); uc = cell * (i + .5); g = sol(uc)
        w = min(spec.get("largeur_" + typ, 2.5 if typ == "verriere" else 1.25), cell - .8); r = w / 2
        zs = g + (spec.get("appui", .85) if typ == "verriere" else .02); zp = g + (spec.get("naissance", 2.05) if typ == "verriere" else 1.85)
        zp = min(zp, top(uc) - r - spec.get("garde", .38))
        if zp < zs + .45 or w < .8:
            ecartes += 1; continue
        baies.append(dict(typ=typ, uc=uc, u0=uc - r, u1=uc + r, r=r, zs=zs, zp=zp))
    arc = lambda b, k, rr=None: (b["uc"] - (rr or b["r"]) * math.cos(math.pi * k / N), b["zp"] + (rr or b["r"]) * math.sin(math.pi * k / N))
    mo = M["moellons"]; u = 0.
    for b in baies:                                                   # parement : nu du mur autour des baies
        mur.poly([(u, zb, e), (b["u0"], zb, e), (b["u0"], top(b["u0"]), e), (u, top(u), e)], mo)
        mur.poly([(b["u0"], zb, e), (b["u1"], zb, e), (b["u1"], b["zs"], e), (b["u0"], b["zs"], e)], mo)
        for k in range(N):
            (ua, za), (ub, zb_) = arc(b, k), arc(b, k + 1)
            mur.poly([(ua, za, e), (ub, zb_, e), (ub, top(ub), e), (ua, top(ua), e)], mo)
            mur.poly([(ua, za, .02), (ub, zb_, .02), (ub, zb_, e), (ua, za, e)], M["pierre"][k % 2], "h")      # intrados
        for uu in (b["u0"], b["u1"]):                                 # tableaux
            mur.poly([(uu, b["zs"], .02), (uu, b["zs"], e), (uu, b["zp"], e), (uu, b["zp"], .02)], M["pierre"][0])
        mur.poly([(b["u0"], b["zs"], .02), (b["u1"], b["zs"], .02), (b["u1"], b["zs"], e), (b["u0"], b["zs"], e)], M["pierre"][1], "h")
        u = b["u1"]
    mur.poly([(u, zb, e), (L, zb, e), (L, top(L), e), (u, top(u), e)], mo)
    for uu, tt in ((0., t0), (L, t1)):                                # retours et dessus
        mur.poly([(uu, zb, -ar), (uu, zb, e), (uu, tt, e), (uu, tt, -ar)], mo)
    mur.poly([(0, t0, -ar), (L, t1, -ar), (L, t1, e), (0, t0, e)], mo, "h")
    if ar > 0: mur.poly([(0, zb, -ar), (L, zb, -ar), (L, t1, -ar), (0, t0, -ar)], mo)
    P0, P1 = M["pierre"]
    if spec.get("corniche"):
        mur.boite(P0, -.04, L + .04, t0 - .17, t0, 0., e + .1, t1 - .17, t1); mur.boite(P1, -.04, L + .04, t0 - .25, t0 - .17, 0., e + .045, t1 - .25, t1 - .17)
    if spec.get("chaperon"):                                          # dalles de couronnement du mur de clôture
        x = 0.
        while x < L - .05:
            l = min(rng.uniform(.7, 1.2), L - x); l = L - x if L - x - l < .35 else l
            dz = rng.uniform(-.006, .008)
            mur.boite(rng.choice(M["pierre"]), x + .006, x + l - .006, top(x) + dz - .01, top(x) + dz + .1, -ar - .045, e + .045, top(x + l) + dz - .01, top(x + l) + dz + .1); x += l
    for b in baies:                                                   # encadrements : claveaux, piédroits harpés, appui
        hv = .26 if b["typ"] == "verriere" else .2; d = e + .02
        for k in range(N):
            (ua, za), (ub, zb_) = arc(b, k), arc(b, k + 1); (uc_, zc), (ud, zd) = arc(b, k + 1, b["r"] + hv), arc(b, k, b["r"] + hv)
            mur.poly([(ua, za, d), (ub, zb_, d), (uc_, zc, d), (ud, zd, d)], M["pierre"][k % 2])
            mur.poly([(ud, zd, e - .01), (uc_, zc, e - .01), (uc_, zc, d), (ud, zd, d)], M["pierre"][k % 2], "h")
        z = b["zs"]; k = 0
        while z < b["zp"] - .02:
            h = min(.3, b["zp"] - z); w = .34 if k % 2 else .21
            mur.boite(M["pierre"][k % 2], b["u0"] - w, b["u0"], z + .004, z + h - .004, e - .01, d); mur.boite(M["pierre"][(k + 1) % 2], b["u1"], b["u1"] + w, z + .004, z + h - .004, e - .01, d)
            z += h; k += 1
        bo, fe, ve = M["bois"], M["acier"], M["verre"]
        fond = ve if b["typ"] == "verriere" else M["porte"]; df = .05
        mur.poly([(b["u0"], b["zs"], df), (b["u1"], b["zs"], df), (b["u1"], b["zp"], df), (b["u0"], b["zp"], df)], fond)
        mur.poly([arc(b, k) + (df,) for k in range(N + 1)], fond)
        if b["typ"] == "verriere":
            mur.boite(P1, b["u0"] - .1, b["u1"] + .1, b["zs"] - .17, b["zs"], e - .02, e + .07)
            w = b["u1"] - b["u0"]; d0, d1 = df, df + .055
            for uu in (b["u0"], b["u1"] - .075): mur.boite(bo, uu, uu + .075, b["zs"], b["zp"], d0, d1)
            mur.boite(bo, b["u0"], b["u1"], b["zs"], b["zs"] + .09, d0, d1 + .01); mur.boite(bo, b["u0"], b["u1"], b["zp"] - .04, b["zp"] + .04, d0, d1 + .01)
            for i in range(1, 6):
                um = b["u0"] + w * i / 6; l = .085 if i == 3 else .034
                mur.boite(bo, um - l / 2, um + l / 2, b["zs"] + .09, b["zp"] - .04, d0, d1 if i == 3 else d1 - .015)
            nh = max(2, round((b["zp"] - b["zs"]) / .37))
            for i in range(1, nh):
                zz = b["zs"] + .09 + (b["zp"] - .04 - b["zs"] - .09) * i / nh; mur.boite(bo, b["u0"] + .075, b["u1"] - .075, zz - .016, zz + .016, d0, d1 - .015)
            for k in range(N):                                        # cintre : bandeau, cercle intérieur, rayons
                for ri, re_ in ((b["r"] - .075, b["r"]), (b["r"] * .5 - .018, b["r"] * .5 + .018)):
                    (ua, za), (ub, zb_), (uc_, zc), (ud, zd) = arc(b, k, ri), arc(b, k + 1, ri), arc(b, k + 1, re_), arc(b, k, re_)
                    mur.poly([(ua, za, d1), (ub, zb_, d1), (uc_, zc, d1), (ud, zd, d1)], bo)
            for k in (2, 4, 6, 8, 10):
                an = math.pi * k / N; c, s_ = math.cos(an), math.sin(an); px, pz = s_ * .018, c * .018; r0 = 0. if k == 6 else b["r"] * .5
                A = (b["uc"] - c * r0, b["zp"] + s_ * r0); B = (b["uc"] - c * (b["r"] - .07), b["zp"] + s_ * (b["r"] - .07))
                mur.poly([(A[0] - px, A[1] - pz, d1), (B[0] - px, B[1] - pz, d1), (B[0] + px, B[1] + pz, d1), (A[0] + px, A[1] + pz, d1)], bo)
        else:
            for k in range(N):
                (ua, za), (ub, zb_), (uc_, zc), (ud, zd) = arc(b, k, b["r"] - .07), arc(b, k + 1, b["r"] - .07), arc(b, k + 1), arc(b, k)
                mur.poly([(ua, za, df + .03), (ub, zb_, df + .03), (uc_, zc, df + .03), (ud, zd, df + .03)], bo)
            for uu in (b["u0"], b["u1"] - .07): mur.boite(bo, uu, uu + .07, b["zs"], b["zp"], df, df + .03)
            w = b["u1"] - b["u0"]
            for i in range(1, 6): mur.boite(bo, b["u0"] + w * i / 6 - .006, b["u0"] + w * i / 6 + .006, b["zs"], b["zp"] + b["r"] * .7, df, df + .012)
            for zz in (b["zs"] + .35, b["zp"] - .15): mur.boite(fe, b["u0"] + .07, b["u1"] - .25, zz - .03, zz + .03, df, df + .022)
    return dict(longueur=round(L, 2), baies=[b["typ"] for b in baies], ecartees=ecartes, sol=[round(g0, 2), round(g1, 2)], haut=[round(t0, 2), round(t1, 2)])


# ---------------------------------------------------------------- ferronneries
def lisses(ch, P, spec, acier):
    """Garde-corps d'acier patiné : poteaux en fer plat, lisses horizontales en fer plat, main courante ronde."""
    H = spec.get("hauteur", 1.05); nb = spec.get("lisses", 5); pas = spec.get("entraxe", 1.25)
    s = [0.]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (Vector((b.x - a.x, b.y - a.y, 0))).length)
    L = s[-1]

    def a_l(x):
        i = 0
        while i < len(s) - 2 and s[i + 1] < x: i += 1
        f = (x - s[i]) / max(1e-6, s[i + 1] - s[i]); return P[i].lerp(P[i + 1], min(1., max(0., f)))
    n = max(1, round(L / pas)); xs = [L * i / n for i in range(n + 1)]
    fin = [a_l(L * i / (n * 4)) for i in range(n * 4 + 1)]   # polyligne fine pour suivre les courbes
    for x in xs:                                            # poteaux : fer plat 60 x 12, perpendiculaire à la file
        p = a_l(x); t = (a_l(min(L, x + .1)) - a_l(max(0, x - .1))); t.z = 0; t.normalize(); lat = Vector((-t.y, t.x, 0))
        ch.boite(p - t * .006 - lat * .03 - HAUT * .02, t * .012, lat * .06, HAUT * (H + .02), acier)
    for k in range(nb):                                     # lisses : fer plat 40 x 8 à plat contre les poteaux
        h = H * (.14 + .72 * k / max(1, nb - 1))
        for a, b in zip(fin, fin[1:]):
            t = b - a; th = Vector((t.x, t.y, 0)).normalized(); lat = Vector((-th.y, th.x, 0))
            ch.boite(a + HAUT * (h - .02) + lat * .03, t, lat * .008, HAUT * .04, acier)
    ch.tube([p + HAUT * H for p in fin], spec.get("main", .024), acier, 6)
    return dict(longueur=round(L, 2), poteaux=len(xs), lisses=nb)


def main_courante(ch, R, spec, acier):
    """Main courante d'escalier : tube sur potelets ; la pente est réglée entre les extrémités, pas marche à marche."""
    H = spec.get("hauteur", .92); z0, z1 = R[0].z, R[-1].z
    L = sum((Vector((b.x - a.x, b.y - a.y, 0))).length for a, b in zip(R, R[1:])); x = 0.; Q = [R[0].copy()]
    for a, b in zip(R, R[1:]):
        x += (Vector((b.x - a.x, b.y - a.y, 0))).length; Q.append(Vector((b.x, b.y, z0 + (z1 - z0) * x / max(L, 1e-6))))
    haut = [p + HAUT * H for p in Q]
    ch.tube([haut[0] - HAUT * .14] + haut + [haut[-1] - HAUT * .14], spec.get("rayon", .021), acier, 6)
    for p in Q[1:-1:max(1, (len(Q) - 2) // 3)]:
        ch.tube([p - HAUT * .05, p + HAUT * H], .013, acier, 5)
    return dict(longueur=round(L, 2), denivele=round(z1 - z0, 2))


def crosse(ch, pied, vers, spec, acier):
    """Lampadaire en crosse : fût effilé d'acier patiné terminé par une volute tournée vers le chemin."""
    H = spec.get("hauteur", 3.3); R = spec.get("volute", .3); r0 = spec.get("rayon", .036)
    v = Vector((vers.x, vers.y, 0)).normalized()
    pts = [pied + HAUT * (H - R) * i / 6 for i in range(7)]; ray = [r0 - .01 * i / 6 for i in range(7)]
    c = pied + HAUT * (H - R) + v * R; tours = spec.get("tours", 1.6); N = 34
    for i in range(1, N + 1):
        f = i / N; a = math.pi - f * tours * 2 * math.pi; r = R * (1 - .8 * f)
        pts.append(c + v * (math.cos(a) * r - (R - r) * 0.) + HAUT * math.sin(a) * r); ray.append((r0 - .01) * (1 - .5 * f))
    ch.tube(pts, r0, acier, 7, ray)
    ch.tube([pied, pied + HAUT * .5], r0 + .012, acier, 7)             # embase
    return dict(hauteur=H)


def metal_peint(rue, nom, ton, metal, rugosite):
    """Acier patiné ou galvanisé vu de près : teinte franche, peu de reflets (les fers de la maquette sont trop sombres ici)."""
    m = bpy.data.materials.get(nom)
    if not m:
        m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rue.teinte(ton); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rugosite
        m.diffuse_color = rue.teinte(ton)
    return m


def vitrage_sombre(rue, ton):
    """Vitrage vu de l'extérieur en plein jour : sombre et brillant, sans transparence (le mur d'origine reste derrière)."""
    m = bpy.data.materials.get("Remparts • vitrage sombre")
    if not m:
        m = bpy.data.materials.new("Remparts • vitrage sombre"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rue.teinte(ton); b.inputs["Roughness"].default_value = .07; m.diffuse_color = rue.teinte(ton)
    return m


# ---------------------------------------------------------------- assemblage
def construire(scene, cfg, coll, rue):
    base = os.path.dirname(os.path.abspath(__file__)); rng = random.Random(cfg.get("graine", 2024)); journal = []
    axes = {"remparts": rue.charger_axe(os.path.join(base, cfg["axe"]))}
    for nom, f in cfg.get("axes", {}).items():
        axes[nom] = rue.charger_axe(os.path.join(base, f))
    bpy.context.view_layer.update(); sonde = rue.Sonde(scene)
    tons = cfg.get("tons", {})
    M = dict(moellons=rue.variante("Village  •  Moellons et joints de sable", "Remparts • moellons roux", tons.get("moellons", "#8b7458"), tons.get("part_moellons", .3)),
             pierre=[rue.variante("Village  •  Pierre taillée", "Remparts • pierre de taille " + c, c, tons.get("part_pierre", .3)) for c in tons.get("pierre", ["#a89c86", "#8f8676"])],
             bois=rue.variante("Village  •  Bois ancien", "Remparts • menuiserie brune", tons.get("bois", "#56301f"), .72),
             porte=rue.variante("Village  •  Bois ancien", "Remparts • porte de chêne", tons.get("porte", "#7c4a2a"), .6),
             acier=metal_peint(rue, "Remparts • acier patiné", tons.get("acier", "#96583a"), .2, .62),
             galva=metal_peint(rue, "Remparts • acier galvanisé", tons.get("galva", "#b4b2aa"), .55, .45),
             verre=vitrage_sombre(rue, tons.get("vitrage", "#14120f")))

    def depart(e):
        p, t = rue.station(axes[e.get("axe", "remparts")], e["s"]); return p, rue.cote(t, e["cote"]), sonde.sol(p)

    # 1. Tous les relevés d'abord : chaque rayon lit la maquette d'origine.
    plans = []
    for e in cfg.get("parements", []):
        p, vers, sol = depart(e)
        plans.append((e, rue.relever_facade(sonde, p, vers, e.get("rdc", .3), tuple(e.get("limite", (6., 6.))))))
    rampes = []
    for e in cfg.get("mains_courantes", []):
        R = []; s = e["s0"]
        while s <= e["s1"] + 1e-6:
            p, vers, sol = depart(dict(e, s=s)); r = sonde.mur(Vector((p.x, p.y, sol + .5)), vers, 3.5)
            if r: q = r[0] + r[1] * e.get("ecart", .1); R.append(Vector((q.x, q.y, sol)))
            s += .5
        rampes.append((e, R))
    fers = [(e, [Vector((x, y, sonde.sol(Vector((x, y, e["z"])), 1.5, 3.5))) for x, y in e["points"]]) for e in cfg.get("garde_corps", [])]
    lampes = []
    for e in cfg.get("crosses", []):
        p, vers, sol = depart(e); lampes.append((e, sonde.mur(Vector((p.x, p.y, sol + .4)), vers, e.get("portee", 5.)), sol))
    poses = []
    for e in cfg.get("perches", []):                        # goéland posé sur un parapet, touffe au pied d'un mur
        p, vers, sol = depart(e)
        r = None if e.get("pied") else relever_parapet(sonde, p, vers, sol, e.get("hmin", .45), e.get("hmax", 1.9), e.get("portee", 6.), e.get("emax", 1.6))
        m = sonde.mur(Vector((p.x, p.y, sol + .22)), vers, e.get("portee", 6.)) if e.get("pied") else None
        poses.append((e, r, m, sol))

    # 2. Parements de moellons et baies cintrées
    for e, f in plans:
        if not f:
            journal.append(dict(parement=e["nom"], etat="mur introuvable")); continue
        ch = Chantier(); j = parement(ch, rue, sonde, f, e, M, rng)
        ob = ch.objet("Parement   ·   " + e["nom"], coll, "restitution d’après photos Panoramax 2024 : moellons et baies en plein cintre, rythme des baies interprété")
        journal.append(dict(parement=e["nom"], mur=f["objet"], egout=round(f["haut"], 2), a=[round(c, 2) for c in f["a"]], normale=[round(c, 3) for c in f["n"]], triangles=tri(ob), etat="construit", **j))

    # 3. Ferronneries
    for e, P in fers:
        ch = Chantier(); j = lisses(ch, P, e, M["acier"])
        ob = ch.objet("Garde-corps   ·   " + e["nom"], coll, "restitution d’après photos Panoramax 2024 : garde-corps d’acier patiné à lisses")
        journal.append(dict(garde_corps=e["nom"], sols=[round(p.z, 2) for p in P], triangles=tri(ob), etat="construit", **j))
    for e, R in rampes:
        if len(R) < 2:
            journal.append(dict(main_courante=e["nom"], etat="mur introuvable")); continue
        ch = Chantier(); j = main_courante(ch, R, e, M[e.get("metal", "galva")])
        ob = ch.objet("Main courante   ·   " + e["nom"], coll, "restitution d’après photos Panoramax 2024 : main courante d’escalier")
        journal.append(dict(main_courante=e["nom"], de=[round(c, 2) for c in R[0]], a=[round(c, 2) for c in R[-1]], triangles=tri(ob), etat="construit", **j))
    for i, (e, r, sol) in enumerate(lampes):
        if not r:
            journal.append(dict(crosse=e["s"], etat="parapet introuvable")); continue
        q, n, ob = r; pied = q + n * e.get("ecart", .1); pied.z = sol
        ch = Chantier(); crosse(ch, pied, n, e, M["acier"])
        o = ch.objet(f"Lampadaire en crosse   ·   {i:02d}", coll, "restitution d’après photos Panoramax 2024 : lampadaire en crosse du chemin de ronde")
        journal.append(dict(crosse=e["s"], pos=[round(c, 2) for c in pied], support=ob.name if ob else None, triangles=tri(o), etat="posé"))

    # 4. Objets du kit : appliques sur les parements neufs, goélands perchés, touffes au pied des murs
    bpy.context.view_layer.update(); sonde = rue.Sonde(scene)
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier"); kit = cfg.get("kit", {})
    for i, e in enumerate(cfg.get("appliques", [])):
        p, vers, sol = depart(e); r = sonde.mur(Vector((p.x, p.y, sol + e["h"])), vers, e.get("portee", 4.))
        if not r:
            journal.append(dict(applique=e["glb"], s=e["s"], etat="mur introuvable")); continue
        rue.poser(coll, rue.importer_gabarit(e["glb"], kit[e["glb"]], gabarits), f"{e['glb']} • applique {i:02d}", r[0], r[1])
        journal.append(dict(applique=e["glb"], s=e["s"], pos=[round(c, 2) for c in r[0]], support=r[2].name if r[2] else None, etat="posé"))
    for i, (e, r, m, sol) in enumerate(poses):
        if e.get("pied"):
            if not m:
                journal.append(dict(perche=e["glb"], s=e["s"], etat="mur introuvable")); continue
            q, n, ob = m; pos = q + n * e.get("ecart", .16); pos.z = sol + e.get("leve", 0.); sup = ob.name if ob else None
        else:
            if not r:
                journal.append(dict(perche=e["glb"], s=e["s"], etat="parapet introuvable")); continue
            pos = r["q"] + r["dehors"] * (r["e"] * e.get("travers", .5)); pos.z = r["top"] + e.get("leve", 0.); n = -r["dehors"]; sup = r["ob"]
        rue.poser(coll, rue.importer_gabarit(e["glb"], kit[e["glb"]], gabarits), f"{e['glb']} • {i:02d}", pos, n, e.get("angle", rng.uniform(-50, 50)))
        journal.append(dict(perche=e["glb"], s=e["s"], axe=e.get("axe", "remparts"), pos=[round(c, 2) for c in pos], support=sup, etat="posé"))
    return journal
