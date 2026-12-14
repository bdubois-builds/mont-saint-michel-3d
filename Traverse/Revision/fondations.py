"""Salle des Hôtes et Gros Piliers. Retouche locale de la version 1.0, Blender 4.5."""
from math import cos, sin, pi, tau

import bmesh
import bpy
from mathutils import Vector


def _teinter(mat, gain, biais=(0., 0., 0.), rugosite=None):
    """Ajustement en linéaire en conservant les bruits de taille, la patine et les normales."""
    arbre = mat.node_tree
    shader = next(n for n in arbre.nodes if n.type == 'BSDF_PRINCIPLED')
    prise = shader.inputs['Base Color']
    entree = prise.links[0].from_socket
    for operation, couleur in (('MULTIPLY', gain), ('ADD', biais)):
        if operation == 'ADD' and not any(couleur):
            continue
        n = arbre.nodes.new('ShaderNodeVectorMath')
        n.operation = operation
        n.label = 'Révision • ' + ('teinte' if operation == 'MULTIPLY' else 'demi-teintes')
        n.location = shader.location.copy()
        n.location.y += 340
        n.location.x -= 480 if operation == 'MULTIPLY' else 230
        n.inputs[1].default_value = couleur
        arbre.links.new(entree, n.inputs[0])
        entree = n.outputs[0]
    arbre.links.new(entree, prise)
    if rugosite is not None:
        shader.inputs['Roughness'].default_value = rugosite
    mat.diffuse_color = (*[min(1, x * a + b) for x, a, b in zip(mat.diffuse_color, gain, biais)], 1)


def _materiau(ob, nom):
    # Les indices du décor sont conservés à l'assemblage, les noms peuvent être suffixés.
    return next((m for m in ob.data.materials if m and m.name.startswith(nom)), None)


def _suie(mat):
    """Deux traînées irrégulières, plus larges vers les linteaux comme sur F02."""
    nt = mat.node_tree
    shader = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    prise = shader.inputs['Base Color']
    def noeud(type_, x, y, *entrees, operation=None):
        n = nt.nodes.new('ShaderNode' + type_)
        n.location = (shader.location.x + x, shader.location.y + y)
        if operation:
            n.operation = operation
        for s, v in zip(n.inputs, entrees):
            if isinstance(v, (float, int)):
                s.default_value = v
            else:
                nt.links.new(v, s)
        return n

    coord = noeud('TexCoord', -1960, 1110).outputs['Object']
    xyz = noeud('SeparateXYZ', -1700, 1130, coord)
    bruit = noeud('TexNoise', -1590, 1790, coord)
    bruit.inputs['Scale'].default_value = 3.1
    bruit.inputs['Detail'].default_value = 4.
    def calcul(op, x, y, *args):
        return noeud('Math', x, y, *args, operation=op).outputs[0]
    # Les âtres sont espacés de 4,84 m de part et d'autre de y = 3,47 m.
    alignement = calcul('SUBTRACT', -1480, 1120, xyz.outputs['Y'], 3.47)
    centre = calcul('ABSOLUTE', -1280, 1120, alignement)
    ecart = calcul('SUBTRACT', -1080, 1120, centre, 2.42)
    distance = calcul('ABSOLUTE', -880, 1120, ecart)
    sommet = calcul('MULTIPLY', -1270, 1480, xyz.outputs['Z'], .17)
    erosion = calcul('MULTIPLY', -1270, 1800, bruit.outputs[0], .66)
    largeur = calcul('ADD', -1000, 1650, sommet, erosion)
    tache = calcul('SUBTRACT', -680, 1370, largeur, distance)
    rampe = noeud('ValToRGB', -460, 1390, tache)
    rampe.color_ramp.elements[0].position = .21
    rampe.color_ramp.elements[0].color = (1.85, 1.93, 1.96, 1)
    rampe.color_ramp.elements[1].position = .56
    rampe.color_ramp.elements[1].color = (.21, .22, .23, 1)
    effet = noeud('VectorMath', -155, 980, prise.links[0].from_socket, rampe.outputs[0], operation='MULTIPLY')
    nt.links.new(effet.outputs[0], prise)


