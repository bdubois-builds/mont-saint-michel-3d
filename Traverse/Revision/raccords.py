"""Raccords réversibles du bourg après l'assemblage des quinze zones. Blender 4.5."""
from pathlib import Path
import json
import runpy

import bpy
from mathutils import Vector

DOSSIER = Path(__file__).resolve().parents[1] / "Construction" / "Rue"
MARQUE = "Raccords photo • v1"
GALERIE = "084 • Les Terrasses • dix baies et impostes"
LIT = "Logis 067 • gonds et socles du lit clos"


def _objet(prefixe):
    return next((o for o in bpy.context.scene.objects if o.name.startswith(prefixe)), None)


def _charpente(pan):
    # Premier bloc de Peau : le hourdis qui donne le repère, les deux niveaux et le nu du mur.
    a, b, haut, _, avant = (pan.matrix_world @ v.co for v in pan.data.vertices[:5])
    n = (avant - a).normalized()
    assert abs(n.z) < .001 and b.z == a.z and haut.z > a.z
    return a + .06*n, n, (b-a).length, haut.z


def _jardinieres(pan, baie):
    """Masquer les anciens bacs, leurs équerres, le feuillage et les deux tablettes."""
    a, n, _, _ = _charpente(pan)
    t = Vector((n.y, -n.x, 0))
    # Boîtes dans le plan de la façade 042. Les tablettes de pierre dépassaient de quelques millimètres.
    pts = [baie.matrix_world @ v.co - a for v in baie.data.vertices]
    candidats = set()
    for p in baie.data.polygons:
        if baie.data.materials[p.material_index].name.startswith(("Bourg   ·   ", "Village  •  Pierre taillée")):
            candidats.update(p.vertices)
    voisins = {i: [] for i in candidats}
    for edge in baie.data.edges:
        i, j = edge.vertices
        if i in candidats and j in candidats:
            voisins[i].append(j)
            voisins[j].append(i)
    ids = set()
    while candidats:
        ilot = [candidats.pop()]
        for i in ilot:
            for j in voisins[i]:
                if j in candidats:
                    candidats.remove(j)
                    ilot.append(j)
        # Conserver les deux lisses du garde-corps à l'intérieur de l'ancienne embrasure.
        if max(pts[i].dot(n) for i in ilot)<.273:
            continue
        if all(10.98 < pts[i].z+a.z < 11.80 and .11 < pts[i].dot(n) < .56
               and min(abs(pts[i].dot(t)-u) for u in (3.16, 5.96)) < .81 for i in ilot):
            ids.update(ilot)
    # Aucune face partiellement coupée : un îlot doit entrer tout entier dans le masque.
    assert ids and not any((v1 in ids) != (v2 in ids) for v1, v2 in (e.vertices[:] for e in baie.data.edges))
    groupe = baie.vertex_groups.new(name="042 • bacs derrière le colombage")
    groupe.add(sorted(ids), 1., 'REPLACE')
    mod = baie.modifiers.new(groupe.name, 'MASK')
    mod.vertex_group, mod.invert_vertex_group = groupe.name, True
    return dict(bacs=2, tablettes=2, sommets_masques=len(ids))


def _seuil(pan):
    """Lever le pied des consoles au-dessus du linteau, absorber l'écart dans l'allège."""
    a, _, _, _ = _charpente(pan)
    bas = min(v.co.z for v in pan.data.vertices)
    assert abs(bas-25.17)<.05 and abs(a.z-25.62)<.05
    delta = 25.63-bas
    if not pan.data.shape_keys:
        pan.shape_key_add(name="Base")
    forme = pan.shape_key_add(name="089 • dégagement du linteau", from_mix=False)
    # La coupe du bas est translatée. Au-dessus du premier appui, aucun sommet ne bouge.
    for v in forme.data:
        v.co.z += delta * max(0., min(1., (a.z + .92-v.co.z)/.79))
    forme.value = 1.
    lum = next((o for o in bpy.context.scene.objects if o.name.startswith("lanterne • ")
                and (o.location - Vector((103.70, 23.95, 25.87))).length < .08), None)
    if lum:
        lum["z avant raccord"] = lum.location.z
        lum.location.z += delta
    return dict(consoles_avant_m=round(bas, 4), consoles_apres_m=25.63, linteau_m=25.593,
                translation_m=round(delta, 4), lanterne=lum.name if lum else None)


