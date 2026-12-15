"""Logis. Dépliage des six arcatures sud et des glacis, sans retouche des volumes."""
from collections import defaultdict
from math import hypot
from mathutils import Vector
import bpy

OBJ = 'Logis abbatiaux • front méridional'
CLE = 'msm_pose_logis_sud_v1'
NOMS = {2: 'granit à joints clairs', 3: 'contreforts à joints de sable', 4: 'pierre de taille'}
Z = Vector((0, 0, 1))


def pierre(m, i):
    # Conserver les cartes de rugosité, normales, creux, patine et lichens en place.
    # Voile minéral léger, modulé par la patine en coordonnées scène. Il réduit
    # le contraste du mortier qui imprimait les mêmes taches claires à chaque tuile.
    mat = m.materials[i].copy()
    mat.name = 'Logis sud • ' + NOMS[i]
    arbre = mat.node_tree
    base = next(n for n in arbre.nodes if n.type == 'BSDF_PRINCIPLED')
    teinte = base.inputs['Base Color']
    ancienne = teinte.links[0].from_socket
    patine = next(n for n in arbre.nodes if n.label == 'Variations locales de la patine')
    nuance = arbre.nodes.new('ShaderNodeMapRange')
    nuance.label = 'Variation du ton de sable'
    nuance.location = (base.location.x - 520, base.location.y + 210)
    nuance.inputs[1].default_value = .23
    nuance.inputs[2].default_value = .77
    nuance.inputs[3].default_value, nuance.inputs[4].default_value = {
        2: (.074, .188), 3: (.064, .125), 4: (.027, .075)}[i]
    accord = arbre.nodes.new('ShaderNodeMixRGB')
    accord.label = 'Patine du front méridional'
    accord.location = (base.location.x - 246, base.location.y + 205)
    accord.inputs[2].default_value = {
        2: (.280, .219, .157, 1), 3: (.269, .204, .141, 1), 4: (.345, .283, .213, 1)}[i]
    arbre.links.new(patine.outputs['Fac'], nuance.inputs[0])
    arbre.links.new(nuance.outputs[0], accord.inputs[0])
    arbre.links.new(ancienne, accord.inputs[1])
    arbre.links.new(accord.outputs[0], teinte)
    m.materials[i] = mat


def appliquer():
    obj = bpy.context.scene.objects[OBJ]
    if obj.get(CLE):
        return {}
    m = obj.data
    if m.users != 1 or len(m.polygons) != 6482 or 'MSM • logis sud' not in m.attributes:
        raise ValueError('Front méridional de Traverse-Exterieurs requis')
    lots = m.attributes['MSM • logis sud'].data
    uv = m.uv_layers.active.data
    pts = [obj.matrix_world @ v.co for v in m.vertices]
    tailles = {i: m.materials[i]['msm_motif_metres'][:2] for i in NOMS}
    changements = {}
    def poser(f, coords):
        k, l = tailles[f.material_index]
        changements[f.index] = [(x/k, z/l) for x,z in coords]

    groupes = defaultdict(list)
    glacis = parois = 0
    for f in m.polygons:
        if f.material_index not in NOMS:
            continue
        lot = lots[f.index].value
        if lot:
            groupes[lot].append(f)
        elif f.material_index == 3 and abs(f.normal.z) >= .99999:
            poser(f, [(pts[j].x,pts[j].y) for j in f.vertices])
        elif f.material_index == 3:
            # Le V vertical projeté raccourcissait la pierre sur les talus.
            # Repartir du niveau du lit inférieur avec la longueur de pente.
            a = Z.cross(f.normal).normalized()
            b = f.normal.cross(a).normalized()
            p = [pts[j] for j in f.vertices]
            bas = min(p, key=lambda v:v.z)
            poser(f, [(v.dot(a), bas.z+(v-bas).dot(b)) for v in p])
            if abs(f.normal.z) > .0001:
                glacis += 1
            else:
                parois += 1

    arcs = 0
    for lot, fs in groupes.items():
        if len(fs) == 1:
            continue  # fonds et parements déjà sur la trame générale
        # Normale d'extrusion exacte de chaque pan, indépendant du découpage
        # des claveaux. Les deux faces planes sont disposées en tête de lot.
        est = fs[0].center.x > 20
        a = Vector((12.77, 8.30, 0) if est else (17.73, 8.89, 0)).normalized()
        d = a.cross(Z)
        nu = max(pts[j].dot(d) for f in fs[:2] for j in f.vertices)
        # Un prélèvement distinct de la pierre de taille pour chaque bloc.
        # Les moellons restent systématiquement calés sur la même assise.
        du, dv = (0., 0.)
        if fs[0].material_index == 4:
            du, dv = ((lot*.618033989) % 1, (lot*.414213562) % 1)
        courbe = []
        for f in fs:
            n = f.normal
            p = [pts[j] for j in f.vertices]
            if f.material_index == 2 and -.9999 < n.z < -.01 and abs(n.dot(d)) < .01:
                courbe.append(f)
                continue
            # Rabattre chaque retour sur son arête d'attache. Les UV du
            # piédroit continuent la face vue, au lieu de pivoter de 90°.
            u, v = n.dot(a), n.z
            if abs(n.dot(d)) > .99:
                u = v = 0.
            else:
                l = hypot(u,v)
                u, v = u/l, v/l
            poser(f, [(q.dot(a)+du+u*(nu-q.dot(d)), q.z+dv+v*(nu-q.dot(d))) for q in p])
        if courbe:
            # Un développement par demi-ogive, des naissances à la clé.
            # Le joint central est la coupe. Aucun redémarrage par facette.
            if len(courbe) != 24:
                raise ValueError('Intrados inattendu')
            arcs += 1
            courbe.sort(key=lambda f:f.center.dot(a))
            for signe, demi in ((1, courbe[:12]), (-1, courbe[:11:-1])):
                origine = None
                for f in demi:
                    p = [pts[j] for j in f.vertices]
                    bas, haut = min(p,key=lambda v:v.z), max(p,key=lambda v:v.z)
                    if origine is None:
                        origine, ligne = bas.dot(a), bas.z
                    long = hypot((haut-bas).dot(a), haut.z-bas.z)
                    poser(f, [(origine+signe*(nu-q.dot(d)),
                               ligne+(long if q.z > (bas.z+haut.z)*.5 else 0.)) for q in p])
                    ligne += long
    if arcs != 6:
        raise ValueError('Six arcatures attendues')
    for i in NOMS:
        pierre(m, i)
    for i, coords in changements.items():
        for j, xy in zip(m.polygons[i].loop_indices, coords):
            uv[j].uv = xy
    m.update()
    obj[CLE] = True
    return dict(intrados=arcs, facettes_intrado=arcs*24, pentes=glacis, parois_contreforts=parois,
                faces_uv=len(changements), materiaux=[m.materials[i].name for i in NOMS])