def _piles(ob):
    """Reculer la chaux derrière les cordes des fûts pour éviter les raies verticales."""
    m = ob.data
    chaux = m.materials.find(_materiau(ob, 'Joints •').name)
    anneaux = 0
    for face in m.polygons:
        if face.material_index != chaux or len(face.vertices) != 64:
            continue
        sommets = [m.vertices[i] for i in face.vertices]
        centre = sum((v.co for v in sommets), Vector()) / 64
        for v in sommets:
            v.co -= .005 * (v.co - centre).normalized()
        anneaux += 1
    m.update()
    return anneaux // 2


def _grille(ob):
    """Rendre les fers lisibles et atténuer le contre-jour artificiel de l'oculus."""
    m = ob.data
    fer = m.materials.find(_materiau(ob, 'Fer patiné').name)
    barreaux = 0
    for f in m.polygons:
        if f.material_index != fer or len(f.vertices) != 8:
            continue
        sommets = [m.vertices[i] for i in f.vertices]
        centre = sum((v.co for v in sommets), Vector()) / 8
        for v in sommets:
            v.co = centre + 1.55 * (v.co - centre)
        barreaux += 1
    m.update()
    return barreaux // 2


def _joints(ob):
    """Ouvrir de 5 mm chaque rive des dalles sans modifier les hauteurs de marche."""
    m = ob.data
    pierre = m.materials.find(_materiau(ob, 'Dalles • feldspath').name)
    # La dalle est un octogone biseauté à trois niveaux dans Construction/fondations.py.
    # Seules les dalles disjointes de cette salle sont concernées.
    bm = bmesh.new()
    bm.from_mesh(m)
    nombre = 0
    for face in bm.faces:
        if face.material_index != pierre or len(face.verts) != 8 or face.normal.z < .9:
            continue
        centre = face.calc_center_median()
        bloc = set(face.verts)
        for _ in range(2):
            bloc.update({e.other_vert(v) for v in bloc for e in v.link_edges})
        if len(bloc) != 24:
            continue
        demi_x = max(abs(v.co.x-centre.x) for v in bloc)
        demi_y = max(abs(v.co.y-centre.y) for v in bloc)
        for v in bloc:
            v.co.x -= .005*(v.co.x-centre.x)/demi_x
            v.co.y -= .005*(v.co.y-centre.y)/demi_y
        nombre += 1
    bm.to_mesh(m)
    bm.free()
    m.update()
    return nombre


