"""Versant ouest : compléments d'après photos. Appelé par rue.py (clé "modules" de rue-ouest.json).

1. Souches de cheminée du logis des Fanils (objet « 107   Maison ») : la maquette n'en porte aucune sur le grand logis,
   les photos Commons en montrent quatre (deux à chaque pignon). Nombre et place aux pignons : observés ; section,
   hauteur et chaperon : interprétés.
2. Épi de faîtage en fer et girouette sur le cône du moulin de la tour Gabriel : la tige est visible sur les photos
   Commons (2015, 2022) ; le dessin de la girouette est interprété.
3. Vantaux de chêne ouverts contre les piédroits, à l'entrée sud du passage voûté du logis des Fanils
   (Cours des Fanils) : interprétation de la première vague. Construits seulement si la clé "vantaux" est présente :
   la deuxième vague (zone fanils) les a reportés à la porte du corps de garde, d'après photos.

Chaque ouvrage se cale par lancers de rayons sur la maquette d'origine. Rien n'est supprimé ni masqué.
"""
import bpy, bmesh, os, math, json
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))


def mat(nom, defaut, metal=0., rug=.6):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = bpy.data.materials.get("Ouest • " + nom)
    if m: return m
    m = bpy.data.materials.new("Ouest • " + nom); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*defaut, 1.)
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rug; m.diffuse_color = (*defaut, 1.)
    return m


def objet(coll, nom, bm, mats):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); return ob


def boite(bm, c, ax, ay, az, dx, dy, dz, mi=0):
    """Pavé centré en c, axes ax ay az (vecteurs unitaires), demi-dimensions dx dy dz."""
    vs = [bm.verts.new(c + ax * sx * dx + ay * sy * dy + az * sz * dz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f]).material_index = mi


def cylindre(bm, a, b, r, n=10, mi=0):
    d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
    ra = [bm.verts.new(a + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r) for k in range(n)]
    rb = [bm.verts.new(b + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r) for k in range(n)]
    for k in range(n):
        bm.faces.new((ra[k], ra[(k + 1) % n], rb[(k + 1) % n], rb[k])).material_index = mi
    bm.faces.new(list(reversed(ra))).material_index = mi; bm.faces.new(rb).material_index = mi


def bas(scene, dg, x, y, z0=60., d=80.):
    h, loc, n, idx, ob, _ = scene.ray_cast(dg, Vector((x, y, z0)), Vector((0, 0, -1)), distance=d)
    return (loc.z, ob.name) if h else (None, None)


def cheminees(scene, dg, coll, c):
    A, B = Vector(c["faitage"][0]), Vector(c["faitage"][1]); d = (B - A); L = d.length; d.normalize()
    n = Vector((-d.y, d.x, 0)); z = Vector((0, 0, 1))
    pierre = mat("Village  •  Pierre taillée", (.55, .52, .47)); moellon = mat("Village  •  Moellons de granit", (.42, .40, .37))
    bm = bmesh.new(); j = []
    for u, v in c["souches"]:
        p = A + d * (u * L) + n * v
        demi_l, demi_e = c.get("largeur", 1.3) / 2, c.get("epaisseur", .6) / 2
        zs = [bas(scene, dg, *(p + d * sx * demi_l + n * sy * demi_e).xy)[0] for sx in (-1, 1) for sy in (-1, 1)]
        zs = [q for q in zs if q is not None]
        if not zs: j.append(dict(ouvrage="souche", u=u, etat="toit introuvable")); continue
        zs.sort(); z0 = (zs[1] if len(zs) > 1 else zs[0]) - .15; zt = max(zs) + c.get("hauteur", 1.7)
        boite(bm, Vector((p.x, p.y, (z0 + zt) / 2)), d, n, z, demi_l, demi_e, (zt - z0) / 2, 1)
        boite(bm, Vector((p.x, p.y, zt + .07)), d, n, z, demi_l + .08, demi_e + .08, .07, 0)          # chaperon
        boite(bm, Vector((p.x, p.y, zt - .45)), d, n, z, demi_l + .04, demi_e + .04, .05, 0)          # bandeau
        j.append(dict(ouvrage="souche de cheminée", pos=[round(p.x, 2), round(p.y, 2)], pied=round(z0, 2), tete=round(zt + .14, 2), etat="construit"))
    ob = objet(coll, "Fanils • souches de cheminée du logis", bm, [pierre, moellon])
    for e in j: e["triangles"] = sum(len(f.vertices) - 2 for f in ob.data.polygons)
    return j