def _terrasses(ancien, Peau):
    """Façade est de la maison Les Terrasses, d'après la photo d'Édouard Hue."""
    a, n, L, haut = _charpente(ancien)
    assert abs(L-10.65)<.12 and abs(haut-28.36)<.10
    enduit, bois, verre, toit = ancien.data.materials[:4]
    assert "hourdis" in enduit.name and "bois" in bois.name
    # Les baies photographiées sont d'un seul tenant. Éviter les plombs dessinés sur le verre d'église.
    verre = bpy.data.materials.get("Rue • vitre #0c1014") or verre
    g = Peau(a, n, L)
    z = haut-2.72
    g.boite(enduit, 0, L, z, haut, -.06, .23)
    def traverse(x0, x1, h, ep, d):
        g.boite(bois, x0, x1, z+h-ep/2, z+h+ep/2, .228, d, "h")
    def montant(x, lo, hi, largeur, d):
        g.boite(bois, x-largeur/2, x+largeur/2, z+lo, z+hi, .229, d)
    traverse(-.035, L+.035, .035, .17, .311)
    traverse(-.06, L+.06, .126, .035, .338)
    traverse(-.05, L+.05, 2.62, .20, .315)
    g.pente(toit, -.08, L+.08, haut+.16, haut-.04, -.06, .435)
    # Deux travées pleines de rive avec décharges symétriques.
    rive = 1.17
    for x, s in ((0,1), (L,-1)):
        montant(x+s*.075, .125, 2.52, .15, .305)
        montant(x+s*.60, .125, 2.52, .089, .283)
        g.bande(bois, x+s*.215, z+.16, x+s*1.035, haut-.225, .09, .23, .291)
    pas = (L-2*rive)/10
    traverse(rive-.07, L-rive+.07, .94, .086, .295)
    traverse(rive-.085, L-rive+.085, 2.08, .094, .322)
    traverse(rive-.09, L-rive+.09, 2.125, .026, .346)
    for i in range(11):
        x = rive + i*pas
        montant(x, .138, 2.522, .15 if i in (1,5,9) else .105, .308)
        if i < 10:
            for j in (1,2):
                montant(x+j*pas/3, .138, .90, .069, .281)
            for h0,h1 in ((.98,2.035),(2.13,2.525)):
                g.boite(verre, x+.045, x+pas-.045, z+h0, z+h1, .231, .244)
            traverse(x+.04, x+pas-.04, 1.0, .038, .271)
    for i in range(23):
        g.console(bois, .15+(L-.30)*i/22, z-.05, .13, .22, -.03, .288)
    traverse(0, L, -.275, .062, .26)
    g.pente(toit, -.03, L+.03, z-.292, z-.62, -.03, .59)
    neuf = g.objet(GALERIE, ancien.users_collection[0])
    neuf["msm_source"] = "Les Terrasses, façade est. Édouard Hue, voir raccords.md. Proportions estimées."
    ancien.hide_render = ancien.hide_viewport = True
    return dict(baies=10, impostes=10, hauteur_avant_m=round(haut-a.z, 3), hauteur_apres_m=2.72)


