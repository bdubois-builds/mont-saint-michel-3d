"""Habillage de la Grande Rue : pans de bois en encorbellement, mobilier de rue et guirlandes de fanions.

Utilisation, depuis une copie de travail contenant Traverse.blend :
    blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P Construction/Rue/rue.py -- Construction/Rue/rue.json Traverse-rue.blend
Plusieurs configurations peuvent se suivre avant le nom du fichier de sortie. Le fichier d'origine n'est jamais réécrit.
Sans nom en .blend, la scène est seulement construite (essai à blanc) et chaque journal est écrit à côté de sa configuration.

Les façades sont retrouvées par lancer de rayons sur la maquette. Les maisons traitées ont été choisies en
comparant les rendus aux photos Panoramax du 14 juillet 2024 (voir LIRE.md). Aucun pixel de photo n'est utilisé.

Clés d'une façade (liste "facades"). Les premières existaient déjà : nom, s + cote ("g"/"d") ou o + d (+ s_ref, z),
bois, torchis, limite [amont, aval], rdc, ressaut, encorbellement, trame, vitrage, niveaux (partage toute la hauteur
du mur en n étages), rehausse, type ("essentage"), graine, part_bois, part_torchis.

Le nom de "collection" peut dépasser 63 octets : la propriété de scène « Habillage • … » qui marque la configuration
appliquée est alors abrégée (cle_scene), ce qui faisait planter la version précédente.

Clés ajoutées par la relecture de la deuxième vague. Toutes sont optionnelles : une configuration qui n'en porte
aucune produit exactement la même géométrie et le même journal qu'avant.
    etages        nombre d'étages en bois à partir du plancher du premier. Le pan de bois s'arrête alors à
                  rdc + etages × h_etage au lieu de monter jusqu'à l'égout de la maquette (souvent plus haute que
                  la maison réelle). Sans cette clé, rien ne change : "niveaux" et la hauteur du mur décident.
    h_etage       hauteur d'un étage borné, en mètres (2,7 par défaut).
    haut          ce qui finit le mur au-dessus des étages bornés : "mur" (défaut, le mur d'origine de la maquette
                  reste visible au-dessus d'un petit toit d'ardoise), "ardoise" ou "essentes" (bardage jusqu'à
                  l'égout, qui se lit comme un comble ; "essentes" reprend la teinte "bois" de la façade).
    nu_haut       saillie de ce bardage haut par rapport au mur, en mètres (0,10 par défaut ; 0,40 s'il faut
                  couvrir un ressaut du mur d'origine).
    toit          montée du petit toit d'ardoise qui couvre la tête du pan de bois, en mètres (0,16 par défaut).
    lucarnes      nombre de petites baies dans le bardage haut (0 par défaut).
    eviter_baies  true : la tête des étages bornés glisse de ± 0,9 m au plus pour ne pas couper une fenêtre de la
                  maquette (objets « Baies… » et « Vitrage… » lus par rayons). Le journal dit le glissement, ou
                  "baie coupée" si aucune bande libre n'existe, et compte les rangs de baies sous la sablière basse.
                  Coût : 30 à 60 s de rayons par façade sur la maquette complète.
    potelets      nombre de potelets dans une travée pleine (1 par défaut ; 0 pour de grands panneaux, 2 ou 3 pour
                  un colombage serré).
    croix         part des allèges en croix de Saint-André (0,55 par défaut ; 0 aucune, 1 toutes).
    echarpes      "angles" (défaut : décharges obliques aux deux travées de rive), "aucune", "toutes" (une décharge
                  dans chaque travée pleine, en alternance).
    appuis        true : appui de fenêtre saillant et mouluré sous chaque baie.
    vitre         "sombre" ou une teinte "#rrggbb" : vitrage sombre et réfléchissant à la place de la grisaille
                  claire, qui se lisait comme un vitrage aveugle posé sur l'enduit.
    lambrequin    teinte "#rrggbb" : frise en dents de scie au pied d'un essentage (observée sur 011).
    rangs         pas des rangs d'un essentage, en mètres (0,17 par exemple) : chaque rang avance de 9 mm et porte
                  une ombre, sans quoi le bardage se lit comme un enduit taché. À employer avec "vitre".
Avec "etages", le journal de la façade gagne : etages, tete (altitude de la tête du bois), reste (mur au-dessus), haut.
Exemple, galerie d'un seul étage de 2,4 m : "etages": 1, "h_etage": 2.4, "haut": "mur".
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

    def dent(self, mat, u0, u1, z_haut, z_bas, d0, d1):
        """Dent d'un lambrequin : petit prisme triangulaire, pointe en bas."""
        i = self._mat(mat); um = (u0 + u1) / 2
        vs = [self.bm.verts.new(self._p(*c)) for c in ((u0, z_haut, d0), (u1, z_haut, d0), (um, z_bas, d0),
                                                      (u0, z_haut, d1), (u1, z_haut, d1), (um, z_bas, d1))]
        for q in ((3, 4, 5), (1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5), (0, 1, 4, 3)):
            f = self.bm.faces.new([vs[k] for k in q]); f.material_index = i
            for lp in f.loops:
                lp[self.uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)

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