def girouette(scene, dg, coll, c):
    x, y = c["axe"]; zt, nom = bas(scene, dg, x, y)
    if zt is None: return [dict(ouvrage="girouette", etat="cône introuvable")]
    fer = mat("L’atelier • fer", (.02, .02, .022), .85, .55)
    bm = bmesh.new(); a = Vector((x, y, zt - .05)); h = c.get("hauteur", 1.6)
    cylindre(bm, a, a + Vector((0, 0, h)), .025, 8)
    for k, zz in enumerate((.35, .5)):                                         # deux bagues
        cylindre(bm, a + Vector((0, 0, zz)), a + Vector((0, 0, zz + .06)), .055 - .01 * k, 10)
    croix = a + Vector((0, 0, .8))                                             # croisillon des points cardinaux
    for dx, dy in ((1, 0), (0, 1)):
        cylindre(bm, croix - Vector((dx, dy, 0)) * .3, croix + Vector((dx, dy, 0)) * .3, .01, 6)
    az = math.radians(c.get("cap", 250.)); u = Vector((math.sin(az), math.cos(az), 0))
    f = a + Vector((0, 0, 1.15))                                               # fanion de la girouette
    boite(bm, f + u * .27, u, Vector((-u.y, u.x, 0)), Vector((0, 0, 1)), .25, .006, .12)
    boite(bm, f - u * .12, u, Vector((-u.y, u.x, 0)), Vector((0, 0, 1)), .12, .004, .015)
    ob = objet(coll, "Tour Gabriel • épi et girouette", bm, [fer])
    return [dict(ouvrage="épi et girouette", support=nom, pied=round(zt, 2), tete=round(zt + h, 2), triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit")]


def vantaux(scene, dg, coll, c, rue):
    axe = rue.charger_axe(os.path.join(ICI, c["axe"]))
    s = c["s_min"]; ent = None
    while s < c["s_max"]:                                                      # première station sous la voûte
        p, t = rue.station(axe, s)
        h, loc, _, _, ob, _ = scene.ray_cast(dg, p + Vector((0, 0, 1.5)), Vector((0, 0, 1)), distance=12)
        if h and ob.name.startswith(c["objet"]) and loc.z - p.z < c.get("plafond_max", 9.): ent = (s, p, t, loc.z); break
        s += .1
    if not ent: return [dict(ouvrage="vantaux", etat="voûte introuvable")]
    s, p, t, plafond = ent; t = Vector((t.x, t.y, 0)).normalized(); g = Vector((-t.y, t.x, 0)); z = Vector((0, 0, 1))
    bois = mat("Village  •  Bois ancien", (.25, .17, .1)); fer = mat("L’atelier • fer", (.02, .02, .022), .85, .55)
    bm = bmesh.new(); j = []; H = c.get("hauteur", 3.4)
    for cote in (1, -1):
        o = p + t * .6 + Vector((0, 0, 1.2))
        h, loc, nor, _, ob, _ = scene.ray_cast(dg, o, g * cote, distance=4)
        if not h: j.append(dict(ouvrage="vantail", cote=cote, etat="piédroit introuvable")); continue
        sol = rue.Sonde(scene).sol(Vector((loc.x, loc.y, p.z)))
        L = c.get("largeur", 1.6); ep = .08
        base = Vector((loc.x, loc.y, sol)) - g * cote * (ep / 2 + .03) + t * (c.get("retrait", .35) - .6 + L / 2)
        boite(bm, base + z * H / 2, t, g, z, L / 2, ep / 2, H / 2, 0)
        for k in range(5):                                                     # couvre-joints verticaux
            boite(bm, base + t * (-L / 2 + .16 + k * (L - .32) / 4) + z * H / 2 - g * cote * (ep / 2 + .012), t, g, z, .045, .012, H / 2 - .05, 0)
        for zz in (.45, H / 2, H - .45):                                       # pentures
            boite(bm, base + z * zz - g * cote * (ep / 2 + .03), t, g, z, L / 2 - .05, .008, .035, 1)
        j.append(dict(ouvrage="vantail ouvert", cote="g" if cote > 0 else "d", s=round(s, 1), support=ob.name, sol=round(sol, 2), etat="construit"))
    ob = objet(coll, "Fanils • vantaux du passage", bm, [bois, fer])
    for e in j: e["plafond"] = round(plafond, 2); e["triangles"] = sum(len(f.vertices) - 2 for f in ob.data.polygons)
    return j


def construire(scene, cfg, coll, rue):
    dg = bpy.context.evaluated_depsgraph_get(); c = cfg["ouest"]; j = []
    j += cheminees(scene, dg, coll, c["cheminees"])
    j += girouette(scene, dg, coll, c["girouette"])
    if "vantaux" in c:                                                         # retirés par la zone fanils (deuxième vague), voir note_vantaux
        j += vantaux(scene, dg, coll, c["vantaux"], rue)
    return j
