"""Corrections de l'église haute, du cloître et du réfectoire dans Blender 4.5.

À exécuter dans une copie de la scène. Les noms de matériaux reçoivent parfois
des suffixes lors de l'assemblage. On part donc des objets qui les emploient.
"""

from math import asin, sin, cos, pi
import bpy


MARQUE = "revision_abbatiale_v1"


def _materiau(objet, nom):
    ob = bpy.data.objects.get(objet)
    if ob and ob.type == 'MESH':
        for m in ob.data.materials:
            if m and m.use_nodes and (m.name == nom or m.name.startswith(nom + ".")):
                return m
    return None


def _noeud(m, type_noeud):
    return next(n for n in m.node_tree.nodes if n.type == type_noeud)


def _multiplier(m, entree, facteur, titre, hauteur):
    """Conserver les variations de cuisson, de grain et d'usure déjà câblées."""
    cible = _noeud(m, 'BSDF_PRINCIPLED').inputs[entree]
    couleur = entree == 'Base Color'
    if not cible.is_linked:
        if couleur:
            cible.default_value = _teinte(cible.default_value, facteur)
        else:
            cible.default_value *= facteur
        return
    source = cible.links[0].from_socket
    arbre = m.node_tree
    mul = arbre.nodes.new('ShaderNodeVectorMath' if couleur else 'ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.label = titre
    mul.width = 200
    mul.location = (cible.node.location.x - 250, cible.node.location.y + hauteur)
    mul.inputs[1].default_value = facteur
    arbre.links.new(source, mul.inputs[0])
    arbre.links.new(mul.outputs[0], cible)


def _teinte(rgba, facteur):
    return tuple(rgba[i] * facteur[i] for i in range(3)) + (rgba[3],)


def _patiner(m, couleur, rugosite=1., vernis=None):
    _multiplier(m, 'Base Color', couleur, 'Teinte du matériau', 400)
    m.diffuse_color = _teinte(m.diffuse_color, couleur)
    if rugosite != 1.:
        _multiplier(m, 'Roughness', rugosite, 'Poli en surface', -450)
    if vernis is not None:
        bs = _noeud(m, 'BSDF_PRINCIPLED')
        bs.inputs['Coat Weight'].default_value = vernis[0]
        bs.inputs['Coat Roughness'].default_value = vernis[1]


def _bancs():
    # Les originaux servent aussi à l'orgue et au pupitre. Seuls les quatre
    # maillages partagés par les bancs reçoivent la finition plus sombre.
    copies = {}
    compte = 0
    for nom in ('Nef', 'Croisée', 'Chœur', 'Croisillon méridional'):
        ob = bpy.data.objects.get(nom + ' • banc')
        if not ob or ob.type != 'MESH':
            continue
        change = False
        for i, m in enumerate(ob.data.materials):
            if not m or m.name not in ('Abbatiale · Assise', 'Abbatiale · Montant',
                                       'Abbatiale · Plateau'):
                continue
            if m not in copies:
                copie = m.copy()
                copie.name = m.name + ' • bancs patinés'
                _patiner(copie, (.27, .31, .42), .91)
                copie[MARQUE] = True
                copies[m] = copie
            ob.data.materials[i] = copies[m]
            change = True
        if change:
            compte += ob.data.users
    return compte


def _trappe():
    """Habiller le disque uni derrière l'oculus. Les joints sont en retrait."""
    nom = 'Oculus du chœur • parement de chêne'
    lierne = bpy.data.objects.get('Lierne, oculus et écus sculptés')
    bois = _materiau('Nef • lames cintrées, entraits et poinçons', 'Liens de la nef')
    if not (lierne and bois) or nom in bpy.data.objects:
        return 0
    # Repère local de la lierne. L'ouverture de rayon 0,43 m aboutit au
    # disque de rayon 0,53 m à Z 24,76 m (Historique/Abbatiale/.../ogives.py).
    sommets, faces, tons = [], [], []
    r = .463
    for i, ton in enumerate((.23, .44, .35, .48, .29, .51)):
        a = asin(-1 + i / 3 + .0022 / r)
        b = asin(-1 + (i + 1) / 3 - .0022 / r)
        angles = [a + (b - a) * j / 8 for j in range(9)]
        angles += [pi - t for t in reversed(angles)]
        contour = [(1.875 + r * sin(t), -r * cos(t)) for t in angles]
        debut, n = len(sommets), len(contour)
        for z in (24.731, 24.76):
            sommets.extend((x, y, z) for x, y in contour)
            tons.extend([ton] * n)
        faces.append(tuple(reversed(range(debut, debut + n))))
        faces.append(tuple(range(debut + n, debut + 2 * n)))
        for j in range(n):
            p, q = debut + j, debut + (j + 1) % n
            faces.append((p, q, q + n, p + n))
    mesh = bpy.data.meshes.new(nom)
    mesh.from_pydata(sommets, [], faces)
    mesh.attributes.new('Patine', 'FLOAT', 'POINT').data.foreach_set('value', tons)
    mesh.materials.append(bois)
    mesh.update()
    ob = bpy.data.objects.new(nom, mesh)
    lierne.users_collection[0].objects.link(ob)
    ob.parent = lierne
    ob[MARQUE] = True
    return 6


def _appuis():
    """Éviter les bandes noires dues au chevauchement des appuis et des banquettes."""
    baies = bpy.data.objects.get('Les trois baies • banquettes, embrasures et pierres de taille')
    if not baies or baies.type != 'MESH':
        return 0
    # enveloppe.glazed() superpose le dessus des deux appuis latéraux et
    # la banquette sur 17,3 cm. Encaisser le support de 2 mm sous la pierre.
    # Le seuil central, les colonnettes et le vitrage gardent leur altitude.
    mesh = baies.data
    dessus = [f for f in mesh.polygons
              if len(f.vertices) == 4 and f.normal.z > .9999
              and abs(f.center.z - .53) < .0001
              and abs(f.area - 1.42 * .43) < .00001]
    if len(dessus) != 2:
        return 0
    for f in dessus:
        for i in f.vertices:
            mesh.vertices[i].co.z = .528
    mesh.update()
    return 2


def _doublon_est():
    """Reculer le revers du logis qui masque la croix dans la scène assemblée."""
    import bmesh
    from mathutils import Vector

    scene = bpy.context.scene
    mur = scene.objects.get('Mur de la croix')
    logis = scene.objects.get('Merveille • logis et contreforts à l’est')
    # Dans le fichier de construction ces objets vivent dans deux scènes
    # indépendantes. Seul le maître réunit les deux volumes.
    if not (mur and logis) or logis.type != 'MESH' or logis.get(MARQUE):
        return 0
    vers_salle = mur.matrix_world.inverted() @ logis.matrix_world
    retour = vers_salle.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(logis.data)
        # Le revers du contrefort se trouve à X 50,30–50,39. Dans la salle,
        # le parement démarre à 50,91 et le verre se trouve à 51,829.
        # Les coupes restent à l'intérieur des murs et du sol. On garde une
        # bande de raccord de chaque côté et sous le pavement.
        def revers(f):
            points = [vers_salle @ v.co for v in f.verts]
            return (all(50.28 < p.x < 51.94 and -2.8 < p.y < 11.
                        and -.57 < p.z < 4.05 for p in points)
                    and any(p.x < 50.41 for p in points))

        for axe, seuil in ((1, -1.98), (1, -1.925), (1, 8.925), (1, 8.98),
                           (2, -.121), (2, -.077)):
            faces = [f for f in bm.faces if revers(f)]
            if not faces:
                return 0
            co = [0., 0., 0.]
            co[axe] = seuil
            normal = [0., 0., 0.]
            normal[axe] = 1.
            origine = retour @ Vector(co)
            direction = vers_salle.to_3x3().transposed() @ Vector(normal)
            geom = faces + list({e for f in faces for e in f.edges})
            geom += list({v for f in faces for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=origine,
                                   plane_no=direction, dist=.00001)
        retraits = []
        for v in bm.verts:
            p = vers_salle @ v.co
            if 50.28 < p.x < 50.41 and -1.926 < p.y < 8.926 and -.078 < p.z < 4.05:
                p.x = 51.896
                retraits.append((v, retour @ p))
        if not retraits:
            return 0
        for v, q in retraits:
            v.co = q
        bm.normal_update()
        bm.to_mesh(logis.data)
        logis.data.update()
        logis[MARQUE] = True
        return len(retraits)
    finally:
        bm.free()


def _refectoire():
    """Deux bancs à semelles, visibles sur les photos 008 et 029 du réfectoire."""
    mobilier = 'Tables et bancs du réfectoire'
    tables = bpy.data.objects.get(mobilier)
    nom = 'Réfectoire • bancs à semelles des tables centrales'
    fil = _materiau(mobilier, 'Chêne ciré • tables')
    debout = _materiau(mobilier, 'Madriers de chêne fendu')
    if not (fil and debout) or nom in bpy.data.objects:
        return 0

    # Limiter la patine au mobilier. La chaire et la croix utilisent elles
    # aussi le chêne ciré du générateur.
    fini = fil.copy()
    fini.name = 'Réfectoire • chêne ciré du mobilier'
    _patiner(fini, (.56, .64, .76), .74, (.22, .19))
    fini[MARQUE] = True
    tables.data.materials[tables.data.materials.find(fil.name)] = fini

    sommets, faces, matieres, nuances = [], [], [], []

    def piece(x1, x2, largeur, bas, haut, matiere=0, teinte=0., biseau=0.):
        a, b = y - largeur / 2, y + largeur / 2
        contour = [(a, bas), (b, bas)]
        if biseau:
            contour.extend([(b, haut - biseau), (b - biseau, haut),
                            (a + biseau, haut), (a, haut - biseau)])
        else:
            contour.extend([(b, haut), (a, haut)])
        k, n = len(sommets), len(contour)
        sommets.extend((x, v, z) for x in (x1, x2) for v, z in contour)
        faces.extend([tuple(reversed(range(k, k + n))), tuple(range(k + n, k + 2 * n))])
        for i in range(n):
            p, q = k + i, k + (i + 1) % n
            faces.append((p, q, q + n, p + n))
        matieres.extend([matiere] * (n + 2))
        nuances.extend([teinte] * (n + 2))

    # Axe du réfectoire à Y 3,50 m, tables de 2,284 m à X 44,045 et 46,355.
    # Ranger les bancs sous le débord de la table. Les semelles, décalées
    # des pieds, restent dans la réserve de scripts/etage.py, Y 2,796 à 4,201.
    appuis = (42.99, 44.46, 45.94, 47.41)
    for y, teinte in ((3.05, -.035), (3.95, .049)):
        piece(42.91, 47.49, .253, .392, .446, teinte=teinte, biseau=.005)
        for x in appuis:
            piece(x - .061, x + .061, .408, -.003, .067, biseau=.024)
            piece(x - .043, x + .043, .165, .067, .392, matiere=1)
        for a, b in zip(appuis, appuis[1:]):
            piece(a + .043, b - .043, .053, .147, .204)
    mesh = bpy.data.meshes.new(nom)
    mesh.from_pydata(sommets, [], faces)
    mesh.materials.append(fini)
    mesh.materials.append(debout)
    mesh.polygons.foreach_set('material_index', matieres)
    mesh.attributes.new('Nuance', 'FLOAT', 'FACE').data.foreach_set('value', nuances)
    mesh.update()
    ob = bpy.data.objects.new(nom, mesh)
    tables.users_collection[0].objects.link(ob)
    ob.parent = tables
    arrondi = ob.modifiers.new('Arêtes usées', 'BEVEL')
    arrondi.width = .002
    arrondi.segments = 2
    ob[MARQUE] = True
    return 2


def appliquer():
    """Appliquer les retouches présentes dans ce fichier, une seule fois."""
    bilan = {'matériaux': [], 'bancs': _bancs(), 'lames de la trappe': _trappe()}

    def corriger(objet, nom, *params):
        m = _materiau(objet, nom)
        if not m or m.get(MARQUE):
            return
        _patiner(m, *params)
        m[MARQUE] = True
        bilan['matériaux'].append(m.name)

    nef = 'Nef • lames cintrées, entraits et poinçons'
    corriger(nef, 'Lames de la nef', (.65, .76, .90))
    corriger(nef, 'Liens de la nef', (1.48, 1.57, 1.60))
    corriger('Nef et collatéraux', 'Dalles • feldspath, mica et quartz',
             (.69, .76, .82), .58)
    carreaux = 'Carreaux en terre cuite • losanges et fleurs de lys'
    for nom, ton in [('beurre', (.55, .64, .79)), ('brun noir', (.69, .86, 1.08)),
                     ('sanguine', (.54, .81, 1.11))]:
        corriger(carreaux, 'Vernis de plomb • ' + nom, ton, .67, (.43, .157))

    # Conserver le plomb géométrique et la transparence vers l'extérieur.
    # La part d'émission existante est trop terne dans la scène assemblée.
    vitrail = _materiau('Élévation 05 • grande arcade, triforium et verrière',
                        'Verre en losange • reflets ambrés et bleutés')
    if vitrail and not vitrail.get(MARQUE):
        _noeud(vitrail, 'EMISSION').inputs['Strength'].default_value = 10.5
        vitrail[MARQUE] = True
        bilan['matériaux'].append(vitrail.name)

    # Le soleil et les lumières des films restent en place. La teinte des
    # pierres et de l'enduit est moins rose sous cette lumière.
    corriger('Voûtains de l’abside', 'Voûtains • enduit ivoire et reprises à la chaux',
             (.87, 1.02, 1.06))
    corriger('Ogives, doubleaux et formerets • 3', 'Granite rose • claveaux',
             (.74, .89, .88))
    corriger('Pile 05 • faisceau de prismes', 'Granit blond • piles du chœur',
             (.74, .83, .88))

    bilan['appuis du cloître'] = _appuis()
    bilan['bancs du réfectoire'] = _refectoire()
    bilan['sommets du revers du logis'] = _doublon_est()
    corriger('Berceau lambrissé • lames de chêne', 'Réfectoire • lames de chêne',
             (.69, .76, .86))
    for nom, ton in [('ocre rouge', (.77, .91, 1.08)), ('ocre jaune', (.83, .92, 1.05)),
                     ('émail sombre', (.96, .99, 1.03))]:
        corriger('Tapis de céramique • pointes et losanges', 'Terre cuite • ' + nom,
                 ton, .94, (.055, .27))
    return bilan
