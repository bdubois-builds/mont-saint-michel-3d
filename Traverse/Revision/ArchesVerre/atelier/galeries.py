"""Cloître. Taille des rouleaux et des branches des voûtains, sarments de frise."""
import math
from collections import defaultdict
import bpy
from mathutils import Vector

PIERRE = "Caen • calcaire blond finement piqué"
PROFIL = "Archivolte • rouleau, gorge et filet"
DIAG = "Trépied • arc-boutant diagonal"
MARQUE = "msm_taille_galeries_v1"


def patine(pierre, nom, facteur):
    """Réutilise le granulat, la rugosité et les marbrures du calcaire d'origine."""
    variante = pierre.copy()
    variante.name = "Caen • " + nom
    nt = variante.node_tree
    entree = nt.nodes['Principled BSDF'].inputs['Base Color']
    source = entree.links[0].from_socket
    mult = nt.nodes.new("ShaderNodeMixRGB")
    mult.location = (405, 720)
    mult.label = "Patine du calcaire"
    mult.blend_type = 'MULTIPLY'
    mult.inputs[0].default_value = 1.
    mult.inputs[2].default_value = (facteur, facteur, facteur, 1.)
    nt.links.new(source, mult.inputs[1])
    nt.links.new(mult.outputs[0], entree)
    return variante


def moulure(original, finitions, diagonal):
    # Deux familles du relevé Cloître. Chaque bloc comporte treize coupes.
    # Toucher uniquement la profondeur laisse l'intrados et la clé en place.
    m = original.copy()
    m.name = 'Quinconce • ' + ('nervure du voûtain' if diagonal else
                              'archivolte et frise' if len(m.polygons) == 2062
                              else 'archivolte du préau')
    for mat in finitions:
        m.materials.append(mat)
    if diagonal:
        # Creuser le congé derrière le boudin de l'arc diagonal.
        avance = (0, 2, 4, 5, 3, -4, -4, 0, 0, 0, 0, -4, -4, 3, 5, 4, 2)
        gorge = (5, 6, 12, 13)
    else:
        # Millimètres ajoutés vers l'allée et, à l'arrière, vers le voûtain.
        avance = (6, 12, 17, 21, 22, 20, 13, 4, 4, 9, 16, 21, 24,
                  25, 25, 23, 22, 19, 0, 0, 0, 5, 8, 7, 4, 2)
        gorge = (7, 8, 9)
    n = len(avance)
    for bloc in range(6):
        for section in range(13):
            # Les plans du joint restent confondus. Les lèvres seules sont
            # rentrées. Ne pas entamer le contact du premier bloc au tailloir.
            joint = section == 12 or (section == 0 and bloc % 3 != 0)
            for j, saillie in enumerate(avance):
                v = m.vertices[(13 * bloc + section) * n + j]
                if not saillie:
                    continue
                sens = -1 if v.co.y < 0 else 1
                v.co.y += sens * (saillie - (2 if joint else 0)) * .001
        for rang in range(12):
            tranche = rang == 11 or (rang == 0 and bloc % 3 != 0)
            for j in range(n):
                face = m.polygons[bloc * (12 * n + 2) + rang * n + j]
                if tranche:
                    face.material_index = 1
                elif j in gorge or bloc in (1, 5):
                    face.material_index = 2
    if not diagonal:
        # Fond des écoinçons, sous le feuillage. Les sculptures ne changent pas.
        if len(m.polygons) == 2062:
            for idx in (1916, 1950, 2058):
                m.polygons[idx].material_index = 3
            # Accentuer le larmier sous la frise sans abaisser le lit de pose.
            for debut in (2276, 2282):
                for j in (1, 2):
                    m.vertices[debut + j].co.y -= .012
        # Lits verticaux des blocs de corniche, chanfrein existant.
        largeur = 20 if len(m.polygons) == 2062 else 5
        for rang in (0, 4):
            for i in range(largeur):
                m.polygons[1952 + rang * largeur + i].material_index = 1
    m.update()
    m.shade_smooth()
    m.set_sharp_from_angle(angle=.74)
    return m