def relever_baies(sonde, f, z_a, z_b, pas_u=.2, pas_z=.1):
    """Rangées du mur d'origine occupées par une baie de la maquette entre deux altitudes : liste de (z, colonnes touchées).
    Une baie est un impact sur un objet « Baies… » ou « Vitrage… » (menuiseries, encadrements et vitrages des maisons)."""
    a, n, L = f["a"], f["n"], f["L"]; t = Vector((n.y, -n.x, 0)); rangs = []; z = z_a
    while z <= z_b + 1e-6:
        k = 0; u = .1
        while u < L:
            r = sonde.rayon(Vector((a.x, a.y, z)) + t * u + n * 1.2, -n, 2.2)
            if r and r[2] and r[2].name.startswith(("Baies", "Vitrage")):
                k += 1
            u += pas_u
        rangs.append((z, k)); z += pas_z
    return rangs


def borner_etages(sonde, f, spec):
    """Altitude de la tête des étages en bois quand la clé "etages" les borne, et ce que le relevé des baies en dit."""
    z0 = f["sol"] + spec.get("rdc", 3.15); z1 = f["haut"] + spec.get("rehausse", 0.)
    zn = z0 + spec["etages"] * spec.get("h_etage", 2.7); toit = spec.get("toit", .16); note = {}
    if zn > z1 - .45:                                     # il ne reste rien à finir : tout le mur est en bois
        return z1, dict(etages=spec["etages"], tete="égout de la maquette")
    zt = zn
    if spec.get("eviter_baies"):
        rangs = relever_baies(sonde, f, min(z0 - .5, zn - 1.0), zn + 1.0 + toit)
        def libre(c):
            return all(k == 0 for z, k in rangs if c - .1 <= z <= c + toit + .05)
        essais = [zn] + [zn + sg * .1 * q for q in range(1, 10) for sg in (-1, 1)]
        zt = next((c for c in essais if z0 + 1.9 <= c <= z1 - .45 and libre(c)), None)
        note["glissement"] = round(zt - zn, 2) if zt is not None else "baie coupée"
        note["baies_au_pied"] = sum(1 for z, k in rangs if z0 - .45 <= z <= z0 + .13 and k)
        zt = zn if zt is None else zt
    note.update(etages=spec["etages"], tete=round(zt, 2), reste=round(z1 - zt, 2), haut=spec.get("haut", "mur"))
    return zt, note


def vitre_sombre(couleur):
    """Vitrage vu de la rue en plein jour : sombre et réfléchissant, sans transparence."""
    couleur = "#0c1014" if couleur in (True, "sombre") else couleur
    nom = "Rue • vitre " + couleur; m = bpy.data.materials.get(nom)
    if not m:
        m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = teinte(couleur); b.inputs["Roughness"].default_value = .07
        m.diffuse_color = teinte(couleur)
    return m


