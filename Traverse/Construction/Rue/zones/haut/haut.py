"""Ouvrages propres à la Grande Rue haute : mains courantes en fer le long des volées de marches
et auvent d'ardoise sous un pan de bois. Appelé par rue.py (clé "modules" de rue-haut.json).

Chaque ouvrage est retrouvé par lancer de rayons sur la maquette : le mur donne la ligne, le sol donne le profil.
Rien n'est supprimé ni masqué dans la scène. Les positions viennent des photos Panoramax du 14 juillet 2024
(t122 à t127), le dessin des ferronneries est une interprétation sobre.
"""
import bpy, bmesh, os
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))


def fer():
    """Matériau de fer du projet s'il existe, sinon un fer forgé sombre."""
    for m in bpy.data.materials:
        if m.name.startswith("Bourg") and m.name.rstrip().endswith("Fer"):
            return m
    m = bpy.data.materials.get("Rue haute • fer forgé")
    if not m:
        m = bpy.data.materials.new("Rue haute • fer forgé"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (.012, .012, .013, 1.); b.inputs["Metallic"].default_value = .85
        b.inputs["Roughness"].default_value = .58; m.diffuse_color = (.02, .02, .02, 1.)
    return m


def barre(bm, a, b, ep):
    """Barre de section carrée entre deux points."""
    d = b - a
    if d.length < 1e-4:
        return
    d.normalize(); haut = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))
    x = d.cross(haut).normalized() * ep / 2; y = x.cross(d).normalized() * ep / 2
    vs = [bm.verts.new(p + x * sx + y * sy) for p in (a, b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[k] for k in q])


def ligne_de_mur(rue, sonde, axe, e, h_rayon):
    """Points au pied d'un mur, à l'écart demandé, pour des abscisses régulières. Renvoie (point au sol, support)."""
    pts = []; s = e["s0"]
    while s <= e["s1"] + 1e-6:
        p, t = rue.station(axe, s); d = rue.cote(t, e["cote"]); sol = sonde.sol(p)
        r = sonde.mur(Vector((p.x, p.y, sol + h_rayon)), d, e.get("portee", 6.))
        if r:
            q = r[0] + r[1] * e.get("ecart", .3)
            q.z = sonde.sol(Vector((q.x, q.y, sol)), haut=1.8, bas=3.0)
            pts.append((q, r[2].name if r[2] else None, r[1]))
        s += e.get("pas", 1.2)
    return pts


def main_courante(rue, sonde, axe, coll, e):
    pts = ligne_de_mur(rue, sonde, axe, e, e.get("h_rayon", .6))
    if len(pts) < 2:
        return dict(main_courante=e["nom"], etat="mur introuvable")
    h = e.get("h", .92); bm = bmesh.new(); tetes = []
    for q, _, _ in pts:
        tete = q + Vector((0, 0, h)); tetes.append(tete)
        barre(bm, q - Vector((0, 0, .05)), tete, .034)                              # potelet scellé dans la marche
        barre(bm, tete - Vector((0, 0, .012)), tete + Vector((0, 0, .03)), .05)       # petit pommeau
    for a, b in zip(tetes, tetes[1:]):
        barre(bm, a, b, .042)                                                       # lisse haute, droite entre deux potelets
        if e.get("lisse", True):
            barre(bm, a - Vector((0, 0, h * .48)), b - Vector((0, 0, h * .48)), .026)  # lisse basse
    for bout, voisin in ((tetes[0], tetes[1]), (tetes[-1], tetes[-2])):               # retour de la lisse aux deux bouts
        v = (bout - voisin); v.z = 0
        if v.length > 1e-6:
            barre(bm, bout, bout + v.normalized() * .16 - Vector((0, 0, .10)), .042)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Main courante   ·   " + e["nom"]); bm.to_mesh(me); tri = sum(len(f.verts) - 2 for f in bm.faces); bm.free()
    me.materials.append(fer())
    ob = bpy.data.objects.new(me.name, me); coll.objects.link(ob)
    ob["msm_source"] = "position d’après photos Panoramax 2024, ferronnerie dessinée pour la visite"
    lon = sum((b - a).length for a, b in zip(tetes, tetes[1:]))
    return dict(main_courante=e["nom"], potelets=len(pts), longueur=round(lon, 2), triangles=tri,
                supports=sorted({s for _, s, _ in pts if s}), z=[round(pts[0][0].z, 2), round(pts[-1][0].z, 2)], etat="construit")