def sarments(calcaire):
    """Huit demi-ondes et leurs vrilles, entièrement en volume, pour une travée."""
    verts, faces = [], []

    def tige(points, rayons):
        anneaux = []
        for i, point in enumerate(points):
            dr = (points[min(i+1, len(points)-1)] - points[max(0, i-1)]).normalized()
            axe = dr.cross(Vector((0, 1, 0))).normalized()
            autre = dr.cross(axe)
            anneau = []
            for j in range(8):
                a = math.tau*j/8
                anneau.append(len(verts))
                verts.append(point + rayons[i]*(math.cos(a)*axe + math.sin(a)*autre))
            if anneaux:
                ancien = anneaux[-1]
                for j in range(8):
                    faces.append((ancien[j-1], ancien[j], anneau[j], anneau[j-1]))
            anneaux.append(anneau)
        faces.extend((anneaux[0][::-1], anneaux[-1]))

    def onde(t):
        a = math.pi*t
        return Vector((-.5 + .125*t, -.075 - .013*math.sin(a)**2,
                       2.865 + .047*math.sin(a)))

    points = [onde(i/16) for i in range(129)]
    tige(points, [.0056] * len(points))
    for j in range(8):
        sens = 1 if j % 2 == 0 else -1
        origine = onde(j + .84)
        pts, rayons = [], []
        for i in range(19):
            t = i/18
            r = .020 - .014*t
            angle = math.pi/2 - t*math.pi*1.55
            pts.append(origine + Vector((r*math.cos(angle), -.010*t,
                                         sens*(r*math.sin(angle)-.020))))
            rayons.append(.004 - t*.0016)
        tige(pts, rayons)
    m = bpy.data.meshes.new("Cloître • sarments ondés et vrilles")
    m.from_pydata(verts, [], faces)
    m.materials.append(calcaire)
    m.update()
    m.shade_smooth()
    m.set_sharp_from_angle(angle=.92)
    return m


def appliquer():
    scene = bpy.context.scene
    if scene.get(MARQUE):
        return {"deja_applique": True}
    selection = defaultdict(list)
    frise, boutons = [], []
    for ob in scene.objects:
        if ob.type != 'MESH':
            continue
        if ob.name.startswith((PROFIL, DIAG)) and ob.active_material.name == PIERRE:
            selection[ob.data].append(ob)
        if ob.name.startswith("Frise • ") and ob.active_material.name == PIERRE:
            frise.append(ob)
        if ob.name.startswith("Voûtain • bouton de feuillage"):
            boutons.append(ob)
    # Garde-fous pour les indices du générateur historique arcades.py.
    attendus = {2062: (2288, 70), 1979: (2186, 67), 1236: (1326, 137)}
    inventaire = {len(m.polygons): (len(m.vertices), len(obs))
                  for m, obs in selection.items()}
    if inventaire != attendus or len(frise) != 560:
        raise ValueError(f"Modèle d’arcatures différent de Traverse-Drone {inventaire}, frise {len(frise)}")
    if len(boutons) != 137 or len({o.data for o in boutons}) != 1:
        raise ValueError("Voûtains du cloître incomplets")
    pierre = bpy.data.materials[PIERRE]
    mats = [patine(pierre, "joint fin des claveaux", .29),
            patine(pierre, "bloc blond patiné", .83),
            patine(pierre, "fond des rinceaux", .52)]
    vignes = sarments(pierre)
    ajouts = 0
    for m, obs in selection.items():
        taille = moulure(m, mats, len(m.polygons) == 1236)
        for o in obs:
            o.data = taille
            if len(m.polygons) != 2062:
                continue
            # La galerie du réfectoire porte déjà un pampre continu. Réserver
            # aussi la travée de la chouette. Comparer en repère local de l'arc.
            repere = o.matrix_world.inverted()
            motifs = [f for f in frise if (repere @ f.matrix_world.translation).length < .48]
            if len(motifs) != 8 or any("chouette" in f.name for f in motifs):
                continue
            if all("pampre" in f.name for f in motifs):
                continue
            vigne = bpy.data.objects.new("Frise • sarments et vrilles", vignes)
            o.users_collection[0].objects.link(vigne)
            vigne.parent = o
            ajouts += 1
    # Dégagement de la corolle en avant du lit de pose. Attache inchangée.
    fleurs = {o.data for o in frise if o.name.startswith("Frise • fleuron")}
    for m in fleurs:
        for v in m.vertices:
            if v.co.y < -.073:
                v.co.y += .45 * (v.co.y + .073)
        m.update()
    # Au-dessus de la rangée décalée, le bouton du voûtain disparaissait
    # derrière la pointe de l'arc. Laisser son ancrage dans la voile de pierre.
    bouton = boutons[0].data
    for v in bouton.vertices:
        v.co.z -= .059 * max(0., min(1., (2.746 - v.co.z) / .072))
    bouton.update()
    scene[MARQUE] = True
    bpy.context.view_layer.update()
    return dict(archivoltes=137, diagonales=137, sarments=ajouts, boutons=len(boutons),
                fleurons=sum(o.data in fleurs for o in frise),
                modeles_fleurons=len(fleurs), faces_sarments=len(vignes.polygons))
