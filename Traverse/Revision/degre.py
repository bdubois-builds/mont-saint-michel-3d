"""Grand Degré et portails. Retouches des matériaux et détails détachables.

Lancer appliquer() après l'assemblage. Les cotes sont exprimées dans le repère
local de Construction/degre.py. Les cinq groupes de travaux sont indépendants.
"""
from math import cos, pi, sin, hypot
import random

import bmesh
import bpy


OUEST = 'Façade occidentale • parement et arcatures'
FRONTON = 'Façade occidentale • colonnes engagées et fronton'
SUD = 'Portail sud de l’abbatiale • trumeau et archivoltes'
PONT = 'Pont fortifié • mâchicoulis et culées'
GALERIE = 'Passerelle du transept • bardeaux de chêne'
MARCHES = 'Grand Degré • 156 marches, paliers et terrasse'
LOGIS = 'Logis • murailles, baies et bandeaux'
NORD = 'Murs nord • chapelles, transept et escalier'
GRANIT = 'Degré • Taille et granit blond'
MOELLON = 'Degré • Mœllon gris et rouille'
HUMIDE = 'Degré • Granit humide'
LICHEN = 'Degré • Lichens maritimes'
BOIS = 'Degré • Essentes argentées'
VERRE = 'Degré • Verre fumé'
MARQUE = 'revision_grand_degre_v1'


def _copie(source, nom, teinte=None, poids=1., mode='MULTIPLY'):
    """Conserver les textures, normales, UV et attributs du matériau initial."""
    m = source.copy()
    m.name = nom
    if teinte is None:
        return m
    arbre = m.node_tree
    shader = next(n for n in arbre.nodes if n.type == 'BSDF_PRINCIPLED')
    base = shader.inputs['Base Color']
    mix = arbre.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = mode
    mix.label = nom
    mix.location = shader.location.x - 210, shader.location.y + 260
    mix.inputs[0].default_value = poids
    if base.is_linked:
        arbre.links.new(base.links[0].from_socket, mix.inputs[1])
    else:
        mix.inputs[1].default_value = base.default_value
    mix.inputs[2].default_value = (*teinte, 1)
    arbre.links.new(mix.outputs[0], base)
    m.diffuse_color = (*[v * (1 - poids) + poids * k * (v if mode == 'MULTIPLY' else 1.)
                         for k, v in zip(teinte, source.diffuse_color)], 1)
    return m