def _lit(lit, Peau):
    # Coordonnées du gabarit GLB redressé, après normalisation de sa hauteur à 1,95 m.
    fer = bpy.data.materials["Bourg   ·   Fer"]
    bois = bpy.data.materials["Village  •  Bois ancien"]
    g = Peau(Vector((0,0,0)), Vector((0,1,0)), 2.)
    for x in (-.903, .72):
        for z in (.76, 1.46):
            # Platine sur le bâti, retour sur le battant ouvert, axe vertical.
            g.boite(fer, x-.028, x+.102, z-.021, z+.021, -.942, -.851, "h")
            g.boite(fer, x-.025, x+.025, z-.019, z+.019, -1.057, -.93)
            g.boite(fer, x-.02, x+.02, z-.054, z+.054, -.965, -.928)
    # Le marchepied est l'îlot posé au sol. Le corps du meuble commence 52 mm plus haut.
    for x in (-.91, .803):
        for y in (-.85, -.066):
            g.boite(bois, x-.053, x+.053, -.003, .088, y-.05, y+.05)
    appui = g.objet(LIT, lit.users_collection[0])
    appui.parent = lit
    appui["msm_source"] = "Éléments de liaison du décor interprété. Gabarit Tripo et pose inchangés."
    return dict(gonds=4, pieds=4)


def _poteau(o):
    # Bord de la première marche, côté bancs. L'origine est à la base du gabarit.
    avant = o.location.copy()
    assert (avant-Vector((57.20,62.45,38.39))).length < .08
    o["position avant raccord"] = avant[:]
    o.location = (57.20, 61.35, 38.286)
    return dict(avant=list(avant), apres=list(o.location), decalage_m=round((avant-o.location).xy.length,3))


def _sonder_fanils(route, greve, station):
    """Mesurer la différence de niveau sur la bande de voirie, de la porte au logis."""
    axe = json.loads((DOSSIER/"zones/fanils/axe-fanils.json").read_text(encoding="utf-8"))
    bas = Vector((0, 0, -1))
    # Les deux sols sont en coordonnées monde dans la maquette assemblée.
    for obj in (route, greve):
        assert obj.matrix_world.is_identity
    dz = []
    for i in range(48, 161):
        p, t = station(axe, i/8)
        travers = Vector((t.y, -t.x, 0))
        for j in range(-35, 36):
            origine = p + (j*.05)*travers - 1.5*bas
            ok, haut, _, _ = route.ray_cast(origine, bas, distance=3.)
            if ok:
                vu, sol, _, _ = greve.ray_cast(origine, bas, distance=3.)
                if vu:
                    dz.append(haut.z-sol.z)
    return dict(sondes=len(dz), greve_au_dessus=sum(d < 0 for d in dz),
                ecart_min_m=round(min(dz),4), ecart_max_m=round(max(dz),4))


def appliquer():
    """Ne rien modifier dans les fichiers sans les ajouts de la Grande Rue."""
    scene = bpy.context.scene
    if scene.get(MARQUE):
        return {}
    bilan = {}
    rue = runpy.run_path(str(DOSSIER/"rue.py"))
    Peau = rue["Peau"]
    p42 = _objet("Pan de bois   ·   042 •")
    p89 = _objet("Pan de bois   ·   089 •")
    p84 = _objet("Pan de bois   ·   084 •")
    baie = _objet("Baies   ·   Maison.018")
    lit = _objet("logis • lit-clos ")
    poteau = _objet("poteau-directionnel • abbaye ")
    if p42 and baie:
        bilan["maison_042"] = _jardinieres(p42, baie)
    if p89:
        bilan["maison_089"] = _seuil(p89)
    if p84:
        bilan["terrasses_084"] = _terrasses(p84, Peau)
    if lit:
        bilan["logis_067"] = _lit(lit, Peau)
    if poteau:
        bilan["placette"] = _poteau(poteau)
    if _objet("Logis des Fanils • arcades"):
        route = _objet("Pavés et marches • réseau public")
        greve = _objet("Versants et grève du Mont")
        if route and greve:
            bilan["fanils"] = _sonder_fanils(route, greve, rue["station"])
    if bilan:
        scene[MARQUE] = True
        bpy.context.view_layer.update()
    return bilan
