"""Abords de l'abbaye, du pied du Grand Degré à la terrasse de l'Ouest : mains courantes, descentes d'eau,
signalétique muette, barrières à corde, souches de cheminée et pose du mobilier.

Module de rue.py (clé "modules" de rue-abbaye.json) ; ses réglages sont dans la clé "abbaye" de la configuration.
Toutes les positions sont données en plan (x, y) dans le repère du projet, avec une altitude approchée : le sol et
les murs sont retrouvés par lancer de rayons sur la maquette. Les formes sont dessinées d'après les photos
consultées (Panoramax, Wikimedia Commons, photos de référence du projet) ; aucun pixel n'est reporté sur les
maillages. Rien n'est supprimé ; un éventuel masquage est consigné au journal.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

SOURCE = "restitution d’après photos (Panoramax, Wikimedia Commons, références du projet) ; cotes interprétées"
Z = Vector((0, 0, 1))


# ---------------------------------------------------------------- matériaux
def matiere(nom, hexa, rue, rugosite=.6, metal=0.):
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = rue.teinte(hexa); b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal; m.diffuse_color = c
    return m


def du_projet(rue, noms, nom_secours, hexa, rugosite=.7):
    for n in noms:
        m = bpy.data.materials.get(n)
        if m:
            return m
    return matiere(nom_secours, hexa, rue, rugosite)


class Palette:
    def __init__(self, rue, tons):
        t = tons or {}
        self.fer = matiere("Abbaye • fer noir des mains courantes", t.get("fer", "#1d1c1b"), rue, .55, .85)
        self.acier = matiere("Abbaye • acier patiné", t.get("acier", "#4a4541"), rue, .5, .8)
        self.fonte = matiere("Abbaye • fonte gris-vert des descentes", t.get("fonte", "#4c5953"), rue, .62, .6)
        self.corde = matiere("Abbaye • corde de chanvre", t.get("corde", "#a58f6a"), rue, .95)
        self.sangle = matiere("Abbaye • corde noire des barrières", t.get("sangle", "#151515"), rue, .9)
        self.plaque = matiere("Abbaye • signalétique sombre", t.get("plaque", "#1b2420"), rue, .45)
        self.vert = matiere("Abbaye • signalétique verte", t.get("vert", "#2f4a3c"), rue, .5)
        self.clair = matiere("Abbaye • signalétique claire", t.get("clair", "#dcd9cf"), rue, .6)
        self.bleu = matiere("Abbaye • signalétique bleue", t.get("bleu", "#27476b"), rue, .5)
        self.bois = rue.variante("Village  •  Bois ancien", "Abbaye • chêne des mains courantes", t.get("bois", "#6b5440"), t.get("part_bois", .55))
        self.bois_vert = rue.variante("Village  •  Bois ancien", "Abbaye • menuiserie vert pâle", t.get("bois_vert", "#8fa99a"), t.get("part_vert", .85))
        self.bois_sombre = rue.variante("Village  •  Bois ancien", "Abbaye • chêne sombre des vantaux", t.get("bois_sombre", "#3f3329"), t.get("part_sombre", .6))
        self.pierre = du_projet(rue, ["Village  •  Pierre taillée", "Degré • Taille et granit blond"], "Abbaye • granit taillé", "#b5ab9a")
        self.moellon = du_projet(rue, ["Village  •  Moellons de granit", "Degré • Mœllon gris et rouille"], "Abbaye • moellons", "#8f877a")


# ---------------------------------------------------------------- géométrie
class Fer:
    """Tubes, barres et plaques rassemblés dans un seul maillage."""

    def __init__(self):
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap"); self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def tube(self, mat, p0, p1, r, n=8, r1=None, bouts=True, lisse=True):
        p0 = Vector(p0); p1 = Vector(p1); a = p1 - p0; L = a.length
        if L < 1e-4:
            return
        a /= L; u = a.cross(Z)
        if u.length < 1e-4:
            u = a.cross(Vector((1, 0, 0)))
        u.normalize(); v = a.cross(u).normalized(); i = self._mi(mat); r1 = r if r1 is None else r1
        c0 = [self.bm.verts.new(p0 + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r) for k in range(n)]
        c1 = [self.bm.verts.new(p1 + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r1) for k in range(n)]
        for k in range(n):
            k2 = (k + 1) % n
            f = self.bm.faces.new([c0[k], c0[k2], c1[k2], c1[k]]); f.material_index = i; f.smooth = lisse
            for lp, uv in zip(f.loops, ((k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, L), (k / n, L))):
                lp[self.uv].uv = uv
        if bouts:
            for cc in (c0[::-1], c1):
                f = self.bm.faces.new(cc); f.material_index = i
                for lp in f.loops:
                    lp[self.uv].uv = (lp.vert.co.x, lp.vert.co.y)

    def boite(self, mat, centre, ax, ay, dx, dy, z0, z1):
        """Boîte droite : centre (x, y), demi-longueurs dx selon ax et dy selon ay (vecteurs horizontaux), de z0 à z1."""
        c = Vector((centre[0], centre[1], 0)); ax = Vector((ax[0], ax[1], 0)).normalized(); ay = Vector((ay[0], ay[1], 0)).normalized(); i = self._mi(mat)
        coins = [(-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)]
        bas = [self.bm.verts.new(c + ax * x + ay * y + Z * z0) for x, y in coins]
        haut = [self.bm.verts.new(c + ax * x + ay * y + Z * z1) for x, y in coins]
        faces = [bas[::-1], haut] + [[bas[k], bas[(k + 1) % 4], haut[(k + 1) % 4], haut[k]] for k in range(4)]
        for k, vs in enumerate(faces):
            f = self.bm.faces.new(vs); f.material_index = i
            for lp in f.loops:
                p = lp.vert.co
                lp[self.uv].uv = (p.x, p.y) if k < 2 else ((p - c).dot(ax) + (p - c).dot(ay), p.z)

    def quad(self, mat, pts):
        f = self.bm.faces.new([self.bm.verts.new(Vector(p)) for p in pts]); f.material_index = self._mi(mat)
        for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[self.uv].uv = uv

    def vide(self):
        return len(self.bm.faces) == 0

    def objet(self, nom, coll, source=SOURCE):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(nom); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); ob["msm_source"] = source
        return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def chemin(points, pas):
    """Rééchantillonne une polyligne plane : sommets conservés, points intermédiaires espacés d'au plus `pas`."""
    out = []
    for a, b in zip(points, points[1:]):
        a = Vector((a[0], a[1])); b = Vector((b[0], b[1])); L = (b - a).length; n = max(1, math.ceil(L / pas - 1e-6))
        for k in range(n):
            out.append(a + (b - a) * (k / n))
    out.append(Vector((points[-1][0], points[-1][1])))
    return out