class Relief:
    """Prismes en parement. Axe horizontal u, saillie d, altitude z."""

    def __init__(self, support):
        self.support = support
        self.xyz, self.faces, self.indices, self.tons, self.mats = [], [], [], [], []
        self.rng = random.Random(2716)

    def repere(self, x, y, u, v):
        self.point = lambda a, d, z: (x + u*a + v*d, y + v*a - u*d, z)

    def prisme(self, contour, fond, face, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        offset, n = len(self.xyz), len(contour)
        for d in (fond, face):
            self.xyz.extend(self.point(u, d, z) for u, z in contour)
        self.tons.extend([self.rng.uniform(.16, .88)] * (2*n))
        self.faces.append(tuple(range(offset+n-1, offset-1, -1)))
        self.faces.append(tuple(range(offset+n, offset+2*n)))
        for i in range(n):
            p, q = offset+i, offset+(i+1) % n
            self.faces.append((p, q, q+n, p+n))
        self.indices.extend([self.mats.index(mat)] * (n+2))

    def bloc(self, a, b, z, h, d, e, mat):
        self.prisme([(a,z), (b,z), (b,h), (a,h)], d, e, mat)

    def terminer(self, nom):
        mesh = bpy.data.meshes.new(nom)
        mesh.from_pydata(self.xyz, [], self.faces)
        for m in self.mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index', self.indices)
        mesh.attributes.new('Carrière', 'FLOAT', 'POINT').data.foreach_set('value', self.tons)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(nom, mesh)
        self.support.users_collection[0].objects.link(obj)
        obj.matrix_world = self.support.matrix_world
        mod = obj.modifiers.new('Adoucir les arêtes', 'BEVEL')
        mod.width = .002
        mod.segments = 2
        return len(mesh.polygons)


def _passerelle(obj, mats):
    # Les fenêtres existantes forment déjà deux triplets. Le bardage les masquait
    # visuellement. Des poteaux et des rangs découpés restituent leur échelle.
    bois = _copie(mats[BOIS], 'Passerelle • chêne grisé', (.61, .70, .84))
    cadres = _copie(mats[BOIS], 'Passerelle • feuillures claires', (1.32, 1.57, 1.59))
    obj.material_slots[BOIS].material = bois
    verre = _copie(mats[VERRE], 'Passerelle • vitres vert-de-gris')
    bs = next(n for n in verre.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    verre.diffuse_color = (.044, .071, .058, 1)
    bs.inputs['Base Color'].default_value = verre.diffuse_color
    bs.inputs['Metallic'].default_value = .06
    bs.inputs['Roughness'].default_value = .25
    obj.material_slots[VERRE].material = verre
    obj.material_slots[HUMIDE].material = _copie(
        mats[HUMIDE], 'Passerelle • ardoises', (.64, .79, 1.22))
    obj.material_slots[LICHEN].material = _copie(
        mats[LICHEN], 'Passerelle • ardoises et lichens', (.82, .91, 1.17))

    r = Relief(obj)
    for sens in (-1, 1):
        r.repere(32.30 + sens, -21.585, 0, sens)
        for x in (-1.25, 0., 1.25):
            r.bloc(x-.059, x+.059, 79.44, 82.63, .016, .154, bois)
        for x in (-.6275, .6275):
            for z in (80.95, 81.826):
                r.bloc(x-.566, x+.566, z, z+.064, .03, .156, cadres)
            for i in range(4):
                u = x + (i - 1.5)*.37
                r.bloc(u-.018, u+.018, 81.006, 81.84, .057, .15, cadres)
        for z in (79.47, 80.258):
            r.bloc(-2.645, 2.645, z, z+.07, .016, .128, bois)
        for rang in range(2):
            for j in range(2):
                z = 79.566 + .788*rang + .174*j
                for k in range(28):
                    x = (k - 13.75 + j*.5)*.18
                    if min(abs(x-u) for u in (-1.25, 0., 1.25)) < .065:
                        continue
                    r.prisme([(x-.087, z+.074), (x, z), (x+.087, z+.074),
                              (x+.087, z+.247), (x-.087, z+.247)],
                             .043, .094 + .015*j, bois)
    return r.terminer('Passerelle • poteaux, cadres et essentes découpées')


def _ouest(obj, mats):
    # Les deux matériaux de porte du parement ne servent qu'aux vantaux latéraux
    # en V1 assemblée. L'original avant assemblage a encore ses portes centrales.
    patine = 'Abbatiale  •  Granit de la façade occidentale'
    if patine in mats:
        m = _copie(mats[patine], 'Parvis • granit et dépôts ocre')
        for n in m.node_tree.nodes:
            if n.label == 'Lichen ocre' and n.type == 'MAP_RANGE':
                n.inputs[1].default_value = .432
                n.inputs[2].default_value = .357
                n.inputs[4].default_value = .74
            if n.label == 'Ocres' and n.type == 'MIX_RGB':
                n.inputs[2].default_value = (.505, .191, .029, 1)
        obj.material_slots[patine].material = m
    # Si l'habillage du bourg est présent, conserver les deux supports qu'il
    # identifie par matériau. Sinon, harmoniser les vantaux du modèle assemblé.
    bois, bleu = 'Village  •  Bois ancien', 'L’atelier • bleu_fr'
    if bois in mats and bleu in mats and not any(
            o.name.startswith('Vantaux   ·   façade occidentale') for o in bpy.context.scene.objects):
        peinture = _copie(mats[bois], 'Parvis • peinture gris sauge', (.255, .302, .267), .80, 'MIX')
        obj.material_slots[bois].material = peinture
        obj.material_slots[bleu].material = peinture
    vitre = 'L’atelier • vitre'
    if vitre in mats:
        m = _copie(mats[vitre], 'Parvis • grisaille bleutée')
        bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        m.diffuse_color = (.102, .146, .165, 1)
        bs.inputs['Base Color'].default_value = m.diffuse_color
        bs.inputs['Metallic'].default_value = .06
        bs.inputs['Roughness'].default_value = .29
        obj.material_slots[vitre].material = m
    return 0


def _araser(obj):
    """Retirer les angles du mur intérieur qui dépassaient du toit de la nef.

    Le berceau de Construction/pierre.py monte à 16,384 + 2,75 m au-dessus
    du sol, puis 6 cm de lambris. Les coupes restent en dehors de ce profil.
    Les deux baies vitrées sont les seuls contours libres de l'objet initial.
    """
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    avant = len(bm.faces)
    bords = sum(e.is_boundary for e in bm.edges)

    def coupe(point, normale):
        # N'intervenir que sur des solides entiers. Le sommet de l'assise
        # inférieure partage son altitude avec le départ de la fenêtre haute.
        sommets = {v for v in bm.verts if v.co.z > 10.222}
        pile = list(sommets)
        while pile:
            for e in pile.pop().link_edges:
                for v in e.verts:
                    if v not in sommets:
                        sommets.add(v)
                        pile.append(v)
        geom = ([v for v in bm.verts if v in sommets] +
                [e for e in bm.edges if e.verts[0] in sommets] +
                [f for f in bm.faces if f.verts[0] in sommets])
        res = bmesh.ops.bisect_plane(bm, geom=geom, dist=.00001, plane_co=point,
                                     plane_no=normale, clear_outer=True)
        contour = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        bmesh.ops.holes_fill(bm, edges=contour, sides=0)

    try:
        for cote in (-1, 1):
            coupe((cote*4.465, 0, 0), (cote, 0, 0))
        for cote in (-1, 1):
            for angle in (15, 35, 54, 72):
                t = angle*pi/180
                coupe((cote*4.45*sin(t), 0, 16.384 + 2.866*cos(t)),
                      (cote*sin(t)/4.45, 0, cos(t)/2.866))
        if sum(e.is_boundary for e in bm.edges) != bords:
            raise ValueError("Coupe du pignon incomplète")
        # unir.py a borné Y à 54 cm, ce qui a aplati les fers du vitrage
        # sur le plan du verre. Distinguer les deux faces et les orientations.
        bm.normal_update()
        fers = {i for i, m in enumerate(obj.data.materials) if m and m.name.startswith('Fers et plombs')}
        barres = 0
        for f in bm.faces:
            if f.material_index not in fers or abs(f.normal.y) < .99:
                continue
            if any(abs(v.co.y-.54) > .00001 for v in f.verts):
                continue
            xs = [v.co.x for v in f.verts]
            fond = .538 if max(xs)-min(xs) < .04 else .535
            for v in f.verts:
                v.co.y = fond if f.normal.y > 0 else fond-.020
            barres += int(f.normal.y > 0)
        bm.normal_update()
        bm.to_mesh(obj.data)
        obj.data.update()
        return dict(faces_avant=avant, faces_apres=len(bm.faces), aretes_libres_inchangees=bords,
                    barres_reprises=barres, faces_degenerees_apres=sum(f.calc_area()<1e-8 for f in bm.faces))
    finally:
        bm.free()


def _gaultier(obj, mats):
    r = Relief(obj)
    # Axe T du trumeau et nu extérieur du tympan (Construction/degre.py).
    r.repere(36.182427861 - 32.4375, -9.123, 1, 0)
    taille = mats[GRANIT]
    joints = _copie(taille, 'Gaultier • chaux claire', (.535, .487, .401), .64, 'MIX')
    pierre = _copie(taille, 'Gaultier • voussoirs gris', (.735, .76, .795))

    # Clef sommitale et croix évasée, absentes de la silhouette en V1.
    r.bloc(-.09, .09, 88.238, 88.39, .57, .785, taille)
    contour = [(-.068, .00), (.068, .00), (.047, .139), (.175, .114),
               (.175, .253), (.051, .228), (.074, .355), (-.074, .355),
               (-.051, .228), (-.175, .253), (-.175, .114), (-.047, .139)]
    r.prisme([(x, 88.368+z) for x, z in contour], .596, .779, mats[LICHEN])

    # Arc de décharge surbaissé à joints rayonnants au-dessus du linteau.
    def arc(t, h):
        return (3.25 + h)*sin(t), 80.892 + (3.25 + h)*cos(t)
    r.prisme([arc(i*.028, h) for h, indices in ((0., range(-14,15)), (.255, range(14,-15,-1)))
              for i in indices], .384, .421, joints)
    for j in range(15):
        a, b = -.392 + (j+.04)*.784/15, -.392 + (j+.96)*.784/15
        r.prisme([arc(a,.01), arc(b,.01), arc(b,.245), arc(a,.245)], .39, .435, pierre)
    r.bloc(-1.396, 1.396, 84.405, 84.454, .031, .441, taille)

    # Tympan appareillé, calé dans l'intrados existant des archivoltes.
    def bord(i):
        t = i*pi/64
        return 1.435*cos(t), 84.41 + 1.928*sin(t)*(1-.2*abs(cos(t)))
    r.prisme([bord(i) for i in range(65)], -.008, .132, joints)
    for j in range(7):
        z = 84.455 + j*.26
        haut = z + .240
        x = -1.495 - .18*(j % 2)
        while x < 1.48:
            y = min(1.535, x+r.rng.uniform(.28, .49))
            # Couper l'appareil suivant le rampant, sans empiéter sur les moulures.
            poly = [(x, z), (y-.018, z), (y-.018, haut), (x, haut)]
            for k in range(0, 64, 4):
                a, b = bord(k), bord(k+4)
                def interieur(p):
                    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
                coupe = []
                for p, q in zip(poly, poly[1:]+poly[:1]):
                    u, v = interieur(p), interieur(q)
                    if u >= 0:
                        coupe.append(p)
                    if u*v < 0:
                        coupe.append(tuple(i+(l-i)*u/(u-v) for i,l in zip(p,q)))
                poly = coupe
            if len(poly) >= 3:
                r.prisme(poly, .119, r.rng.uniform(.139, .146), pierre)
            x = y
    # Socles épaulant les deux faisceaux de colonnettes, hors passage.
    for signe in (-1, 1):
        for k in range(4):
            x = signe*(1.54+k*.226)
            d = .267 + k*.165
            for l, h, e, mat in [(80.079,80.206,.13,pierre),
                                     (80.204,80.689,.105,taille),
                                     (80.683,80.745,.146,pierre),
                                     (80.743,80.825,.122,taille)]:
                r.bloc(x-.112, x+.112, l, h, .01, d+e, mat)
    return r.terminer('Saut-Gaultier • tympan, croix et socles')


def _pont(obj, mats):
    # Les assises de l'appui nord sont plus sombres à la base. Le dégradé
    # est porté par une copie de la pierre, sans toucher au reste du Degré.
    taille = _copie(mats[GRANIT], 'Pont • granit grisé', (.64, .68, .72))
    arbre = taille.node_tree
    shader = next(n for n in arbre.nodes if n.type == 'BSDF_PRINCIPLED')
    base = shader.inputs['Base Color']
    z = arbre.nodes.new('ShaderNodeSeparateXYZ')
    z.location = (-850, 820)
    source = next(n for n in arbre.nodes if n.type == 'TEX_COORD')
    arbre.links.new(source.outputs['Object'], z.inputs[0])
    pied = arbre.nodes.new('ShaderNodeMapRange')
    pied.location = (-640, 820)
    pied.label = 'Humidité à la base des culées'
    arbre.links.new(z.outputs['Z'], pied.inputs[0])
    pied.inputs[1].default_value = 67.37
    pied.inputs[2].default_value = 66.55
    vert = arbre.nodes.new('ShaderNodeMixRGB')
    vert.location = (-415, 820)
    vert.blend_type = 'MULTIPLY'
    vert.inputs[2].default_value = (.266, .417, .327, 1.)
    arbre.links.new(pied.outputs[0], vert.inputs[0])
    arbre.links.new(base.links[0].from_socket, vert.inputs[1])
    arbre.links.new(vert.outputs[0], base)
    obj.material_slots[GRANIT].material = taille
    consoles = _copie(mats[HUMIDE], 'Pont • consoles humides', (.55, .65, .6))
    obj.material_slots[HUMIDE].material = consoles
    r = Relief(obj)
    longueur = hypot(-1.09, 3.73)
    u, v = -1.09/longueur, 3.73/longueur
    r.repere(55.59, -16.22, u, v)
    for z, h, w in ((66.854, .074, .421), (66.924, .106, .395), (67.02, .059, .438),
                    (67.074, .128, .392), (67.198, .064, .417)):
        r.bloc(longueur-w, longueur+w, z, z+h, -1.118, 1.118, consoles)
    # Le parapet de la maquette était un monolithe, contrairement au parapet
    # de moellons visible des deux côtés du pont.
    for signe in (-1, 1):
        for rang in range(4):
            x = -.128
            z = 72.178 + rang*.163
            while x < longueur + .12:
                y = min(x + r.rng.uniform(.221, .412), longueur + .12)
                if y-x < .11:
                    break
                r.bloc(x+.006, y-.006, z+.004, z+.16, signe*1.353,
                       signe*r.rng.uniform(1.371, 1.389), mats[LICHEN] if r.rng.random()<.27 else mats[MOELLON])
                x = y
    return r.terminer('Pont • moellons du parapet et ressauts du soubassement')


def _marches(obj, mats):
    nom = 'Degré • Nez des marches et pavés'
    m = _copie(mats[nom], 'Degré • assises grises et ocres', (.61, .68, .76))
    # Carrière porte une valeur constante pour chaque pierre du dallage.
    arbre = m.node_tree
    attr = next(n for n in arbre.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'Carrière')
    base = next(n for n in arbre.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    teinte = arbre.nodes.new('ShaderNodeValToRGB')
    teinte.location = (-586, 630)
    teinte.label = 'Pavés ferrugineux'
    teinte.color_ramp.elements[0].position = .812
    teinte.color_ramp.elements[1].position = .915
    arbre.links.new(attr.outputs['Fac'], teinte.inputs[0])
    mult = arbre.nodes.new('ShaderNodeMixRGB')
    mult.location = (-244, 630)
    mult.blend_type = 'MULTIPLY'
    mult.inputs[2].default_value = (1.51, 1.042, .758, 1)
    arbre.links.new(teinte.outputs[0], mult.inputs[0])
    arbre.links.new(base.links[0].from_socket, mult.inputs[1])
    arbre.links.new(mult.outputs[0], base)
    obj.material_slots[nom].material = m
    return 0


def _murs(obj, mats):
    for nom, titre, teinte in (
        (GRANIT, 'Assises', (.65, .695, .726)),
        (MOELLON, 'Moellons', (.685, .665, .665)),
        ('Degré • Gouttières oxydées', 'Fonte brunie', (.323, .538, .822)),
    ):
        if nom in mats:
            m = _copie(mats[nom], 'Degré • '+titre, teinte)
            if nom == MOELLON:
                for n in m.node_tree.nodes:
                    if n.type == 'BUMP':
                        n.inputs['Distance'].default_value = .048
            obj.material_slots[nom].material = m
    return 0


def appliquer():
    scene = bpy.context.scene
    bilan = {}
    # La corde de l'habillage traverse le chemin du modèle au Saut-Gaultier.
    # La photo montre deux potelets isolés. Garder la corde éditable et masquée.
    corde = scene.objects.get('Corde de barrière   ·   portail sud, baie est')
    if corde and not corde.get(MARQUE):
        corde.hide_viewport = True
        corde.hide_render = True
        corde[MARQUE] = True
        bilan[corde.name] = dict(masquee=True, potelets_conserves=True)
    arriere = scene.objects.get('Portail de la façade occidentale')
    if arriere and not arriere.get(MARQUE) and FRONTON in scene.objects:
        bilan[arriere.name] = _araser(arriere)
        arriere[MARQUE] = True
    for nom, fonction in (
        (OUEST, _ouest), (FRONTON, _ouest), (GALERIE, _passerelle),
        (SUD, _gaultier), (PONT, _pont), (LOGIS, _murs), (NORD, _murs), (MARCHES, _marches),
    ):
        obj = scene.objects.get(nom)
        if obj is None or obj.get(MARQUE):
            continue
        mats = {s.name: s.material for s in obj.material_slots if s.material}
        ajout = fonction(obj, mats)
        bilan[nom] = dict(faces_ajoutees=ajout, materiaux_locaux=[
            s.name for s in obj.material_slots if s.material and s.name not in mats])
        obj[MARQUE] = True
    return bilan