def auvent(rue, sonde, axe, coll, e):
    """Égout d'ardoise porté par des aisseliers, entre le rez-de-chaussée de pierre et l'étage à pans de bois.
    Le nu du mur est le plan le plus fréquent des impacts (les embrasures de portes sont écartées), la hauteur
    est prise sous les consoles du pan de bois nommé par la clé "facade"."""
    touches = []; N = 8
    for k in range(N + 1):
        s = e["s0"] + (e["s1"] - e["s0"]) * k / N; p, t = rue.station(axe, s); sol = sonde.sol(p)
        for hr in (1.2, 1.9, 2.4):
            r = sonde.mur(Vector((p.x, p.y, sol + hr)), rue.cote(t, e["cote"]), e.get("portee", 6.))
            if r:
                touches.append(r)
    prefixe = "Pan de bois   ·   "                                   # Blender tronque les noms à 63 octets
    pan = next((o for o in coll.objects if o.name.startswith(prefixe) and e["facade"].startswith(o.name[len(prefixe):].rstrip())), None)
    if len(touches) < 6 or not pan:
        return dict(auvent=e["nom"], etat="mur ou pan de bois introuvable", impacts=len(touches))
    n = Vector((0, 0, 0))
    for r in touches:
        n += r[1]
    n.z = 0; n.normalize(); t = Vector((n.y, -n.x, 0)); ref = touches[0][0]
    ecarts = sorted((r[0] - ref).dot(n) for r in touches); nu = ecarts[int(len(ecarts) * .7)]
    us = [(r[0] - ref).dot(t) for r in touches if abs((r[0] - ref).dot(n) - nu) < .25]
    if len(us) < 4:
        return dict(auvent=e["nom"], etat="façade non plane", ecarts=[round(v, 2) for v in ecarts[::3]])
    u0, u1 = min(us), max(us); L = u1 - u0; a = ref + t * u0 + n * nu
    bas_consoles = min(v.co.z for v in pan.data.vertices)          # dessous des consoles du premier étage
    sail = e.get("saillie", .6); chute = e.get("chute", .26); z = bas_consoles - .03 - chute
    bois = rue.variante("Village  •  Bois ancien", "Rue • pan de bois " + e["bois"], e["bois"], e.get("part_bois", .72))
    ardoise = bpy.data.materials.get("Toitures du bourg • ardoise et lichens") or bois
    g = rue.Peau(a, n, L)
    g.pente(ardoise, -.12, L + .12, z + chute, z, .0, sail, ep=.05)
    g.boite(bois, -.1, L + .1, z - .09, z, sail - .1, sail - .02, "h")                 # chevron de rive
    g.boite(bois, -.1, L + .1, z + chute - .14, z + chute - .05, .0, .09, "h")         # lambourde contre le mur
    k = max(2, round(L / 1.5)); axes = [.12 + (L - .24) * i / k for i in range(k + 1)]
    for u in axes:                                                                   # aisseliers puis chevrons
        g._faces([(u - .045, z - .62, .0), (u + .045, z - .62, .0), (u + .045, z - .5, .0), (u - .045, z - .5, .0),
                  (u - .045, z - .09, sail - .16), (u + .045, z - .09, sail - .16), (u + .045, z - .02, sail - .06), (u - .045, z - .02, sail - .06)], bois, "v")
        g._faces([(u - .04, z + chute - .14, .0), (u + .04, z + chute - .14, .0), (u + .04, z + chute - .05, .0), (u - .04, z + chute - .05, .0),
                  (u - .04, z - .09, sail - .04), (u + .04, z - .09, sail - .04), (u + .04, z, sail - .04), (u - .04, z, sail - .04)], bois, "h")
    ob = g.objet("Auvent   ·   " + e["nom"], coll)
    ob["msm_source"] = "auvent observé sur la photo Panoramax t127 du 14 juillet 2024, charpente dessinée pour la visite"
    sols = [sonde.sol(rue.station(axe, s)[0]) for s in (e["s0"], e["s1"])]
    return dict(auvent=e["nom"], longueur=round(L, 2), z_rive=round(z, 2), passage=[round(z - v, 2) for v in sols], impacts=len(touches),
                supports=sorted({r[2].name for r in touches if r[2]}), triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit")


def massif(rue, sonde, axe, coll, cfg, e, i):
    """Plante de jardin posée derrière un mur de clôture, sur la terrasse qu'il retient, pour qu'elle dépasse du couronnement."""
    p, t = rue.station(axe, e["s"]); sol = sonde.sol(p)
    r = sonde.mur(Vector((p.x, p.y, sol + e.get("h_rayon", .6))), rue.cote(t, e["cote"]), e.get("portee", 4.))
    if not r:
        return dict(massif=e["glb"], s=e["s"], etat="mur introuvable")
    q = r[0] - r[1] * e.get("recul", .65)
    bas = sonde.rayon(Vector((q.x, q.y, sol + e.get("depart", 3.2))), Vector((0, 0, -1)), e.get("depart", 3.2) + 2.5)
    if not bas or bas[0].z - sol < e.get("terrasse_min", .35) or (bas[2] and bas[2].name.startswith(("Arbre", "Modèle", "Limbe"))):
        return dict(massif=e["glb"], s=e["s"], etat="pas de terrasse derrière le mur", touche=bas[2].name if bas and bas[2] else None,
                    dessus_du_pave=round(bas[0].z - sol, 2) if bas else None)
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    gab = rue.importer_gabarit(e["glb"], cfg["kit"][e["glb"]], gabarits)
    rue.poser(coll, gab, f"{e['glb']} • jardin {i:02d}", Vector((q.x, q.y, bas[0].z)), r[1], e.get("angle", (i * 37) % 50 - 25))
    return dict(massif=e["glb"], s=e["s"], pos=[round(q.x, 2), round(q.y, 2), round(bas[0].z, 2)], mur=r[2].name if r[2] else None,
                terrasse=bas[2].name if bas[2] else None, dessus_du_pave=round(bas[0].z - sol, 2), etat="posé")


def pignon(rue, sonde, axe, coll, e):
    """Pointe de pignon bardée d'essentes au-dessus de l'essentage rectangulaire que rue.py a posé.
    Le profil du rampant est lu colonne par colonne sur le mur de la maquette, pour ne pas dépasser de la toiture."""
    prefixe = "Essentage   ·   "
    ess = next((o for o in coll.objects if o.name.startswith(prefixe) and e["facade"].startswith(o.name[len(prefixe):].rstrip())), None)
    if not ess:
        return dict(pignon=e["nom"], etat="essentage introuvable")
    vers = Vector((-e["vers"][0], -e["vers"][1], 0)).normalized()          # du mur vers l'observateur
    plus = max((f for f in ess.data.polygons if abs(f.normal.z) < .05), key=lambda f: f.area)
    n = Vector((plus.normal.x, plus.normal.y, 0)).normalized()
    if n.dot(vers) < 0:
        n = -n
    t = Vector((n.y, -n.x, 0)); pts = [v.co for v in ess.data.vertices]
    us = [Vector((q.x, q.y, 0)).dot(t) for q in pts]; ws = [Vector((q.x, q.y, 0)).dot(n) for q in pts]
    u0 = min(us) + .08; L = max(us) - min(us) - .16; w0 = min(ws) + .06; z1 = max(q.z for q in pts) - .16
    sail = max(.1, max(ws) - w0 - .185); a = t * u0 + n * w0

    def tient(u, z):
        o = Vector((a.x + t.x * u, a.y + t.y * u, z)) + n * 1.2
        r = sonde.rayon(o, -n, 1.75)
        return r is not None and abs((r[0] - o).length - 1.2) < .45

    pas = e.get("pas", .25); N = max(2, round(L / pas)); hauts = []
    for i in range(N + 1):
        u = min(L - .03, max(.03, L * i / N)); z = z1 + .3; haut = z1; rate = 0
        while z < z1 + 9.:
            if tient(u, z):
                haut = z; rate = 0
            else:
                rate += 1
                if rate >= 3:
                    break
            z += .12
        hauts.append(max(z1, haut - e.get("garde", .1)))
    mat = next((m for m in ess.data.materials if m and m.name.startswith("Rue • essentes")), ess.data.materials[0])
    g = rue.Peau(a, n, L); k = 0
    for i in range(N):
        ua, ub = L * i / N, L * (i + 1) / N; za, zb = hauts[i], hauts[i + 1]
        if max(za, zb) < z1 + .12:
            continue
        coins = [(ua, z1 - .03), (ub, z1 - .03), (ub, max(zb, z1)), (ua, max(za, z1))]
        g._faces([(u, z, -.04) for u, z in coins] + [(u, z, sail) for u, z in coins], mat, "v"); k += 1
    if not k:
        g.bm.free(); return dict(pignon=e["nom"], etat="pas de mur au-dessus de l’essentage", z_bas=round(z1, 2))
    ob = g.objet("Essentage   ·   " + e["nom"], coll)
    ob["msm_source"] = "pignon bardé observé sur les photos Panoramax t116 et t117 du 14 juillet 2024, profil lu sur la maquette"
    return dict(pignon=e["nom"], z_bas=round(z1, 2), z_haut=round(max(hauts), 2), colonnes=k, largeur=round(L, 2),
                profil=[round(h - z1, 1) for h in hauts[::max(1, N // 8)]], triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit")


def construire(scene, cfg, coll, rue):
    axe = rue.charger_axe(os.path.join(ICI, cfg["axe"])); bpy.context.view_layer.update(); sonde = rue.Sonde(scene)
    journal = []
    for e in cfg.get("auvents", []):
        journal.append(auvent(rue, sonde, axe, coll, e))
    for e in cfg.get("pignons", []):
        journal.append(pignon(rue, sonde, axe, coll, e))
    for e in cfg.get("mains_courantes", []):
        journal.append(main_courante(rue, sonde, axe, coll, e))
    for i, e in enumerate(cfg.get("massifs", [])):
        journal.append(massif(rue, sonde, axe, coll, cfg, e, i))
    return journal
