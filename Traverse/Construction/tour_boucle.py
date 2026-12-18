"""Tour Boucle · bastion, logis sous comble, parapet en bâtière et guérite de l'éperon (V40).

Remplace, sans rien supprimer, le bastion extrudé de la maquette V39, sa maison à deux niveaux et son muret :
les objets anciens sont masqués (rendu et vue) ou retirés par un modificateur Masque réversible.

    blender -b Mont-V39.blend --python Traverse/Construction/tour_boucle.py -- Mont-V40.blend

Sources. Droites du mur, profil et niveaux du parapet, emprise et hauteurs du logis, souches, emprise et hauteurs de
la guérite : LiDAR HD de l'IGN, dalle 0367_6847, vol du 4 mars 2026 (relevé et contrôle dans
Traverse/Revision/TourBoucle/lidar). Parapet épais de 1,84 m porté en partie par les corbeaux, comble à deux versants
et deux croupes appuyés contre un pignon de pierre, échauguette carrée couverte de deux appentis réunis par une noue :
Paul Gout, 1910, t. 2, p. 570-571. Baies, portes, embrasures, corbeaux et détail de la guérite : photographies
Wikimedia Commons du dossier References/par-zone/remparts/tour-boucle et photographies de l'état actuel confiées par
l'auteur du dépôt (non versées). Interprété : baies du mur sud-est, jours nord et est de la guérite, canonnières du
mur, pas des corbeaux. Les courtines voisines de la maquette ne sont pas reprises : deux courts retours les rejoignent.
`retirer()` rétablit l'état V39.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector

GRAINE = 40
ZW = 18.00          # plate-forme du bastion (maquette 17,94 m ; LiDAR 17,90 à 17,94 m)
# Relevé LiDAR HD IGN, dalle 0367_6847, vol du 4 mars 2026 (Traverse/Revision/TourBoucle/lidar). Hauteurs au-dessus de ZW.
EGOUT, RIVE, BRISIS, FAITE = 3.05, 2.85, 4.15, 10.30   # tête des gouttereaux, rive d'ardoise (20,85 m NGF), départ du coyau (22,15), faîtage (28,30)
SOL_PIGNON = 12.30  # pied du pignon sud-ouest, côté jardin
FO, FT, FW = (127.67, 32.25), (0.7861, 0.6181), (-0.6181, 0.7861)   # faîtage : origine, axe t vers la croupe, axe w vers le nord-ouest
DEMI, DEBORD = 5.60, 0.28                   # demi-largeur du toit aux rives, débord sur le nu des murs
def tw(t, w): return (FO[0] + FT[0] * t + FW[0] * w, FO[1] + FT[1] * t + FW[1] * w)
def pignon(w): return 0.159 - 0.2052 * w    # le pignon sud-ouest est biais
# Nu des murs du logis, sens trigonométrique : O, S, E1, E2, NE, N ; puis rives d'égout dans le même ordre
LOGIS = [tw(pignon(5.32), 5.32), tw(pignon(-5.32), -5.32), tw(10.88, -5.32), tw(13.67, -2.39), tw(13.67, 2.39), tw(10.88, 5.32)]
RIVES = [tw(pignon(5.60), 5.60), tw(pignon(-5.60), -5.60), tw(11.00, -5.60), tw(13.95, -2.50), tw(13.95, 2.50), tw(11.00, 5.60)]
R1, R2 = tw(pignon(0), 0), tw(8.70, 0)      # faîtage : du pignon au départ des croupes
# Nu extérieur du mur du bastion sous les corbeaux : jonction sud, angles sud-est, nord-est, nord, jonction nord-ouest.
# Les deux jonctions sont prises sur les courtines de la maquette, qui passent 0,9 à 1,2 m au large des courtines relevées.
BASTION = [(134.81, 27.10), (142.34, 33.53), (143.49, 44.90), (132.18, 46.11), (123.26, 39.63)]
RACCORDS = ((135.52, 25.55), (122.15, 40.35))          # départs des raccords, pris dans le dernier bloc de chaque courtine de la maquette
BOUTS = (0.60, 0.22)                        # le parapet dépasse les deux jonctions (bouts relevés)
ANCIEN_BASTION = [(135.90, 25.60), (143.45, 32.40), (144.45, 45.50), (130.90, 46.60), (122.40, 40.50)]   # mur de la maquette V39
SAILLIE, EPAISSEUR = 0.65, 1.84             # encorbellement relevé (0,60 à 0,65 m), épaisseur (Gout ; 1,70 à 1,79 m en tête au LiDAR)
H_RIVE_INT, H_CRETE, H_RIVE_EXT, D_CRETE, H_ASSISE = 1.82, 2.31, 1.52, 0.80, -0.75   # parapet en bâtière ; crête à 0,80 m du nu intérieur ; bas du parement
G_X, G_Y = 2.90, 3.05                       # guérite : longueur de l'aile nord (est-ouest) et de l'aile est (nord-sud)
ANCIENS = "Bastion de la Tour Boucle"       # objets de l'ancienne maison
MASQUE = "V40 • Tour Boucle • ancien état masqué"
COLLECTION = "V40 • Tour Boucle • logis, parapet et guérite"
M_MOELLON, M_TAILLE = "Village  •  Moellons et joints de sable", "Village  •  Pierre taillée"
M_ARDOISE, M_MUR, M_COURONNE = "Toitures du bourg • ardoise et lichens", "Estran • Murailles", "Remparts • couronnement en granit roux"
M_BOIS, M_VITRE, M_NOIR, M_ENDUIT, M_FER = "Village  •  Bois ancien", "L’atelier • vitre", "L’atelier • noir", "L’atelier • ivoire", "L’atelier • fer"
M_CHENE, M_BLOND, M_ROUX, M_HOURDIS = "V40 • Chêne grisé", M_TAILLE, M_COURONNE, "V40 • Hourdis clair"
M_PT, M_PAVE = "Estran • Pierres de taille", "Village  •  Moellons de granit"
M_LAUZE, M_PLOMB, M_COLOMBE = "V40 • Lauzes de schiste • lichens dorés", "V40 • Plomb de noue", "V40 • Colombage gris-brun"
ECHELLE = {M_MOELLON: .541, M_TAILLE: .541, M_ARDOISE: .34, M_LAUZE: .34, M_MUR: .435, M_COURONNE: .435, M_BOIS: .541, M_PT: 1.0, M_PAVE: .435}


def chene():
    """Chêne laissé gris par les embruns, fil vertical ; hourdis clair du pan de bois."""
    if bpy.data.materials.get(M_CHENE): return
    pb = bpy.data.materials.new(M_PLOMB); pb.use_nodes = True
    pb.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.20, .21, .22, 1)
    pb.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    for nom, sombre, clair, ech in ((M_CHENE, (.150, .138, .118, 1), (.400, .375, .330, 1), (55, 55, 2.2)), (M_COLOMBE, (.060, .054, .046, 1), (.200, .182, .155, 1), (55, 55, 2.2)), (M_HOURDIS, (.60, .57, .50, 1), (.80, .77, .69, 1), (5, 5, 5))):
        m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links
        b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .9
        co = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = ech
        br = N.new("ShaderNodeTexNoise"); br.inputs["Scale"].default_value = 3.0; br.inputs["Detail"].default_value = 6
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = sombre
        r.color_ramp.elements[1].position = .70; r.color_ramp.elements[1].color = clair
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .3; bp.inputs["Distance"].default_value = .01
        L.new(co.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], br.inputs["Vector"]); L.new(br.outputs["Fac"], r.inputs["Fac"])
        L.new(r.outputs["Color"], b.inputs["Base Color"]); L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])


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
    soleil.inputs["To Min"].default_value = .10; soleil.inputs["To Max"].default_value = .55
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
    if genre in ("porte", "volet"):
        n = max(4, round((u1 - u0) / .19)); w = (u1 - u0) / n
        B.face([P(u0, z0, -r - .03), P(u1, z0, -r - .03), P(u1, z1, -r - .03), P(u0, z1, -r - .03)], M_NOIR)
        for i in range(n):                                     # planches jointives, légèrement désaffleurées
            s = -r + random.uniform(0, .012); g = .004
            ua, ub = u0 + i * w + g, u0 + (i + 1) * w - g
            B.prisme([P(ua, z0 + .02, s), P(ua, z0 + .02, s - .04), P(ub, z0 + .02, s - .04), P(ub, z0 + .02, s)],
                     [P(ua, z1 - .01, s), P(ua, z1 - .01, s - .04), P(ub, z1 - .01, s - .04), P(ub, z1 - .01, s)], M_CHENE)
        for zc in ((z0 + .38, z1 - .42) if genre == "porte" else (z0 + .16, z1 - .22)):   # pentures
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


def chaine(T, c, da, db, z0, z1, longs=(.56, .32), mat=None):
    """Chaîne d'angle harpée : da et db partent de l'angle c le long des deux murs."""
    na, nb = dehors(da), (-dehors(db)[0], -dehors(db)[1])
    z, i = z0, 0
    while z < z1 - .05:
        h = min(random.uniform(.21, .35), z1 - z)
        la, lb = (longs if i % 2 == 0 else longs[::-1])
        la += random.uniform(-.10, .10); lb += random.uniform(-.08, .08); j = random.uniform(.003, .011)
        for d, n, l in ((da, na, la), (db, nb, lb)):
            o = (c[0] + n[0] * j - d[0] * j, c[1] + n[1] * j - d[1] * j)
            T.boite(o, (d[0] * (l + j), d[1] * (l + j)), (-n[0] * .05, -n[1] * .05), z + .005, z + h - .005, mat or M_ROUX)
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
        if L < .12:
            v = v1; continue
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
    random.seed(GRAINE); lauzes(); chene()
    M, T, B, C, S = (Maille("V40 • Logis • " + x) for x in ("murs de moellons", "granit taillé", "menuiseries", "couverture d’ardoise", "souches"))
    O, Sd, E1, E2, NE, N = LOGIS
    ze, zr, zb, zf = ZW + EGOUT, ZW + RIVE, ZW + BRISIS, ZW + FAITE
    # pignon sud-ouest : croisée, jour de comble, petit jour
    Lp = lg(v2(O, Sd))
    mur(M, T, B, O, Sd, SOL_PIGNON, zf, [(Lp * .44, Lp * .44 + 1.0, .95, 2.20, "croisee"), (Lp * .5 - .28, Lp * .5 + .28, 5.60, 6.35, "jour"), (Lp * .2, Lp * .2 + .45, .60, 1.15, "jour")], rampe=(ze, zf))
    # mur nord-ouest : porte à l'angle ouest et quatre petits jours ; parcouru de N vers O
    Lno = lg(v2(N, O))
    mur(M, T, B, N, O, ZW - .4, ze, [(Lno - 1.65, Lno - .55, 0, 2.05, "porte")] + [(Lno - u - .23, Lno - u + .23, 1.30, 1.84, "jour") for u in (3.4, 5.5, 7.6, 9.7)])
    # mur sud-est : porte à l'angle sud ; les trois jours sont interprétés
    mur(M, T, B, Sd, E1, ZW - .4, ze, [(.60, 1.80, 0, 2.05, "porte")] + [(u - .23, u + .23, 1.30, 1.84, "jour") for u in (3.6, 5.6, 7.6)])
    Lc = lg(v2(E2, NE))
    mur(M, T, B, E1, E2, ZW - .4, ze, [])
    mur(M, T, B, E2, NE, ZW - .4, ze, [(Lc / 2 - .40, Lc / 2 + .40, 1.00, 2.05, "volet")])   # pan d'axe de la croupe
    mur(M, T, B, NE, N, ZW - .4, ze, [])
    P = LOGIS
    for i, c in enumerate(P):                                     # chaînes d'angle
        a, b = P[i - 1], P[(i + 1) % len(P)]
        da, db = un(v2(c, b)), un(v2(c, a))
        chaine(T, c, da, db, SOL_PIGNON if i in (0, 1) else ZW - .2, ze - .02, (.48, .28) if i in (0, 1) else (.38, .24))
    # couverture : deux longs pans et trois pans de croupe, tous retroussés par un coyau au bas du rampant
    eO, eS, e1, e2, eNE, eN = (Vector((x, y, zr)) for x, y in RIVES)
    t3 = Vector((FT[0], FT[1], 0)) * .33                          # les longs pans s'arrêtent au revers du pignon
    r1, r2 = Vector((R1[0], R1[1], zf)) + t3, Vector((R2[0], R2[1], zf))
    fr = 4.30 / DEMI
    def brisis(haut, bas):
        q = haut.lerp(bas, fr); q.z = zb; return q
    def pan(a, b, d, c):                                          # égout a→b, haut d→c (d au-dessus de a)
        a2, b2 = brisis(d, a), brisis(c, b)
        for q0, q1, q3, q2 in ((a, b, a2, b2), (a2, b2, d, c)):
            n = (q1 - q0).cross(q3 - q0)
            n = n if n.z > 0 else -n; ardoises(C, q0, q1, q3, q2, n)
            bas = Vector((0, 0, .05)); C.face([q0 - bas, q1 - bas, q2 - bas, q3 - bas] if (q2 - q3).length > 1e-4 else [q0 - bas, q1 - bas, q3 - bas], M_NOIR, vers=n)   # voligeage
    pan(eN, eO + t3, r2, r1); pan(eS + t3, e1, r1, r2)
    for k in (1, 2, 3, 4, 5):                                     # sous-face du débord, du nu des murs à la rive
        a, b = LOGIS[k], LOGIS[(k + 1) % 6]; ea, eb = RIVES[k], RIVES[(k + 1) % 6]
        B.face([(a[0], a[1], ze), (b[0], b[1], ze), (eb[0], eb[1], zr - .05), (ea[0], ea[1], zr - .05)], M_COLOMBE, vers=(0, 0, -1))
    for a, b in ((e1, e2), (e2, eNE), (eNE, eN)): pan(a, b, r2, r2)
    def cheval(p, q, larg=.20):                                   # faîtage et arêtiers : ardoises à cheval
        p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize()
        lat = Vector((-d.y, d.x, 0)).normalized(); x = 0.0
        while x < L:
            w = min(random.uniform(.30, .46), L - x); a, b = p + d * x + Vector((0, 0, .045)), p + d * (x + w + .03) + Vector((0, 0, .05))
            for sg in (1, -1):
                C.face([a, b, b + lat * sg * larg - Vector((0, 0, larg * 1.15)), a + lat * sg * larg - Vector((0, 0, larg * 1.15))], M_LAUZE, vers=(0, 0, 1))
            x += w
    cheval(r1, r2)
    for c in (e1, e2, eNE, eN):
        k = brisis(r2, c); cheval(c, k, .16); cheval(k, r2, .16)
    # rampants du pignon : dalles de granit en retraite d'un rang, crossettes à l'égout
    d, n, L = repere(O, Sd)
    for k, sg in ((0.0, 1.0), (L, -1.0)):
        u = 0.0
        while u < L / 2 - .01:
            w = min(random.uniform(.42, .78), L / 2 - u); j = random.uniform(-.02, .02)
            ua, ub = k + sg * u, k + sg * (u + w - .012)
            za, zc2 = ze + (zf - ze) * u / (L / 2), ze + (zf - ze) * (u + w - .012) / (L / 2)
            Pq = lambda uu, zz, s_: (O[0] + d[0] * uu + n[0] * s_, O[1] + d[1] * uu + n[1] * s_, zz)
            bas = [Pq(ua, za + .01 + j, .035), Pq(ub, zc2 + .01 + j, .035), Pq(ub, zc2 + .01 + j, -.36), Pq(ua, za + .01 + j, -.36)]
            haut = [(x, y, z + .10) for x, y, z in bas]
            if sg < 0: bas.reverse(); haut.reverse()
            T.prisme(bas, haut, M_COURONNE)
            u += w
        c = O if k == 0 else Sd                                   # crossette
        o = (c[0] + n[0] * .08 - sg * d[0] * .10, c[1] + n[1] * .08 - sg * d[1] * .10)
        T.boite(o, (sg * d[0] * .46, sg * d[1] * .46), (-n[0] * .54, -n[1] * .54), ze - .26, ze + .08, M_ROUX)
    # souches (LiDAR) : une courte sur le faîtage, deux hautes sortant des pans de croupe
    souche(S, T, tw(6.25, .15), FT, 1.20, .75, zf - 1.0, ZW + 11.10)
    for c in (tw(12.25, 2.40), tw(11.95, -2.50)):
        souche(S, T, c, FT, .78, .78, ZW + 4.3, ZW + 8.05, ressaut=ZW + 6.45)
    T.prisme([(R2[0] - .05, R2[1] - .05, zf), (R2[0] + .05, R2[1] - .05, zf), (R2[0] + .05, R2[1] + .05, zf), (R2[0] - .05, R2[1] + .05, zf)],
             [(R2[0] - .012, R2[1] - .012, zf + .55), (R2[0] + .012, R2[1] - .012, zf + .55), (R2[0] + .012, R2[1] + .012, zf + .55), (R2[0] - .012, R2[1] + .012, zf + .55)], M_FER)
    # outeaux de ventilation : deux par long pan
    for a, b in ((N, O), (Sd, E1)):
        d2, n2, L2 = repere(a, b); ww = DEMI - DEBORD - 1.9
        for f in (.36, .62):
            base = Vector((a[0] + d2[0] * L2 * f - n2[0] * 1.9, a[1] + d2[1] * L2 * f - n2[1] * 1.9, zf - (zf - zb) * ww / 4.30 - .02))
            t = Vector((d2[0], d2[1], 0)); nn = Vector((n2[0], n2[1], 0))
            p0, p1, p2 = base - t * .17, base + t * .17, base + Vector((0, 0, .17)) + nn * .02
            q = base - nn * .30 + Vector((0, 0, .44))
            C.face([p0, p2, q], M_LAUZE, vers=(0, 0, 1)); C.face([p2, p1, q], M_LAUZE, vers=(0, 0, 1)); B.face([p0, p1, p2], M_NOIR)
    return [x.objet(col) for x in (M, T, B, C, S)]


# ───────────────────────────── Parapet ─────────────────────────────
def parapet(col):
    """Parapet épais de 1,84 m (Gout), profil relevé au LiDAR : nu intérieur, bâtière dissymétrique dont la crête passe à
    0,80 m du nu intérieur, parement en encorbellement. Côté grève, embrasures plongeantes et petits jours carrés en
    alternance ; côté ronde, niches sous linteau."""
    random.seed(GRAINE + 1)
    W, K, T = Maille("V40 • Bastion • parapet"), Maille("V40 • Bastion • chape du parapet"), Maille("V40 • Bastion • linteaux des niches")
    n_f = len(BASTION) - 1
    si, se = SAILLIE - EPAISSEUR, SAILLIE; sc, sk = si + D_CRETE, se - .50      # nu intérieur, nu extérieur, crête, fond des embrasures
    zi, zc, zo, zp = ZW + H_RIVE_INT, ZW + H_CRETE, ZW + H_RIVE_EXT, ZW + H_ASSISE
    gl = lambda s: zi + (zc - zi) * (s - si) / (sc - si) if s <= sc else zc + (zo - zc) * (s - sc) / (se - sc)
    for i in range(n_f):
        a, b = BASTION[i], BASTION[i + 1]
        d, n, L = repere(a, b)
        def onglet(j):                                            # prolongement jusqu'à l'onglet aux angles saillants
            if j <= 0 or j >= n_f: return 0.0
            d0, d1 = un(v2(BASTION[j - 1], BASTION[j])), un(v2(BASTION[j], BASTION[j + 1]))
            return SAILLIE * math.tan(math.acos(max(-1, min(1, d0[0] * d1[0] + d0[1] * d1[1]))) / 2)
        a0, a1 = -onglet(i), L + onglet(i + 1)
        m0, m1 = 1.5, 1.5                                         # garde aux deux bouts avant la première niche
        if i == 0: a0 = -BOUTS[0]
        if i == n_f - 1: a1 = L + BOUTS[1]
        if i + 1 == 2: a1 -= G_Y - .10; m1 = .85                  # la guérite occupe l'angle de l'éperon
        if i == 2: a0 += G_X - .10; m0 = 1.7
        P = lambda u, s, z: (a[0] + d[0] * u + n[0] * s, a[1] + d[1] * u + n[1] * s, z)
        def bloc(u0, u1, profil, mat=M_MUR, M=W):
            """profil : polygone (s, z) vu depuis le bout u0."""
            f0 = [P(u0, s, z) for s, z in profil]; f1 = [P(u1, s, z) for s, z in profil]
            c = sum((Vector(q) for q in f0 + f1), Vector()) / (2 * len(profil))
            for q in range(len(profil)):
                r = (q + 1) % len(profil)
                M.face([f0[q], f1[q], f1[r], f0[r]], mat, loin=c)
            M.face(f0, mat, loin=c); M.face(f1, mat, loin=c)
        def noir(u0, u1, s, z0, z1, vers):
            W.face([P(u0, s, z0), P(u1, s, z0), P(u1, s, z1), P(u0, s, z1)], M_NOIR, vers=(n[0] * vers, n[1] * vers, 0))
        peau = [(sk, zp), (sk, gl(sk)), (se, zo), (se, zp)]
        nb = max(2, round((a1 - m1 - a0 - m0) / 2.7) + 1); pas = (a1 - m1 - a0 - m0) / (nb - 1)
        centres = [a0 + m0 + pas * q for q in range(nb)]
        zn0, zn1 = ZW + .85, ZW + 1.42                            # niches du côté de la ronde
        u = a0
        for q, cu in enumerate(centres + [None]):
            fin = a1 if cu is None else cu - .46
            bloc(u, fin, [(si, ZW - .45), (si, zi), (sc, zc), (se, zo), (se, zp)])
            if cu is None: break
            c0, c1 = cu - .46, cu + .46
            bloc(c0, c1, [(si, ZW - .45), (si, zn0), (sk, zn0), (sk, ZW - .45)])
            bloc(c0, c1, [(si + .60, zn0), (si + .60, zn1), (sk, zn1), (sk, zn0)])
            bloc(c0, c1, [(si, zn1), (si, zi), (sc, zc), (sk, gl(sk)), (sk, zn1)])
            noir(cu - .12, cu + .12, si + .594, zn0 + .16, zn0 + .46, -1)
            j = random.uniform(.01, .03)                          # linteau de la niche
            bloc(c0 - .14, c1 + .14, [(si - j, zn1), (si - j, zn1 + .20), (si + .12, zn1 + .20), (si + .12, zn1)], M_TAILLE, T)
            if (q + i) % 2 == 0:                                  # embrasure plongeante : appui en forte pente, fond de moellons
                hw, z0e, z1e = .45, ZW - .45, ZW + .95
                bloc(c0, cu - hw, peau); bloc(cu + hw, c1, peau)
                bloc(cu - hw, cu + hw, [(sk, zp), (sk, z0e), (se, z0e), (se, zp)])
                bloc(cu - hw, cu + hw, [(sk, z1e), (sk, gl(sk)), (se, zo), (se, z1e)])
                bloc(cu - hw, cu + hw, [(sk, z0e), (sk, z0e + .85), (se, z0e + .02)])
                noir(cu - .11, cu + .11, sk + .006, z0e + .88, z0e + 1.20, 1)
            else:                                                 # petit jour carré sous la rive
                hw, z0e, z1e = .16, ZW + .88, ZW + 1.28
                bloc(c0, cu - hw, peau); bloc(cu + hw, c1, peau)
                bloc(cu - hw, cu + hw, [(sk, zp), (sk, z0e), (se, z0e), (se, zp)])
                bloc(cu - hw, cu + hw, [(sk, z1e), (sk, gl(sk)), (se, zo), (se, z1e)])
                noir(cu - hw, cu + hw, sk + .006, z0e, z1e, 1)
            u = c1
        # chape de la bâtière : rives, crête et moellons affleurants de longueurs inégales
        for s0, s1, mat, h0, h1 in ((se - .34, se + .05, M_COURONNE, .05, .09), (sc + .22, se - .34, M_MUR, .015, .06),
                                    (si + .30, sc - .22, M_MUR, .015, .06), (si - .04, si + .30, M_COURONNE, .04, .08)):
            u = a0
            while u < a1 - .01:
                w = min(random.uniform(.45, 1.05), a1 - u); j = random.uniform(h0, h1)
                bloc(u + .006, u + w - .006, [(s0, gl(s0) - .03), (s0, gl(s0) + j), (s1, gl(s1) + j), (s1, gl(s1) - .03)], mat, K)
                u += w
        u = a0
        while u < a1 - .01:                                       # pierres de crête, à cheval sur les deux versants
            w = min(random.uniform(.50, .95), a1 - u); j = random.uniform(.03, .07)
            bloc(u + .006, u + w - .006, [(sc - .22, gl(sc - .22) - .03), (sc - .22, gl(sc - .22) + j), (sc, zc + j + .02), (sc + .22, gl(sc + .22) + j), (sc + .22, gl(sc + .22) - .03)], M_COURONNE, K)
            u += w
    return [x.objet(col) for x in (W, K, T)]


# ───────────────────────────── Guérite ─────────────────────────────
def guerite(col):
    """Guérite de l'éperon, d'après les photographies : plan en équerre posé sur les deux parapets, murs de pierre
    côté grève et en bout d'ailes, pans de bois dans l'angle rentrant (porte à judas au nord, panneau à jour à l'est),
    deux appentis de lauzes réunis par une noue (Gout), passage bas dans l'épaisseur du parapet."""
    random.seed(GRAINE + 2); lauzes(); chene()
    G, C, B = Maille("V40 • Guérite de l’éperon"), Maille("V40 • Guérite • couverture"), Maille("V40 • Guérite • pans de bois")
    c = BASTION[2]
    dE, nE, _ = repere(BASTION[1], BASTION[2]); dN, nN, _ = repere(BASTION[2], BASTION[3])
    ang = math.acos(max(-1, min(1, dE[0] * dN[0] + dE[1] * dN[1])))
    k = SAILLIE / math.cos(ang / 2); bis = un((nE[0] + nN[0], nE[1] + nN[1]))
    A = (c[0] + bis[0] * k, c[1] + bis[1] * k)                   # angle extérieur de l'éperon
    eo, es = dN, (-dE[0], -dE[1])                                # X vers l'ouest le long de la face nord, Y vers le sud
    P = lambda X, Y, z: (A[0] + eo[0] * X + es[0] * Y, A[1] + eo[1] * X + es[1] * Y, ZW + z)
    P2 = lambda X, Y: (A[0] + eo[0] * X + es[0] * Y, A[1] + eo[1] * X + es[1] * Y)
    O3, S3, UP = Vector((eo[0], eo[1], 0)), Vector((es[0], es[1], 0)), Vector((0, 0, 1))
    e, p, Dn, Ls = EPAISSEUR, EPAISSEUR + .02, G_X, G_Y    # les pans de bois affleurent le nu intérieur des parapets
    eo_, ew, esd, ov = .45, .30, .42, .15                        # murs côté grève, bout ouest, bout sud ; débord d'égout
    et = 1.60; z0 = 3.21; pt, cap = .72, .10                     # appui des pans de bois, égout, pente (LiDAR : tête des murs à 22,38 m)
    zA = lambda Y: z0 + pt * (p - Y); zB = lambda X: z0 + pt * (p - X)
    zt = zA(eo_) + cap
    zW = lambda Y: zt if Y <= eo_ else zA(Y) + cap               # rampant du mur ouest ; même loi pour le mur sud
    centre = Vector(P(1.0, 1.0, 2.6))
    def f(pts, mat=M_MUR, vers=None, M=G):
        M.face(pts, mat, vers=vers) if vers is not None else M.face(pts, mat, loin=centre)
    def noir(pts, vers): G.face(pts, M_NOIR, vers=vers)
    # murs côté grève, d'un seul jet depuis les corbeaux
    f([P(0, 0, H_ASSISE), P(Dn, 0, H_ASSISE), P(Dn, 0, zt), P(0, 0, zt)])
    f([P(0, 0, H_ASSISE), P(0, Ls, H_ASSISE), P(0, Ls, zt), P(0, 0, zt)])
    noir([P(1.25, -.012, et + .95), P(1.53, -.012, et + .95), P(1.53, -.012, et + 1.27), P(1.25, -.012, et + 1.27)], -S3)
    yj = p + .435                                                  # jour de l'est, dans l'axe de celui du panneau
    noir([P(-.012, yj - .17, et + .92), P(-.012, yj + .17, et + .92), P(-.012, yj + .17, et + 1.36), P(-.012, yj - .17, et + 1.36)], -O3)
    # bout ouest de l'aile nord : pignon en demi-croupe, jour carré
    f([P(Dn, 0, H_ASSISE), P(Dn, e, H_ASSISE), P(Dn, e, zW(e)), P(Dn, eo_, zt), P(Dn, 0, zt)])
    f([P(Dn, e, et - .28), P(Dn, p, et - .28), P(Dn, p, zW(p)), P(Dn, e, zW(e))])
    f([P(Dn - ew, p, et - .28), P(Dn, p, et - .28), P(Dn, p, zW(p)), P(Dn - ew, p, zW(p))])
    f([P(Dn - ew, eo_, zA(eo_) - .06), P(Dn - ew, p, zA(p) - .06), P(Dn - ew, p, zW(p)), P(Dn - ew, eo_, zt)], vers=-O3)
    noir([P(Dn + .012, .72, et + .92), P(Dn + .012, 1.00, et + .92), P(Dn + .012, 1.00, et + 1.20), P(Dn + .012, .72, et + 1.20)], O3)
    # bout sud de l'aile est
    f([P(0, Ls, H_ASSISE), P(e, Ls, H_ASSISE), P(e, Ls, zW(e)), P(eo_, Ls, zt), P(0, Ls, zt)])
    f([P(e, Ls, et - .28), P(p, Ls, et - .28), P(p, Ls, zW(p)), P(e, Ls, zW(e))])
    f([P(p, Ls - esd, et - .28), P(p, Ls, et - .28), P(p, Ls, zW(p)), P(p, Ls - esd, zW(p))])
    f([P(eo_, Ls - esd, zB(eo_) - .06), P(p, Ls - esd, zB(p) - .06), P(p, Ls - esd, zW(p)), P(eo_, Ls - esd, zt)], vers=-S3)
    f([P(p, Ls - esd, et), P(p - .5, Ls - esd, et), P(p - .5, Ls - esd, zW(p)), P(p, Ls - esd, zW(p))], vers=-S3)
    noir([P(.95, Ls + .012, et + 1.22), P(1.23, Ls + .012, et + 1.22), P(1.23, Ls + .012, et + 1.48), P(.95, Ls + .012, et + 1.48)], S3)
    # revers des murs hauts au-dessus des appentis
    f([P(eo_, eo_, zA(eo_) - .06), P(Dn - ew, eo_, zA(eo_) - .06), P(Dn - ew, eo_, zt), P(eo_, eo_, zt)], vers=S3)
    f([P(eo_, eo_, zB(eo_) - .06), P(eo_, Ls - esd, zB(eo_) - .06), P(eo_, Ls - esd, zt), P(eo_, eo_, zt)], vers=O3)
    # couronnements : dalles à plat sur les murs hauts, dalles en rampant sur les deux bouts
    def dalles(p0, p1, larg, lat, M_=M_COURONNE):
        p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; d = (p1 - p0) / L; u = 0.0
        while u < L - .01:
            w = min(random.uniform(.34, .62), L - u); h = random.uniform(.07, .10); j = random.uniform(0, .012)
            q0, q1 = p0 + d * (u + .005), p0 + d * (u + w - .005)
            bas = [q0 - lat * .03, q1 - lat * .03, q1 + lat * (larg + .03), q0 + lat * (larg + .03)]
            G.prisme([x + UP * j for x in bas], [x + UP * (j + h) for x in bas], M_)
            u += w
    dalles(P(Dn + .03, 0, zt), P(0, 0, zt), eo_, S3); dalles(P(0, eo_, zt), P(0, Ls + .03, zt), eo_, O3)
    dalles(P(Dn, eo_, zt), P(Dn, p + .03, zW(p)), ew, -O3); dalles(P(eo_, Ls, zt), P(p + .03, Ls, zW(p)), esd, -S3)
    # soubassement : nus intérieurs des deux parapets, passage bas à l'angle
    f([P(e, e, -.45), P(Dn - .10, e, -.45), P(Dn - .10, e, et - .28), P(e, e, et - .28)], vers=S3)
    yd0, yd1, zd0, zd1, pr = p + .30, p + .94, -.05, et - .28, 1.05
    for ya, yb, za, zb in ((e, yd0, -.45, zd1), (yd1, Ls - .10, -.45, zd1), (yd0, yd1, -.45, zd0)):
        f([P(e, ya, za), P(e, yb, za), P(e, yb, zb), P(e, ya, zb)], vers=O3)
    noir([P(e - pr, yd0, zd0), P(e - pr, yd1, zd0), P(e - pr, yd1, zd1), P(e - pr, yd0, zd1)], O3)
    f([P(e, yd0, zd0), P(e - pr, yd0, zd0), P(e - pr, yd0, zd1), P(e, yd0, zd1)], vers=S3)
    f([P(e, yd1, zd0), P(e - pr, yd1, zd0), P(e - pr, yd1, zd1), P(e, yd1, zd1)], vers=-S3)
    f([P(e, yd0, zd0), P(e - pr, yd0, zd0), P(e - pr, yd1, zd0), P(e, yd1, zd0)], M_TAILLE, vers=UP)
    f([P(e, yd0, zd1), P(e - pr, yd0, zd1), P(e - pr, yd1, zd1), P(e, yd1, zd1)], M_TAILLE, vers=-UP)
    # bandeau en encorbellement sous les pans de bois : longues pierres de taille
    def bandeau(q0, q1, lat):
        q0, q1 = Vector(q0), Vector(q1); L = (q1 - q0).length; d = (q1 - q0) / L; u = 0.0
        while u < L - .01:
            w = min(random.uniform(.55, 1.10), L - u); j = random.uniform(0, .02)
            a_, b_ = q0 + d * (u + .004), q0 + d * (u + w - .004)
            bas = [a_, b_, b_ + lat * (.10 + j), a_ + lat * (.10 + j)]
            G.prisme([x + UP * (ZW + et - .28) for x in bas], [x + UP * (ZW + et) for x in bas], M_TAILLE)
            u += w
    v0 = lambda X, Y: Vector((P2(X, Y)[0], P2(X, Y)[1], 0))
    bandeau(v0(e, e), v0(Dn, e), S3); bandeau(v0(e, e), v0(e, Ls), O3)
    # pans de bois
    def piece(a_, b_, larg, ep, vers, mat=M_CHENE):              # pièce de a à b, large de larg, saillante de ep
        a_, b_ = Vector(a_), Vector(b_); d = (b_ - a_).normalized(); lat = d.cross(vers).normalized() * larg / 2
        B.prisme([a_ - lat, a_ + lat, b_ + lat, b_ - lat], [a_ - lat + vers * ep, a_ + lat + vers * ep, b_ + lat + vers * ep, b_ - lat + vers * ep], mat)
    y1 = Ls - esd                                                 # panneau à jour, face à l'ouest
    f([P(p, p, et), P(p, y1, et), P(p, y1, z0), P(p, p, z0)], M_HOURDIS, vers=O3, M=B)
    for Y in (p + .06, p + .30, p + .57, y1 - .06): piece(P(p, Y, et), P(p, Y, z0), .11 if p + .1 < Y < y1 - .1 else .13, .045, O3, M_COLOMBE)
    piece(P(p, p, et + .06), P(p, y1, et + .06), .13, .06, O3, M_COLOMBE); piece(P(p, p, z0 - .07), P(p, y1, z0 - .07), .14, .07, O3, M_COLOMBE)
    for za in (et + .90, et + 1.36): piece(P(p, p + .30, za), P(p, p + .57, za), .08, .045, O3, M_COLOMBE)
    piece(P(p, p + .435, et + .12), P(p, p + .435, et + .86), .07, .04, O3, M_COLOMBE)
    B.face([P(p + .010, p + .355, et + .94), P(p + .010, p + .515, et + .94), P(p + .010, p + .515, et + 1.32), P(p + .010, p + .355, et + 1.32)], M_NOIR, vers=O3)
    x1 = Dn - ew                                                  # porte à judas, face au sud
    B.face([P(p, p, et), P(x1, p, et), P(x1, p, z0), P(p, p, z0)], M_NOIR, vers=S3)
    xq = p + .02
    while xq < x1 - .02:                                          # planches jointives de largeurs inégales
        w = min(random.uniform(.13, .19), x1 - .02 - xq); pr_ = .018 + random.uniform(0, .012)
        B.prisme([P(xq + .003, p, et + .02), P(xq + w - .003, p, et + .02), P(xq + w - .003, p + pr_, et + .02), P(xq + .003, p + pr_, et + .02)],
                 [P(xq + .003, p, z0 - .02), P(xq + w - .003, p, z0 - .02), P(xq + w - .003, p + pr_, z0 - .02), P(xq + .003, p + pr_, z0 - .02)], M_CHENE)
        xq += w
    xa, xb_ = p + .11, p + .71                                    # huisserie du vantail
    for X in (p + .05, x1 - .05): piece(P(X, p, et), P(X, p, z0), .10, .055, S3)
    piece(P(p, p, et + .06), P(x1, p, et + .06), .13, .065, S3); piece(P(p, p, z0 - .07), P(x1, p, z0 - .07), .14, .07, S3, M_COLOMBE)
    piece(P(xa - .05, p, et + 1.52), P(xb_ + .05, p, et + 1.52), .09, .06, S3)
    for q in range(4):                                            # grille de fer du judas
        piece(P(xa + .22 + q * .06, p + .034, et + 1.02), P(xa + .22 + q * .06, p + .034, et + 1.28), .015, .012, S3, M_FER)
        piece(P(xa + .19, p + .034, et + 1.05 + q * .065), P(xa + .43, p + .034, et + 1.05 + q * .065), .015, .012, S3, M_FER)
    piece(P(xb_ - .09, p + .034, et + .78), P(xb_ - .09, p + .034, et + .90), .03, .02, S3, M_FER)   # loquet
    piece(P(p + .05, p + .05, et), P(p + .05, p + .05, z0), .12, .05, (O3 + S3).normalized(), M_COLOMBE)      # poteau cornier
    # deux appentis de lauzes, noue de plomb, voliges sous le débord
    nA, nB = (S3 * pt + UP).normalized(), (O3 * pt + UP).normalized()
    ardoises(C, P(x1, p + ov, zA(p + ov)), P(p + ov, p + ov, zA(p + ov)), P(x1, eo_, zA(eo_)), P(eo_, eo_, zA(eo_)), nA, .22, .14)
    ardoises(C, P(p + ov, p + ov, zB(p + ov)), P(p + ov, y1, zB(p + ov)), P(eo_, eo_, zB(eo_)), P(eo_, y1, zB(eo_)), nB, .22, .14)
    h = Vector((0, 0, .045)); lat = (O3 - S3).normalized() * .11
    q0, q1 = Vector(P(p + ov, p + ov, zA(p + ov))) + h, Vector(P(eo_, eo_, zA(eo_))) + h
    C.face([q0 - lat, q0 + lat, q1 + lat, q1 - lat], M_PLOMB, vers=UP)
    C.face([P(p, p, z0 - .03), P(x1, p, z0 - .03), P(x1, p + ov, zA(p + ov) - .03), P(p + ov, p + ov, zA(p + ov) - .03)], M_CHENE, vers=-UP)
    C.face([P(p, p, z0 - .03), P(p, y1, z0 - .03), P(p + ov, y1, zB(p + ov) - .03), P(p + ov, p + ov, zB(p + ov) - .03)], M_CHENE, vers=-UP)
    # chaînes d'angle en granit gris
    T = Maille("V40 • Guérite • chaînes d’angle")
    E2_, S2_ = (eo[0], eo[1]), (es[0], es[1]); mE, mS = (-eo[0], -eo[1]), (-es[0], -es[1])
    chaine(T, P2(Dn, 0), S2_, mE, ZW + H_RIVE_EXT + .15, ZW + zt - .12, (.46, .26), M_TAILLE)
    chaine(T, P2(Dn, p), mE, mS, ZW + et + .02, ZW + zW(p) - .06, (.40, .24), M_TAILLE)
    chaine(T, P2(p, Ls), mE, mS, ZW + et + .02, ZW + zW(p) - .06, (.34, .22), M_TAILLE)
    chaine(T, P2(0, Ls), mS, E2_, ZW + H_RIVE_EXT + .15, ZW + zt - .12, (.46, .26), M_TAILLE)
    chaine(T, P2(0, 0), E2_, S2_, ZW - .40, ZW + zt - .12, (.50, .28), M_TAILLE)
    return [G.objet(col), C.objet(col), B.objet(col), T.objet(col)]


# ───────────────────────────── Mur du bastion ─────────────────────────────
def rempart(col):
    """Corps du bastion sur les droites relevées au LiDAR : mur d'aplomb, talus de pied, corbeaux à trois ressauts,
    canonnières, raccords aux deux courtines de la maquette."""
    random.seed(GRAINE + 3)
    W, K = Maille("V40 • Bastion • mur"), Maille("V40 • Bastion • corbeaux et chaînes")
    ring = [RACCORDS[0]] + BASTION + [RACCORDS[1]]
    zt, zm, z0 = ZW + H_ASSISE, 7.6, 2.6
    bas = []
    for i, q in enumerate(ring):                                  # pied du talus : contour décalé de 0,55 m
        if i in (0, len(ring) - 1):
            n = repere(ring[0], ring[1])[1] if i == 0 else repere(ring[-2], ring[-1])[1]; bas.append((q[0] + n[0] * .55, q[1] + n[1] * .55)); continue
        n0, n1 = repere(ring[i - 1], q)[1], repere(q, ring[i + 1])[1]; b = un((n0[0] + n1[0], n0[1] + n1[1]))
        k = .55 / max(.35, b[0] * n0[0] + b[1] * n0[1]); bas.append((q[0] + b[0] * k, q[1] + b[1] * k))
    for i in range(len(ring) - 1):
        a, b = ring[i], ring[i + 1]; d, n, L = repere(a, b); n3 = (n[0], n[1], 0); corps = 1 <= i <= 4
        haut = zt if corps else ZW + 1.05
        W.face([(a[0], a[1], zm), (b[0], b[1], zm), (b[0], b[1], haut), (a[0], a[1], haut)], M_MUR, vers=n3)
        W.face([(bas[i][0], bas[i][1], z0), (bas[i + 1][0], bas[i + 1][1], z0), (b[0], b[1], zm), (a[0], a[1], zm)], M_MUR, vers=(n[0], n[1], .2))
        P = lambda u, s, z, a=a, d=d, n=n: (a[0] + d[0] * u + n[0] * s, a[1] + d[1] * u + n[1] * s, z)
        if not corps:                                             # raccord : garde-corps bas dans le fil de la courtine
            g0 = .15
            W.prisme([P(g0, -.67, ZW - .2), P(L, -.67, ZW - .2), P(L, 0, ZW - .2), P(g0, 0, ZW - .2)], [P(g0, -.67, ZW + 1.05), P(L, -.67, ZW + 1.05), P(L, 0, ZW + 1.05), P(g0, 0, ZW + 1.05)], M_MUR)
            K.prisme([P(g0 - .02, -.72, ZW + 1.05), P(L + .02, -.72, ZW + 1.05), P(L + .02, .05, ZW + 1.05), P(g0 - .02, .05, ZW + 1.05)],
                     [P(g0 - .02, -.72, ZW + 1.14), P(L + .02, -.72, ZW + 1.14), P(L + .02, .05, ZW + 1.14), P(g0 - .02, .05, ZW + 1.14)], M_COURONNE)
            continue
        def bloc(u0, u1, profil, mat=M_PT):
            f0 = [P(u0, s_, z) for s_, z in profil]; f1 = [P(u1, s_, z) for s_, z in profil]
            c = sum((Vector(q) for q in f0 + f1), Vector()) / (2 * len(profil))
            for q in range(len(profil)):
                r = (q + 1) % len(profil); K.face([f0[q], f1[q], f1[r], f0[r]], mat, loin=c)
            K.face(f0, mat, loin=c); K.face(f1, mat, loin=c)
        nc = max(2, round((L - .5) / .62)); pas = (L - .5) / (nc - 1)
        for q in range(nc):                                       # corbeaux à trois ressauts en quart-de-rond
            u = .25 + pas * q; j = random.uniform(-.012, .012)
            for k in (1, 2, 3):
                pr = SAILLIE * k / 3 + j; zb_, zh = zt - .31 * (4 - k), zt - .31 * (3 - k)
                bloc(u - .15, u + .15, [(-.03, zb_), (pr - .11, zb_), (pr - .03, zb_ + .04), (pr, zb_ + .12), (pr, zh), (-.03, zh)])
            if q < nc - 1:                                        # vide du mâchicoulis entre deux corbeaux
                K.face([P(u + .15, .10, zt - .004), P(u + pas - .15, .10, zt - .004), P(u + pas - .15, SAILLIE - .08, zt - .004), P(u + .15, SAILLIE - .08, zt - .004)], M_NOIR, vers=(0, 0, -1))
        for fu, zc_ in {1: ((.55, 9.2),), 2: ((.30, 12.4), (.70, 8.6)), 3: ((.50, 9.0),), 4: ((.45, 12.0),)}[i]:   # canonnières
            u = L * fu
            K.face([P(u - .42, .012, zc_), P(u + .42, .012, zc_), P(u + .42, .012, zc_ + .42), P(u - .42, .012, zc_ + .42)], M_NOIR, vers=n3)
            for ua, ub, za, zb_ in ((u - .58, u - .42, zc_ - .14, zc_ + .56), (u + .42, u + .58, zc_ - .14, zc_ + .56), (u - .42, u + .42, zc_ + .42, zc_ + .58), (u - .42, u + .42, zc_ - .16, zc_)):
                bloc(ua, ub, [(-.02, za), (.03 + random.uniform(0, .015), za), (.03, zb_), (-.02, zb_)])
    for i in (2, 3, 4):                                           # chaînes d'angle
        c = ring[i]; chaine(K, c, un(v2(c, ring[i + 1])), un(v2(c, ring[i - 1])), 5.2, zt - .98, (.66, .38), M_PT)
    return [W.objet(col), K.objet(col)]


def hors_parapet(x, y):
    """Distance au-delà du nu extérieur du parapet neuf, sur la face où le point se projette ; négatif en dedans."""
    r = -99.0
    for i in range(len(BASTION) - 1):
        a, b = BASTION[i], BASTION[i + 1]; d, n, L = repere(a, b)
        u = (x - a[0]) * d[0] + (y - a[1]) * d[1]
        if (-BOUTS[0] if i == 0 else -3) <= u <= (L + BOUTS[1] if i == len(BASTION) - 2 else L + 3):
            r = max(r, (x - a[0]) * n[0] + (y - a[1]) * n[1] - SAILLIE)
    return r


def pavage(col, scene):
    """Le pavé de la maquette déborde le bastion relevé. Les faces qui dépassent le parapet neuf sont masquées et
    remplacées par une nappe posée sur l'ancien pavé, arrêtée sous le parapet."""
    from mathutils.bvhtree import BVHTree
    ob = scene.objects.get("Pavés et marches • réseau public")
    if ob is None or ob.type != 'MESH' or ob.data.library: return [], 0
    me, mw = ob.data, ob.matrix_world; V = [mw @ v.co for v in me.vertices]
    loin = {i for i, v in enumerate(V) if 17.6 < v.z < 18.4 and zone(v.x, v.y) and hors_parapet(v.x, v.y) > -.05}
    if not loin: return [], 0
    pris = {i for q in me.polygons if any(k in loin for k in q.vertices) for i in q.vertices}
    tombees = [q for q in me.polygons if any(k in pris for k in q.vertices)]
    ids = sorted({i for q in tombees for i in q.vertices}); rang = {i: k for k, i in enumerate(ids)}
    arbre = BVHTree.FromPolygons([V[i] for i in ids], [[rang[i] for i in q.vertices] for q in tombees])
    xs, ys = [V[i].x for i in ids], [V[i].y for i in ids]; pas = .5
    nx, ny = int((max(xs) - min(xs)) / pas) + 2, int((max(ys) - min(ys)) / pas) + 2
    def z(ix, iy):
        h = arbre.ray_cast(Vector((min(xs) + ix * pas, min(ys) + iy * pas, 30)), Vector((0, 0, -1)))
        return None if h[0] is None else h[0].z
    Z = [[z(ix, iy) for iy in range(ny)] for ix in range(nx)]
    N = Maille("V40 • Bastion • pavé repris")
    for ix in range(nx - 1):
        for iy in range(ny - 1):
            c = [Z[ix][iy], Z[ix + 1][iy], Z[ix + 1][iy + 1], Z[ix][iy + 1]]
            x0, y0 = min(xs) + ix * pas, min(ys) + iy * pas
            if None in c or hors_parapet(x0 + pas / 2, y0 + pas / 2) > -(EPAISSEUR - .40): continue
            N.face([(x0, y0, c[0] + .012), (x0 + pas, y0, c[1] + .012), (x0 + pas, y0 + pas, c[2] + .012), (x0, y0 + pas, c[3] + .012)], M_PAVE, vers=(0, 0, 1))
    g = ob.vertex_groups.get(MASQUE) or ob.vertex_groups.new(name=MASQUE); g.add(sorted(pris), 1.0, 'REPLACE')
    m = ob.modifiers.get(MASQUE) or ob.modifiers.new(MASQUE, 'MASK'); m.vertex_group = MASQUE; m.invert_vertex_group = True
    return ([N.objet(col)] if N.f else []), len(pris)


# ───────────────────────────── Ancien état ─────────────────────────────
def zone(x, y, marge=1.6):
    """Emprise du bastion de la maquette V39 : côté baie de la corde qui joint ses deux abouts, en deçà de ses quatre faces."""
    A = ANCIEN_BASTION; a = A[4]; d = un(v2(a, A[0]))
    if d[0] * (y - a[1]) - d[1] * (x - a[0]) < 0: return False
    for i in range(4):
        a, b = A[i], A[i + 1]; n = repere(a, b)[1]
        if (x - a[0]) * n[0] + (y - a[1]) * n[1] > marge: return False
    return True


def dans_bande(x, y):
    """Vrai dans l'emprise de l'ancien parapet : bande le long des quatre faces du mur de la maquette V39."""
    A = ANCIEN_BASTION
    for i in range(len(A) - 1):
        a, b = A[i], A[i + 1]; d, n, L = repere(a, b)
        u = (x - a[0]) * d[0] + (y - a[1]) * d[1]; s = (x - a[0]) * n[0] + (y - a[1]) * n[1]
        if -.9 <= u <= L + .9 and -1.24 <= s <= .97:
            if i == 0 and u < .0: continue
            if i == len(A) - 2 and u > L: continue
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
        elif ob.name in ("Tours de l'est • assises et embrasures", "Courtines • talus de fondation", "Courtines et mâchicoulis"):
            k = masquer(ob, lambda c: zone(c.x, c.y))                # corps, talus et corbeaux de l'ancien bastion
            if k: bilan[ob.name] = k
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
    obs = logis(col) + parapet(col) + guerite(col) + rempart(col)
    bilan = ancien_etat(scene)
    nappe, k = pavage(col, scene)
    if k: bilan["Pavés et marches • réseau public"] = k
    return obs + nappe, bilan


if __name__ == "__main__":
    obs, bilan = construire()
    print("V40 • Tour Boucle :", len(obs), "objets,", sum(len(o.data.polygons) for o in obs), "faces")
    for k, v in bilan.items(): print("   ", k, v)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        bpy.ops.wm.save_as_mainfile(filepath=args[0], compress=True)
        print("enregistré", args[0])