def _ornements(ob, chapiteaux):
    """Tiges entre les crochets et galons du manteau, dans les deux maillages en place."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    patine = bm.verts.layers.float.get('Patine')
    nouvelles = []

    def profil(points, largeurs, ref, mat):
        precedent = None
        for i, p in enumerate(points):
            axe = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            u = axe.cross(ref).normalized()
            v = axe.cross(u)
            tour = []
            for j in range(8):
                t = j*pi/4
                sommet = bm.verts.new(p + (cos(t)*u + sin(t)*v)*largeurs[i])
                if patine:
                    sommet[patine] = .61
                tour.append(sommet)
            faces = ([bm.faces.new(tour[::-1])] if not precedent else
                     [bm.faces.new((precedent[j-1],precedent[j],tour[j],tour[j-1]))
                      for j in range(8)])
            if i == len(points)-1:
                faces.append(bm.faces.new(tour))
            for f in faces:
                f.material_index = mat
                f.smooth = True
            nouvelles.extend(faces)
            precedent = tour

    if chapiteaux:
        # Le modèle d'origine place une feuille tous les 30°. On intercale une tige
        # au relief plus faible et un bouton recourbé, en suivant le galbe de la corbeille.
        pierre = ob.data.materials.find(_materiau(ob, 'Pierre blonde').name)
        for j in range(1,7):
            centre = Vector((17.14+4.783*j,3.47,0))
            for i in range(12):
                a = tau*(i+.5)/12
                rayon = Vector((cos(a),sin(a),0))
                points = [centre + r*rayon + Vector((0,0,z)) for r,z in
                          ((.193,4.48),(.212,4.534),(.235,4.58),(.262,4.627),
                           (.288,4.653),(.296,4.662),(.306,4.654),(.302,4.641))]
                profil(points, (.007,.008,.009,.011,.017,.018,.014,.005),
                       Vector((-sin(a),cos(a),0)), pierre)
    else:
        # Reprendre le paramétrage des plis du grand manteau dans Construction/fondations.py.
        or_mat = ob.data.materials.find(_materiau(ob, 'Or bruni').name)
        bleu = ob.data.materials.find(_materiau(ob, 'Lapis du globe').name)

        def pli(f, a, ajout):
            r = .303-.154*f+.021*cos(7*a)*(1-f)+.006*sin(21*a+.715*f)+ajout
            return Vector((8.83 + r*cos(a), 11.59 + .761*r*sin(a),
                           1.244 + 1.119*f + .026*sin(5*a+.396)*(1-f)))

        # Étoffe rabattue sur l'épaule, soulignée par un double galon et des cabochons.
        for signe in (-1,1):
            a = -pi/2 + signe*.43
            normale = Vector((cos(a),sin(a),0))
            for decalage in (-.055,.055):
                ligne = [pli(.055+.895*i/40,a+decalage,.005) for i in range(41)]
                profil(ligne, [.0037]*41, normale, or_mat)
            for i in range(12):
                f = .094+i*.071
                profil([pli(f+u,a,.006) for u in (-.009,0,.009)],
                       (.004,.009,.004), normale, bleu)
    bmesh.ops.recalc_face_normals(bm, faces=nouvelles)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def _pavements(ob):
    """Deux panneaux distincts. Conserver le lit des carreaux et l'emprise au sol."""
    m = ob.data
    argile = m.materials.find(_materiau(ob, 'Barbotine dorée').name)
    empreinte = m.materials.find(_materiau(ob, 'Terre rouge estampée').name)
    bm = bmesh.new()
    bm.from_mesh(m)
    patine = bm.verts.layers.float.get('Patine')
    anciens = {v for face in bm.faces if face.material_index in (argile, empreinte) for v in face.verts}
    bmesh.ops.delete(bm, geom=list(anciens), context='VERTS')

    def plaque(pts, z, mat=empreinte, ton=.49):
        # Les poinçons affleurent à 0,35 mm au-dessus du carreau, sans superposition coplanaire.
        base = z - .00048 if mat == empreinte else .002
        pts = list(pts)
        anneaux = []
        for hauteur in (base, z):
            ligne = [bm.verts.new((p.real, p.imag, hauteur)) for p in pts]
            if patine:
                for v in ligne:
                    v[patine] = ton
            anneaux.append(ligne)
        a, b = anneaux
        bm.faces.new(a[::-1]).material_index = mat
        bm.faces.new(b).material_index = mat
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1])).material_index = mat

    def unit(t):
        return complex(cos(t), sin(t))

    def bague(p, r, largeur, h, n=24):
        for i in range(n):
            a, b = unit(tau*i/n), unit(tau*(i+1)/n)
            plaque([p+r*a, p+r*b, p+(r-largeur)*b, p+(r-largeur)*a], h)

    def feuille(p, d, h):
        plaque([p+d*k for k in (0, .37-.21j, .76-.16j, 1, .76+.16j, .37+.21j)], h)

    def carreau(p, l, h, i, j):
        pat = .48 + .26 * sin(i*42.7 + j*16.4)
        plaque([p+(l/2-.0018)*k for k in (-1-1j, 1-1j, 1+1j, -1+1j)], h, argile, pat)

    # F05 et gros plan 014. Chaque groupe de quatre carreaux compose un quadrilobe.
    centre = 10.71 + 0j
    z = .0094
    for i in range(4):
        for j in range(4):
            p = centre + .244*complex(i-1.5, j-1.5)
            carreau(p, .244, z, i, j)
            d = complex((-1)**i, (-1)**j)/2**.5
            bords = [(p-.167*d, p-.121*d)]
            for k in range(23):
                t = -2.63 + k*5.26/22
                bords.append((p+.106*d*unit(t), p+.089*d*unit(t)))
            bords.append(bords[0])
            for (a,b),(c,e) in zip(bords,bords[1:]):
                plaque([a,c,e,b], z+.00035)
            feuille(p-.079*d, .139*d, z+.00035)
            for cote in (-1,1):
                feuille(p+(-.048+cote*.028j)*d, (.065+cote*.035j)*d, z+.00035)
                feuille(p+cote*.124j*d, cote*.033j*d, z+.00035)
            feuille(p+.119*d, .035*d, z+.00035)
    for k in range(4):
        d = 1j**k
        for i in range(6):
            p = centre + (.569+.162j*(i-2.5))*d
            carreau(p,.162,z,i,k)
            # Filet et enroulements de la bordure.
            volute = []
            for t in range(23):
                a = pi/2 + 1.71*pi*t/22
                r = .061 - .033*t/22
                q = p-.012*d
                volute.append((q+d*unit(a)*r, q+d*unit(a)*(r-.009)))
            for (a,b),(c,e) in zip(volute,volute[1:]):
                plaque([a,c,e,b], z+.00035)
            feuille(p-.024*d,.024*d,z+.00035)
            plaque([p+d*t for t in (.054-.078j, .073-.078j, .073+.078j, .054+.078j)], z+.00035)
        carreau(centre+(.569+.569j)*d, .162,z,k,k)
        feuille(centre+(.52+.52j)*d,(.098+.098j)*d,z+.00035)

    # F06. Rosace unique, champ plus clair et double frise à feuilles opposées.
    centre = 5.50 - 2.634j
    z = .009
    pas = .135
    for i in range(10):
        for j in range(10):
            a, b = i-4.5, j-4.5
            p = centre + pas*complex(a,b)
            carreau(p,pas,z,i,j)
            if max(abs(a),abs(b)) >= 3.5:
                d = (1 if a>0 else -1) if abs(a)>abs(b) else (1j if b>0 else -1j)
                for signe in (-1,1):
                    feuille(p-.036j*d, (.043*signe+.079j)*d, z+.00035)
                plaque([p+d*k for k in (.049-.064j, .057-.064j, .057+.064j, .049+.064j)], z+.00035)
            elif abs(p-centre) > .29:
                feuille(p-.033-.033j, .066+.066j, z+.00035)
    for rayon in (.219, .175, .048):
        bague(centre, rayon, .008, z+.00035, 48)
    for i in range(12):
        d = unit(tau*i/12)
        feuille(centre+.055*d, .109*d, z+.00035)
        feuille(centre+(.195-.029j)*d, .058j*d, z+.00035)

    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index in (argile, empreinte)])
    bm.to_mesh(m)
    bm.free()
    m.update()
    return 2