def pan_de_bois(coll, nom, f, spec, mats):
    """Étages à pans de bois posés devant le mur existant, du plancher du premier à l'égout, ou sur le nombre
    d'étages que borne la clé "etages". Sans clé nouvelle, la suite des appels est celle de la première vague."""
    rng = random.Random(spec.get("graine", nom))
    bois, torchis, verre, ardoise = mats
    L = f["L"]; z0 = f["sol"] + spec.get("rdc", 3.15); z1 = f["haut"] + spec.get("rehausse", 0.)
    if L < 1.6 or z1 - z0 < 1.9:
        return None
    if spec.get("etages"):
        zt = f.get("z_bois", z1); n = spec["etages"]
    else:
        zt = z1; n = spec.get("niveaux") or max(1, round((z1 - z0) / 2.75))
    h = (zt - z0) / n
    g = Peau(f["a"], f["n"], L)
    enc0 = spec.get("encorbellement", .28); pas = spec.get("ressaut", .14); ep = .045
    essente = spec.get("type") == "essentage"                # bardage de bardeaux : ni poteaux ni décharges apparents
    potelets = spec.get("potelets", 1); p_croix = spec.get("croix", .55); echarpes = spec.get("echarpes", "angles")
    trame = max(2, round(L / spec.get("trame", 1.15)))
    axes = [.09 + (L - .18) * i / trame for i in range(trame + 1)]
    for k in range(n):
        zb = z0 + k * h; zh = zb + h; d = enc0 + k * pas
        g.boite(torchis, 0, L, zb, zh, -.06, d)                                  # hourdis clair
        g.boite(bois, -.05, L + .05, zb - .11, zb + .13, -.02, d + ep + .02, "h")  # sablière de chambrée
        g.boite(bois, -.03, L + .03, zb - .17, zb - .11, -.02, d * .55, "h")       # moulure d'entretoise
        for u in axes:
            g.console(bois, u, zb - .11, .13, .34 if k == 0 else .22, -.02 if k == 0 else d - pas + ep - .01, d + ep)
        if k == 0 and spec.get("lambrequin"):                                     # frise en dents de scie sous le bardage
            frise = variante("Village  •  Bois ancien", "Rue • lambrequin " + spec["lambrequin"], spec["lambrequin"], .8)
            nd = max(4, round(L / .21)); g.boite(frise, 0, L, zb - .2, zb - .13, d + ep + .02, d + ep + .045, "h")
            for q in range(nd):
                g.dent(frise, L * q / nd, L * (q + 1) / nd, zb - .2, zb - .37, d + ep + .02, d + ep + .045)
        if spec.get("rangs"):                                                     # rangs de bardeaux ou de clins en léger relief
            pr = spec["rangs"]; nr = max(1, int((zh - .15 - zb - .13) / pr))
            for q in range(nr):
                zr = zb + .13 + q * pr; g.boite(torchis, 0, L, zr, zr + pr * .45, d, d + .009)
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
                if spec.get("appuis"):                                            # appui saillant et sa moulure
                    g.boite(bois, A - .1, B + .1, appui - .02, appui + .05, d + ep, d + ep + .085, "h")
                    g.boite(bois, A - .07, B + .07, appui - .075, appui - .02, d + ep, d + ep + .045, "h")
                if essente:
                    for ub in (A - .03, B + .03):
                        g.boite(bois, ub - .03, ub + .03, appui - .05, linteau + .05, d, d + ep)
                elif rng.random() < p_croix:                                      # croix de Saint-André en allège
                    g.bande(bois, A, zb + .13, B, appui - .055, .07, d, d + ep - .012)
                    g.bande(bois, B, zb + .13, A, appui - .055, .07, d, d + ep - .012)
                else:
                    um = (A + B) / 2; g.boite(bois, um - .04, um + .04, zb + .13, appui - .055, d, d + ep - .012)
            elif not essente:
                if (bout and echarpes == "angles") or echarpes == "toutes":       # décharge oblique
                    (ua, ub) = (A, B) if (i == 0 if echarpes == "angles" else i % 2 == 0) else (B, A)
                    g.bande(bois, ub, zb + .13, ua, zh - .15, .085, d, d + ep - .01)
                elif potelets == 1:
                    um = (A + B) / 2; g.boite(bois, um - .04, um + .04, zb + .13, zh - .15, d, d + ep - .012)
                else:
                    for q in range(1, potelets + 1):
                        um = A + (B - A) * q / (potelets + 1)
                        g.boite(bois, um - .04, um + .04, zb + .13, zh - .15, d, d + ep - .012)
            um = (A + B) / 2
            if not essente:
                g.boite(bois, um - .035, um + .035, linteau + .055, zh - .15, d, d + ep - .014)  # potelet d'imposte
        for u_bord, sens in ((0., -1), (L, 1)):                                   # poteaux corniers en retour
            g.boite(bois, min(u_bord, u_bord + sens * ep), max(u_bord, u_bord + sens * ep), zb - .11, zh, -.02, d + ep)
    dh = enc0 + (n - 1) * pas; toit = spec.get("toit", .16)
    if zt < z1 and spec.get("haut") in ("ardoise", "essentes"):
        # Le mur de la maquette dépasse les étages observés : un bardage le couvre jusqu'à l'égout et se lit comme un comble.
        peau = torchis if spec["haut"] == "essentes" and essente else ardoise
        if spec["haut"] == "essentes" and not essente:
            peau = variante("Bardeaux gris • efflorescences et lichens", "Rue • essentes " + spec["bois"], spec["bois"], .45)
        da = spec.get("nu_haut", .1)
        g.pente(ardoise, -.08, L + .08, zt + toit, zt - .04, da - .02, dh + ep + .14)   # coyau au-dessus du pan de bois
        g.boite(peau, 0, L, zt, z1, -.06, da)
        g.boite(bois, -.02, L + .02, z1 - .12, z1, da, da + .05, "h")                   # planche de rive sous l'égout
        nl = spec.get("lucarnes", 0); bas = zt + toit + .35
        if nl and z1 - bas > 1.35:
            hl = min(1.05, z1 - bas - .45); zl = bas + (z1 - .25 - bas - hl) / 2
            for q in range(nl):
                um = L * (q + .5) / nl
                g.boite(verre, um - .32, um + .32, zl, zl + hl, da, da + .012)
                g.boite(bois, um - .008, um + .008, zl, zl + hl, da + .012, da + .03)
                g.boite(bois, um - .32, um + .32, zl + hl * .5 - .012, zl + hl * .5 + .012, da + .012, da + .028, "h")
                for ub in (um - .36, um + .36):
                    g.boite(bois, ub - .04, ub + .04, zl - .05, zl + hl + .05, da, da + .05)
                g.boite(bois, um - .44, um + .44, zl - .07, zl, da, da + .09, "h")
                g.boite(bois, um - .4, um + .4, zl + hl, zl + hl + .07, da, da + .06, "h")
        g.pente(ardoise, -.08, L + .08, z1 + .16, z1 - .04, -.06, da + .14)
    else:
        g.pente(ardoise, -.08, L + .08, zt + toit, zt - .04, -.06, dh + ep + .14)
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
def cle_scene(nom_coll):
    """Nom de la propriété de scène qui marque une configuration appliquée. Blender limite ces noms à 63 octets UTF-8 :
    au-delà, le nom est coupé sur un caractère entier et suivi d'une empreinte courte, pour rester unique."""
    cle = "Habillage • " + nom_coll; octets = cle.encode("utf-8")
    if len(octets) <= 63:
        return cle
    import hashlib
    return octets[:54].decode("utf-8", "ignore").rstrip() + " " + hashlib.md5(octets).hexdigest()[:8]