def sol_suivi(sonde, xy, z, haut=1.1, bas=2.2):
    """Sol sous un point, cherché près de l'altitude attendue pour ne pas accrocher une voûte ou un toit."""
    r = sonde.rayon(Vector((xy[0], xy[1], z + haut)), Vector((0, 0, -1)), haut + bas)
    return (r[0].z, r[2].name if r[2] else None) if r else (None, None)


# ---------------------------------------------------------------- mains courantes
def main_courante(scene, e, coll, rue, pal, sonde, journal):
    """Main courante sur potelets (ou scellée au mur) le long d'une polyligne ; elle suit les marches."""
    pts = chemin(e["points"], e.get("pas", 1.25)); z = e["z"]; h = e.get("h", .92); r = e.get("rayon", .021)
    mat = {"bois": pal.bois, "acier": pal.acier, "corde": pal.corde}.get(e.get("matiere", "fer"), pal.fer)
    fer = pal.acier if e.get("matiere") in ("bois", "corde") else mat
    g = Fer(); hauts = []; supports = set(); rates = 0
    for q in pts:
        zs, nom = sol_suivi(sonde, q, z, e.get("haut", 1.1), e.get("bas", 2.2))
        if zs is None:
            rates += 1; hauts.append(None); continue
        z = zs; supports.add(nom); pied = Vector((q.x, q.y, zs)); tete = pied + Z * h
        if e.get("mur"):
            d = Vector((e["mur"][0], e["mur"][1], 0)).normalized(); w = sonde.mur(tete, d, e.get("portee", 1.6))
            if not w:
                rates += 1; hauts.append(None); continue
            tete = w[0] + w[1] * e.get("ecart", .075); tete.z = zs + h
            g.tube(fer, w[0] + Z * (zs + h - .05 - w[0].z), tete - Z * .012, .008, 6)           # patte de scellement
        else:
            if e.get("section") == "carre":
                g.boite(fer, (q.x, q.y), (1, 0), (0, 1), r * .8, r * .8, zs - .03, zs + h)
            else:
                g.tube(fer, pied - Z * .03, tete, r * .82, 8)
            g.tube(fer, pied, pied + Z * .012, r * 2.4, 10)                                     # platine
        hauts.append(tete)
    lisses = e.get("lisses", 1); n_troncons = 0
    for a, b in zip(hauts, hauts[1:]):
        if a is None or b is None:
            continue
        if e.get("matiere") == "corde":                                                         # corde tendue de potelet en potelet
            N = 6; fl = e.get("fleche", .07); prec = a
            for k in range(1, N + 1):
                f = k / N; p = a + (b - a) * f - Z * fl * 4 * f * (1 - f)
                g.tube(mat, prec, p, r, 6, bouts=k in (1, N)); prec = p
        else:
            g.tube(mat, a, b, r * (1.35 if e.get("matiere") == "bois" else 1.), 8)
        for k in range(1, lisses):                                                              # lisses basses
            dz = -h * k / lisses * e.get("part_lisses", .85)
            g.tube(fer, a + Z * dz, b + Z * dz, r * .7, 6)
        n_troncons += 1
    if g.vide():
        journal.append(dict(ouvrage="main courante", nom=e["nom"], etat="sol introuvable")); return
    ob = g.objet("Main courante   ·   " + e["nom"], coll)
    zs_ = [p.z for p in hauts if p is not None]
    journal.append(dict(ouvrage="main courante", nom=e["nom"], potelets=len(zs_), troncons=n_troncons, rates=rates, z=[round(min(zs_) - h, 2), round(max(zs_) - h, 2)],
                        supports=sorted(s for s in supports if s), triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- descentes d'eau
def descente(scene, e, coll, rue, pal, sonde, journal):
    """Descente d'eau en fonte plaquée au mur, avec cuvette en tête, colliers et dauphin."""
    d = Vector((e["d"][0], e["d"][1], 0)).normalized(); o = Vector((e["x"], e["y"], e["z"]))
    zs, _ = sol_suivi(sonde, o, e["z"]); zs = e["z"] if zs is None else zs
    w = sonde.mur(Vector((o.x, o.y, zs + e.get("h_rayon", 1.4))), d, e.get("portee", 4.))
    if not w:
        journal.append(dict(ouvrage="descente", nom=e["nom"], etat="mur introuvable")); return
    p, n, ob_mur = w; r = e.get("rayon", .055); axe = Vector((p.x, p.y, 0)) + n * (r + .035); H = e.get("hauteur", 6.)
    zp, _ = sol_suivi(sonde, axe + n * .1, zs); zp = zs if zp is None else zp
    g = Fer(); z0 = zp + .32; z1 = zp + H
    g.tube(pal.fonte, axe + Z * z0, axe + Z * z1, r, 10)
    g.tube(pal.fonte, axe + Z * z0, axe + n * .16 + Z * (zp + .1), r, 10)                       # dauphin coudé
    g.tube(pal.fonte, axe + n * .16 + Z * (zp + .1), axe + n * .2 + Z * (zp + .04), r * 1.15, 10)
    zc = z0 + .25
    while zc < z1 - .2:                                                                         # colliers
        g.tube(pal.fonte, axe + Z * (zc - .03), axe + Z * (zc + .03), r * 1.22, 10)
        g.tube(pal.fonte, axe + Z * zc, axe - n * (r + .04) + Z * zc, .012, 6)
        zc += e.get("colliers", 1.55)
    mat_c = pal.pierre if e.get("cuvette") == "pierre" else pal.fonte
    lc = e.get("cuvette_largeur", .3); t = Vector((n.y, -n.x, 0)); c = axe + n * .02
    g.boite(mat_c, (c.x, c.y), t, n, lc / 2, lc * .4, z1 - .02, z1 + lc * .75)                  # cuvette
    g.boite(mat_c, (c.x, c.y), t, n, lc / 2 + .025, lc * .4 + .025, z1 + lc * .75, z1 + lc * .75 + .05)
    ob = g.objet("Descente d’eau   ·   " + e["nom"], coll)
    journal.append(dict(ouvrage="descente", nom=e["nom"], mur=ob_mur.name if ob_mur else None, pied=[round(axe.x, 2), round(axe.y, 2), round(zp, 2)],
                        hauteur=H, triangles=triangles(ob), etat="construite"))


# ---------------------------------------------------------------- signalétique muette
def _fleche(g, mat, c, t, n, taille, sens=1):
    """Flèche claire (tige et pointe) dans le plan d'un panneau, sans aucun texte."""
    a = c - t * taille * .5 * sens; b = c + t * taille * .12 * sens; e = n * .004
    hh = taille * .1
    g.quad(mat, [a - Z * hh + e, b - Z * hh + e, b + Z * hh + e, a + Z * hh + e])
    g.quad(mat, [b - Z * hh * 2.6 + e, c + t * taille * .5 * sens + e, b + Z * hh * 2.6 + e])


def panneau(scene, e, coll, rue, pal, sonde, journal):
    genre = e.get("type", "mural"); fond = {"vert": pal.vert, "clair": pal.clair, "bleu": pal.bleu}.get(e.get("fond", "sombre"), pal.plaque)
    L = e.get("largeur", .6); Hh = e.get("hauteur", .85); g = Fer()
    zs, _ = sol_suivi(sonde, (e["x"], e["y"]), e["z"]); zs = e["z"] if zs is None else zs
    if genre == "mural":
        d = Vector((e["d"][0], e["d"][1], 0)).normalized()
        w = sonde.mur(Vector((e["x"], e["y"], zs + e.get("h", 1.6))), d, e.get("portee", 4.))
        if not w:
            journal.append(dict(ouvrage="panneau", nom=e["nom"], etat="mur introuvable")); return
        p, n, ob_mur = w; t = Vector((n.y, -n.x, 0)); c = Vector((p.x, p.y, 0)) + n * .03; zc = zs + e.get("h", 1.6)
        g.boite(fond, (c.x, c.y), t, n, L / 2, .012, zc - Hh / 2, zc + Hh / 2)
        for s in (-1, 1):                                                                       # entretoises de fixation
            g.tube(pal.acier, Vector((p.x, p.y, zc + s * Hh * .35)) + t * 0, Vector((c.x, c.y, zc + s * Hh * .35)), .012, 6)
        if e.get("fleche"):
            _fleche(g, pal.clair, Vector((c.x, c.y, zc + Hh * .28)) + n * .013, t, n, L * .55, e["fleche"])
        if e.get("bandeau"):
            cc = Vector((c.x, c.y, 0)) + n * .013
            g.quad(pal.clair, [cc - t * L * .4 + Z * (zc - Hh * .36), cc + t * L * .4 + Z * (zc - Hh * .36), cc + t * L * .4 + Z * (zc - Hh * .30), cc - t * L * .4 + Z * (zc - Hh * .30)])
        support = ob_mur.name if ob_mur else None; pos = [round(c.x, 2), round(c.y, 2), round(zc, 2)]
    else:
        az = math.radians(e.get("az", 0.)); n = Vector((math.sin(az), math.cos(az), 0)); c = Vector((e["x"], e["y"], 0)); support = "sol"
        if "d" in e:                                                                            # adossé : le mur donne la place et le cap
            d = Vector((e["d"][0], e["d"][1], 0)).normalized()
            w = sonde.mur(Vector((e["x"], e["y"], zs + .9)), d, e.get("portee", 5.))
            if not w:
                journal.append(dict(ouvrage="panneau", nom=e["nom"], etat="mur introuvable")); return
            n = w[1]; c = Vector((w[0].x, w[0].y, 0)) + n * e.get("ecart", .35); support = "sol, adossé à " + (w[2].name if w[2] else "?")
            z2, _ = sol_suivi(sonde, c, zs); zs = zs if z2 is None else z2
        t = Vector((n.y, -n.x, 0))
        if genre == "totem":                                                                    # stèle d'information étroite
            g.boite(pal.acier, (c.x, c.y), t, n, L / 2 + .06, .16, zs, zs + .025)
            g.boite(fond, (c.x, c.y), t, n, L / 2, .03, zs + .025, zs + Hh)
            cc = c + n * .031
            g.quad(pal.clair if fond is not pal.clair else pal.vert, [cc - t * L * .5 + Z * (zs + Hh * .86), cc + t * L * .5 + Z * (zs + Hh * .86), cc + t * L * .5 + Z * (zs + Hh), cc - t * L * .5 + Z * (zs + Hh)])
            if e.get("fleche"):
                _fleche(g, pal.vert if fond is pal.clair else pal.clair, Vector((cc.x, cc.y, zs + Hh * .68)) + n * .002, t, n, L * .5, e["fleche"])
        else:                                                                                   # pupitre : tableau incliné sur deux pieds
            ht = e.get("h", 1.05)
            for s in (-1, 1):
                pied = c + t * s * (L / 2 - .08)
                g.boite(pal.acier, (pied.x, pied.y), t, n, .025, .025, zs, zs + ht + Hh * .45)
                g.boite(pal.acier, (pied.x, pied.y), t, n, .03, .2, zs, zs + .02)
            pen = math.radians(e.get("inclinaison", 20.)); up = Z * math.cos(pen) - n * math.sin(pen); nn = n * math.cos(pen) + Z * math.sin(pen)
            o = c + Z * (zs + ht) + n * .03
            A = o - t * L / 2; B = o + t * L / 2
            g.quad(pal.acier, [A - nn * .02, B - nn * .02, B - nn * .02 + up * Hh, A - nn * .02 + up * Hh])
            g.quad(fond, [A, B, B + up * Hh, A + up * Hh])
            g.quad(pal.bleu if fond is not pal.bleu else pal.clair, [A + up * Hh * .8 + nn * .002, B + up * Hh * .8 + nn * .002, B + up * Hh + nn * .002, A + up * Hh + nn * .002])
        pos = [round(c.x, 2), round(c.y, 2), round(zs, 2)]
    ob = g.objet("Signalétique muette   ·   " + e["nom"], coll, SOURCE + " ; ni texte ni marque")
    journal.append(dict(ouvrage="panneau", nom=e["nom"], genre=genre, support=support, pos=pos, triangles=triangles(ob), etat="construit"))


# ---------------------------------------------------------------- souches de cheminée
def souche(scene, e, coll, rue, pal, sonde, journal):
    """Souche de granit posée sur un toit ou un pignon : le rayon vertical donne l'altitude d'appui."""
    az = math.radians(e.get("az", 0.)); ax = Vector((math.sin(az), math.cos(az), 0)); ay = Vector((ax.y, -ax.x, 0))
    r = sonde.rayon(Vector((e["x"], e["y"], e.get("z_haut", 110.))), Vector((0, 0, -1)), e.get("z_haut", 110.) - e.get("z_bas", 40.))
    if not r:
        journal.append(dict(ouvrage="souche", nom=e["nom"], etat="toit introuvable")); return
    zt = r[0].z; l = e.get("l", 1.3) / 2; p = e.get("p", .65) / 2; h = e.get("h", 1.9); g = Fer()
    g.boite(pal.moellon if e.get("moellon") else pal.pierre, (e["x"], e["y"]), ax, ay, l, p, zt - e.get("ancrage", 1.2), zt + h)
    g.boite(pal.pierre, (e["x"], e["y"]), ax, ay, l + .05, p + .05, zt + h - .34, zt + h - .22)                      # bandeau
    g.boite(pal.pierre, (e["x"], e["y"]), ax, ay, l + .07, p + .07, zt + h, zt + h + .09)                            # couronnement
    for k in range(e.get("mitres", 2)):                                                                              # mitres
        c = Vector((e["x"], e["y"], 0)) + ax * (l * 1.1 * ((k + .5) / e.get("mitres", 2) * 2 - 1))
        g.boite(pal.pierre, (c.x, c.y), ax, ay, .16, min(p * .6, .16), zt + h + .09, zt + h + .34)
    ob = g.objet("Souche de cheminée   ·   " + e["nom"], coll)
    journal.append(dict(ouvrage="souche", nom=e["nom"], support=r[2].name if r[2] else None, toit=round(zt, 2), tete=round(zt + h + .34, 2), triangles=triangles(ob), etat="construite"))


# ---------------------------------------------------------------- vantaux
def vantail(scene, e, coll, rue, pal, sonde, journal):
    """Vantail de planches à pentures, posé entre deux points du tableau d'une baie (a = côté des gonds)."""
    a = Vector((e["a"][0], e["a"][1], 0)); b = Vector((e["b"][0], e["b"][1], 0)); t = (b - a).normalized(); n = Vector((-t.y, t.x, 0)); L = (b - a).length
    zs, _ = sol_suivi(sonde, (a + b) / 2, e["z"]); zs = e["z"] if zs is None else zs
    mat = {"vert": pal.bois_vert, "sombre": pal.bois_sombre}.get(e.get("teinte", "sombre"), pal.bois); H = e.get("hauteur", 2.6); ep = e.get("epaisseur", .06)
    g = Fer(); c = (a + b) / 2
    g.boite(mat, (c.x, c.y), t, n, L / 2, ep / 2, zs + .02, zs + H)
    nb = max(2, round(L / .22))
    for k in range(1, nb):                                                                       # joints de planches
        q = a + t * (L * k / nb)
        for s in (-1, 1):
            g.boite(pal.fer, (q.x + n.x * s * (ep / 2 + .001), q.y + n.y * s * (ep / 2 + .001)), t, n, .004, .001, zs + .04, zs + H - .02)
    for f in (.18, .78):                                                                         # pentures
        for s in (-1, 1):
            q = c + n * s * (ep / 2 + .006)
            g.boite(pal.fer, (q.x, q.y), t, n, L / 2 - .03, .006, zs + H * f - .035, zs + H * f + .035)
    ob = g.objet("Vantail   ·   " + e["nom"], coll)
    journal.append(dict(ouvrage="vantail", nom=e["nom"], largeur=round(L, 2), seuil=round(zs, 2), triangles=triangles(ob), etat="construit"))


def habiller_porte(scene, e, coll, rue, pal, journal):
    """Vantaux à panneaux posés devant une porte de la maquette dont la teinte contredit les photos. La porte d'origine
    est repérée par son matériau dans le maillage qui la porte ; elle reste en place, derrière les vantaux neufs."""
    ob = bpy.data.objects.get(e["objet"]) or next((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(e["objet"][:40])), None)
    if not ob:
        journal.append(dict(ouvrage="porte", nom=e["nom"], etat="objet introuvable")); return
    me = ob.data; mw = ob.matrix_world; idx = {i for i, m in enumerate(me.materials) if m and m.name == e["materiau"]}
    x0, y0, x1, y1 = e["boite"]; pts = []
    for p in me.polygons:
        if p.material_index in idx:
            c = mw @ p.center
            if x0 <= c.x <= x1 and y0 <= c.y <= y1 and e.get("zmin", -1e9) <= c.z <= e.get("zmax", 1e9):
                pts += [mw @ me.vertices[v].co for v in p.vertices]
    if not pts:
        journal.append(dict(ouvrage="porte", nom=e["nom"], objet=ob.name, etat="aucune face de ce matériau dans la boîte")); return
    n = -Vector((e["vers"][0], e["vers"][1], 0)).normalized(); t = Vector((n.y, -n.x, 0))
    us = [q.dot(t) for q in pts]; ws = [q.dot(n) for q in pts]; zs_ = [q.z for q in pts]
    u0, u1, z0, z1, w = min(us), max(us), min(zs_), max(zs_), max(ws) + e.get("avance", .03)
    mat = {"vert": pal.bois_vert, "sombre": pal.bois_sombre}.get(e.get("teinte", "vert"), pal.bois); g = Fer(); ep = .035

    def P(u, d):
        q = t * u + n * (w + d); return (q.x, q.y)
    um = (u0 + u1) / 2; L = u1 - u0; H = z1 - z0
    g.boite(mat, P(um, ep / 2), t, n, L / 2 + .02, ep / 2, z0, z1 + .02)                          # fond
    nb = 2 if L > 1.15 else 1; lv = L / nb; cadre = .085
    for k in range(nb):
        a = u0 + k * lv; b = a + lv
        for uu in (a + cadre / 2 + .01, b - cadre / 2 - .01):                                   # montants
            g.boite(mat, P(uu, ep + .012), t, n, cadre / 2, .012, z0 + .02, z1)
        for f in (0., .34, .67, 1.):                                                             # traverses : trois panneaux par vantail
            zc = z0 + .02 + cadre / 2 + (H - .02 - cadre) * f
            g.boite(mat, P((a + b) / 2, ep + .012), t, n, lv / 2 - .01, .012, zc - cadre / 2, zc + cadre / 2)
    if nb == 2:
        g.boite(pal.fer, P(um, ep + .03), t, n, .012, .012, z0 + H * .42, z0 + H * .48)          # poignée
    o = g.objet("Vantaux   ·   " + e["nom"], coll, SOURCE + " ; posés devant la porte d’origine, laissée en place")
    c = t * um + n * w
    journal.append(dict(ouvrage="porte", nom=e["nom"], objet=ob.name, materiau_recouvert=e["materiau"], centre=[round(c.x, 2), round(c.y, 2)], largeur=round(L, 2),
                        seuil=round(z0, 2), linteau=round(z1, 2), sommets=len(pts), triangles=triangles(o), etat="vantaux posés devant la porte d’origine (non masquée)"))


# ---------------------------------------------------------------- mobilier instancié
def gabarit(rue, cfg, nom, journal):
    fiche = cfg.get("kit", {}).get(nom)
    if not fiche:
        journal.append(dict(objet=nom, etat="fiche de pose absente")); return None
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    try:
        return rue.importer_gabarit(nom, fiche, gabarits)
    except AssertionError as err:
        journal.append(dict(objet=nom, etat=str(err))); return None


def pose(scene, e, i, cfg, coll, rue, sonde, journal):
    """Objet du kit : contre un mur (rayon horizontal), au pied d'un mur, ou isolé avec un cap donné."""
    gab = gabarit(rue, cfg, e["glb"], journal)
    if not gab:
        return
    zs, appui = sol_suivi(sonde, (e["x"], e["y"]), e["z"], e.get("haut", 1.1), e.get("bas", 2.2))
    if zs is None:
        journal.append(dict(objet=e["glb"], nom=e.get("nom"), etat="sol introuvable")); return
    if "d" in e:
        d = Vector((e["d"][0], e["d"][1], 0)).normalized()
        w = sonde.mur(Vector((e["x"], e["y"], zs + (e.get("h", .6)))), d, e.get("portee", 5.))
        if not w:
            journal.append(dict(objet=e["glb"], nom=e.get("nom"), etat="mur introuvable")); return
        p, n, ob = w; q = p + n * e.get("ecart", 0.)
        if e.get("sol"):
            z2, _ = sol_suivi(sonde, q, zs); q.z = zs if z2 is None else z2
        support = ob.name if ob else None
    else:
        az = math.radians(e.get("az", 0.)); n = Vector((math.sin(az), math.cos(az), 0)); q = Vector((e["x"], e["y"], zs)); support = appui
    o = rue.poser(coll, gab, f"{e['glb']} • abbaye {i:02d}", q, n, e.get("angle", 0.))
    if e.get("echelle"):
        o.scale = tuple(e["echelle"]) if isinstance(e["echelle"], list) else (e["echelle"],) * 3
    journal.append(dict(objet=e["glb"], nom=e.get("nom"), pos=[round(c, 2) for c in q], support=support, etat="posé"))


def barriere(scene, e, i, cfg, coll, rue, pal, sonde, journal):
    """Potelets du kit reliés par une corde en chaînette."""
    gab = gabarit(rue, cfg, e.get("glb", "potelet-corde"), journal)
    if not gab:
        return
    hc = e.get("h_corde", .9); tetes = []; g = Fer(); z = e["z"]
    for k, q in enumerate(e["points"]):
        zs, _ = sol_suivi(sonde, q, z)
        if zs is None:
            continue
        z = zs; p = Vector((q[0], q[1], zs)); rue.poser(coll, gab, f"potelet • {e['nom']} {i:02d}-{k}", p, Vector((0, -1, 0))); tetes.append(p + Z * hc)
    mat = pal.corde if e.get("corde") == "chanvre" else pal.sangle
    for a, b in zip(tetes, tetes[1:]):
        N = 8; fl = e.get("fleche", .16); prec = a
        for k in range(1, N + 1):
            f = k / N; p = a + (b - a) * f - Z * fl * 4 * f * (1 - f)
            g.tube(mat, prec, p, e.get("rayon", .014), 6, bouts=k in (1, N)); prec = p
    tri = 0
    if not g.vide():
        ob = g.objet("Corde de barrière   ·   " + e["nom"], coll); tri = triangles(ob)
    journal.append(dict(ouvrage="barrière à corde", nom=e["nom"], potelets=len(tetes), triangles=tri, etat="posée" if tetes else "sol introuvable"))


def masquages(p, journal):
    """Objets de la maquette contredits par une photo : masqués, jamais supprimés."""
    for m in p.get("masquer", []):
        obs = [o for o in bpy.data.objects if o.name == m["objet"] or (m.get("debut") and o.name.startswith(m["objet"]))]
        for o in obs:
            o.hide_render = True; o.hide_viewport = True
        journal.append(dict(ouvrage="masquage", objets=[o.name for o in obs], raison=m.get("raison", ""), etat="masqués, non supprimés" if obs else "objet introuvable"))


# ---------------------------------------------------------------- assemblage
def construire(scene, cfg, coll, rue):
    p = cfg.get("abbaye", {}); journal = []
    long = p.get("collection")                                  # nom complet de la collection (voir note_collection de la configuration)
    if long and long in bpy.data.collections and bpy.data.collections[long] is not coll:
        scene.collection.children.unlink(coll); bpy.data.collections.remove(coll)
        return [dict(ouvrage="collection", nom=long, etat="déjà appliquée, rien de neuf")]
    pal = Palette(rue, p.get("tons"))
    sonde = rue.Sonde(scene)                                   # tous les relevés lisent la maquette avant les ajouts
    masquages(p, journal)
    for e in p.get("mains_courantes", []):
        main_courante(scene, e, coll, rue, pal, sonde, journal)
    for e in p.get("descentes", []):
        descente(scene, e, coll, rue, pal, sonde, journal)
    for e in p.get("panneaux", []):
        panneau(scene, e, coll, rue, pal, sonde, journal)
    for e in p.get("souches", []):
        souche(scene, e, coll, rue, pal, sonde, journal)
    for e in p.get("vantaux", []):
        vantail(scene, e, coll, rue, pal, sonde, journal)
    for e in p.get("portes", []):
        habiller_porte(scene, e, coll, rue, pal, journal)
    for i, e in enumerate(p.get("poses", [])):
        pose(scene, e, i, cfg, coll, rue, sonde, journal)
    for i, e in enumerate(p.get("barrieres", [])):
        barriere(scene, e, i, cfg, coll, rue, pal, sonde, journal)
    if long:
        coll.name = long
    journal.append(dict(ouvrage="collection", nom=coll.name, objets=len(coll.objects),
                        triangles=sum(triangles(o) for o in coll.objects if o.type == "MESH"), etat="construite"))
    return journal