def appliquer():
    """Modifier seulement les éléments des salles basses présents dans la scène active."""
    scene = bpy.context.scene
    groupe = next((g for g in scene.collection.children_recursive
                   if g.name.startswith('Les fondations • géométrie et lumières')), None)
    if not groupe or groupe.get('revision_salles_1'):
        return {}
    objets = {o.name:o for o in groupe.all_objects}
    def trouver(prefixe):
        return next((o for n,o in objets.items() if n.startswith(prefixe)), None)
    bilan = {}
    sol = trouver('Du déambulatoire aux chapelles')
    piles = trouver('Dix piles, deux colonnes')
    oculus = trouver('Bas-chœur • clés')
    if sol:
        bilan['panneaux'] = _pavements(sol)
    if piles:
        bilan['fûts'] = _piles(piles)
    if oculus:
        bilan['barreaux'] = _grille(oculus)
    source = next((o for o in objets.values() if o.type=='MESH' and _materiau(o,'Assises brunes')),None)
    if not source:
        return bilan

    dalles = trouver('Dalles blondes • salle des Hôtes')
    if dalles:
        bilan['dalles'] = _joints(dalles)

    # Les matériaux de Profondeurs sont communs à ses trois sous-collections.
    # Diminuer l'écart entre les blocs, sans uniformiser le grain du granit.
    changements = {
        'Assises brunes': ((.60,.54,.49),(.067,.055,.044)),
        'Pierre blonde': ((.68,.63,.59),(.131,.112,.091)),
        'Plâtre fin': ((1.07,1.085,1.11),),
        'Joints • chaux': ((1.36,1.38,1.40),),
        'Lits de chaux': ((.54,.52,.50),(0.,0.,0.),.085),
        'Dalles • feldspath': ((.87,.88,.89),),
        'Terre rouge estampée': ((.58,.64,.75),),
        'Barbotine dorée': ((1.12,1.20,1.38),),
        'Or bruni': ((.87,1.01,1.72),(.035,.035,.029),.47),
        'Lapis du globe': ((1.03,1.38,1.49),),
        'Bois noir • sculpture': ((1.22,1.49,2.0),),
    }
    bilan['matières'] = []
    for nom, reglages in changements.items():
        mat = _materiau(source, nom)
        if mat:
            _teinter(mat, *reglages)
            bilan['matières'].append(mat.name)
    suie = _materiau(source, 'Suie et granit')
    if suie:
        _suie(suie)
        bilan['matières'].append(suie.name)
    colonnes = trouver('Crochets et feuillages')
    if colonnes:
        m=colonnes.data
        # Isoler le fût clair des six colonnes libres des assises sombres de la crypte.
        clair = _materiau(colonnes,'Pierre blonde')
        brun = _materiau(colonnes,'Assises brunes')
        for f in m.polygons:
            if m.materials[f.material_index] == brun:
                f.material_index = m.materials.find(clair.name)
        m.update()
        _ornements(colonnes, True)
        bilan['colonnes_libres'] = 6
        bilan['boutons'] = 72
    platre = _materiau(source, 'Plâtre fin')
    if platre:
        for n in platre.node_tree.nodes:
            if n.type == 'BUMP':
                n.inputs['Distance'].default_value *= .46
    lumieres = {
        'Jour • oculus': (4.5, (.24,.60,1.)),
        'Reflet sur l’or': (22., (.85,.94,1.)),
        'Réverbération • chapelles': (132., (.33,.81,.94)),
    }
    for nom, (energie, couleur) in lumieres.items():
        obj = trouver(nom)
        if obj:
            obj.data.energy = energie
            obj.data.color = couleur
    # La seconde rosace était desservie par une ampoule dix fois plus faible que sa voisine.
    # Sélection par position locale pour supporter les suffixes ajoutés au montage.
    for obj in objets.values():
        if obj.type != 'LIGHT':
            continue
        if obj.name.startswith('Applique • lueur sur les assises'):
            obj.data.energy = 12.5
        if sol and obj.name.startswith('Ampoule • ivoire'):
            p = sol.matrix_world.inverted() @ obj.matrix_world.translation
            if (p-Vector((5.54,-2.22,5.876))).length < .02:
                obj.data.energy = 229.
                obj.data.spread = 1.83
                obj.data.color = (1.,.70,.437)
                bilan['éclairage_rosace'] = obj.name
            if (p-Vector((7.0,-11.27,5.63))).length < .02:
                obj.data.color = (.59,.79,1.)
    statue = trouver('Statue votive')
    eclat = trouver('Reflet sur l’or')
    if statue:
        _ornements(statue, False)
        bilan['galons'] = 2
    if eclat and statue:
        pos = statue.matrix_world @ Vector((9.92,10.27,2.91))
        cible = statue.matrix_world @ Vector((8.83,11.57,2.14))
        eclat.location=pos
        eclat.rotation_euler=(cible-pos).to_track_quat('-Z','Y').to_euler()
        eclat.data.size = 1.18
    groupe['revision_salles_1'] = True
    return bilan