def appliquer(scene, chemin_config):
    cfg = json.load(open(chemin_config)); base = os.path.dirname(os.path.abspath(chemin_config))
    axe = charger_axe(os.path.join(base, cfg.get("axe", "axe_grande_rue.json")))
    DOSSIERS_KIT[:] = [os.path.join(base, "kit")]
    nom_coll = cfg.get("collection", COLLECTION)
    # Un nom de plus de 63 octets est tronqué par Blender : la collection ne se retrouve plus par son nom, la clé de scène si.
    if nom_coll in bpy.data.collections or (len(nom_coll.encode("utf-8")) > 63 and scene.get(cle_scene(nom_coll))):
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
        if f and e.get("etages"):                                    # étages bornés : la tête se décide sur le mur d'origine
            f["z_bois"], f["note"] = borner_etages(sonde, f, e)
        plans.append((e, f))
    for e, f in plans:
        if not f:
            journal.append(dict(facade=e["nom"], etat="mur introuvable")); continue
        bois = variante("Village  •  Bois ancien", "Rue • pan de bois " + e["bois"], e["bois"], e.get("part_bois", .72))
        if e.get("type") == "essentage":
            torchis = variante("Bardeaux gris • efflorescences et lichens", "Rue • essentes " + e["bois"], e["bois"], e.get("part_torchis", .45))
        else:
            torchis = variante("Village  •  Enduit de chaux", "Rue • hourdis " + e["torchis"], e["torchis"], e.get("part_torchis", .8))
        ob = pan_de_bois(coll, e["nom"], f, e, (bois, torchis, vitre_sombre(e["vitre"]) if e.get("vitre") else verre, ardoise))
        journal.append(dict(facade=e["nom"], mur=f["objet"], longueur=round(f["L"], 2), sol=round(f["sol"], 2), egout=round(f["haut"], 2),
                            a=[round(c, 2) for c in f["a"]], normale=[round(c, 3) for c in f["n"]],
                            triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons) if ob else 0, etat="construit" if ob else "trop petit"))
        if f.get("note"):
            journal[-1].update(f["note"])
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
    scene[cle_scene(nom_coll)] = True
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
