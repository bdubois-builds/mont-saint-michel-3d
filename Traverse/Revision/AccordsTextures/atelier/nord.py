"""Accord des pierres du bras nord. À appliquer dans Traverse-Exterieurs."""
from collections import defaultdict

import bpy
import numpy as np


REMPLAGE = 'Transept nord • remplage, boudins et descentes'
ROULEAUX = 'Cloître • triple archivolte du bras nord'
BRAS = 'Bras nord • quatre lancettes et trois oculi'
PIGNON = 'Bras du transept • couvertures, balustrades et pignons'
SIGNATURE = 'accord_nord_v1'


def _metrique(mesh):
    """Développer les petites faces gauches en suivant les diagonales de Blender."""
    uv = mesh.uv_layers.active.data
    sommets = np.array([v.co[:] for v in mesh.vertices])
    xyz = sommets[[l.vertex_index for l in mesh.loops]]
    plan = np.array([l.uv[:] for l in uv])
    groupes = defaultdict(list)
    for t in mesh.loop_triangles:
        if t.material_index in (0, 2):
            groupes[t.polygon_index].append(list(t.loops))
    tris = np.array([t for groupe in groupes.values() for t in groupe])

    def ecart():
        p, x = plan[tris], xyz[tris]
        diff = np.linalg.solve(p[:,1:]-p[:,:1], x[:,1:]-x[:,:1])
        e = np.linalg.svd(diff, compute_uv=False)
        return e[:,0]/e[:,1]

    avant = ecart()
    corrigees = 0
    offset = 0
    for idx, groupe in groupes.items():
        debut, offset = offset, offset+len(groupe)
        if max(avant[debut:offset]) <= 1.01:
            continue
        # Reporter les longueurs 3D de chaque triangle de part et d'autre
        # de l'arête commune, en gardant le sens des UV de chaque face.
        a, b, _ = groupe[0]
        points = {a:np.zeros(2), b:np.array([np.linalg.norm(xyz[b]-xyz[a]),0.])}
        for _ in range(len(groupe)):
            for t in groupe:
                connus = [j for j in t if j in points]
                if len(connus) != 2:
                    continue
                a, b = connus
                c = next(j for j in t if j not in points)
                e = xyz[b]-xyz[a]
                u = (points[b]-points[a])/np.linalg.norm(e)
                e /= np.linalg.norm(e)
                h = xyz[c]-xyz[a]
                cote = np.sign(np.linalg.det([plan[b]-plan[a], plan[c]-plan[a]]))
                points[c] = (points[a] + (h@e)*u +
                             cote*np.linalg.norm(np.cross(e,h))*np.array([-u[1],u[0]]))
        # Rotation et translation au plus près de l'îlot d'origine.
        js = list(mesh.polygons[idx].loop_indices)
        p = np.array([points[j] for j in js])
        p -= p.mean(0)
        centre = plan[js].mean(0)
        g, _, d = np.linalg.svd(p.T @ (plan[js]-centre))
        for j, coords in zip(js, p@g@d + centre):
            uv[j].uv = coords
            plan[j] = uv[j].uv[:]
        corrigees += 1
    apres = ecart()
    assert np.isfinite(apres).all() and max(apres) <= 1.01
    mesh.update()
    return dict(triangles=len(tris), faces_corrigees=corrigees,
                anisotropie_avant=float(max(avant)), anisotropie_apres=float(max(apres)))


def _pignon(m):
    n = {x.label:x for x in m.node_tree.nodes}
    n['Colonies de lichens'].inputs['Scale'].default_value = 8.2
    clair = n['Lichen clair'].inputs
    clair['From Min'].default_value = .562
    clair['From Max'].default_value = .606
    clair['To Max'].default_value = .67
    n['Éclaircies'].inputs[2].default_value = (.49, .50, .47, 1.)
    n['Ocres'].inputs[2].default_value = (.30, .23, .098, 1.)
    # Resserre le contraste dans les creux sans griser les blocs exposés.
    ramp = n['Patine irrégulière'].color_ramp.elements
    ramp[0].color = (.415,.402,.39,1.)
    ramp[1].color = (.662,.65,.633,1.)
    ramp[2].color = (.78,.736,.582,1.)
    n['Gris et ocres du parement'].color_ramp.elements[0].color = (.41,.394,.385,1.)


def _granite(m, teinte=None, assises=False):
    arbre = m.node_tree
    noeuds = arbre.nodes
    if teinte:
        next(x for x in noeuds if x.label=='Nuance du bloc').inputs[1].default_value = teinte
    if assises:
        lits = next(x for x in noeuds if x.label=='Lits du remplage')
        lits.inputs['Color1'].default_value = (.635,.65,.686,1.)
        lits.inputs['Color2'].default_value = (1.35,1.26,1.11,1.)
        lits.inputs['Mortar'].default_value = (.435,.445,.43,1.)
        lits.inputs['Mortar Smooth'].default_value = .81
    # Les taches claires étaient également multipliées par le gain de la
    # pierre. Réduire leur opacité et conserver un bord irrégulier.
    masque = noeuds['Color Ramp.001'].color_ramp.elements
    masque[0].position = .315
    masque[1].position = .35
    masque[1].color = (.64,.64,.64,1.)
    depots = noeuds['Color Ramp.002'].color_ramp.elements
    depots[2].color = (.49,.485,.437,1.)
    depots[3].color = (.525,.516,.495,1.)

    bs = next(x for x in noeuds if x.type=='BSDF_PRINCIPLED')
    cible = bs.inputs['Base Color']
    source = cible.links[0].from_socket

    def ajouter(type_, label, dx, dy):
        x = noeuds.new('ShaderNode'+type_)
        x.label = label
        x.location = (bs.location.x+dx,bs.location.y+dy)
        return x

    # Même bruit spatial sur les maillages distincts. L'étirement vertical
    # suit le ruissellement sans déplacer le grain fin ni les lits de pose.
    pos = ajouter('NewGeometry','Façade nord',-1280,1050)
    axe = ajouter('VectorMath','Sens de la pluie',-1040,1050)
    axe.operation = 'MULTIPLY'
    axe.inputs[1].default_value = (1.,1.,.334)
    pluie = ajouter('TexNoise','Coulures sur la taille',-800,1050)
    pluie.inputs['Scale'].default_value = 2.48
    pluie.inputs['Detail'].default_value = 4.7
    pluie.inputs['Roughness'].default_value = .72
    tons = ajouter('ValToRGB','Dépôts gris et ocre',-565,1050)
    r = tons.color_ramp.elements
    r[0].position, r[0].color = .322, (.535,.55,.58,1.)
    r[1].position, r[1].color = .693, (1.16,1.155,1.14,1.)
    r.new(.44).color = (.887,.785,.645,1.)
    r.new(.526).color = (1.01,1.003,1.,1.)
    mix = ajouter('MixRGB','Patine du remplage',-235,690)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .95 if assises else .74
    lien = arbre.links.new
    lien(pos.outputs['Position'],axe.inputs[0])
    lien(axe.outputs[0],pluie.inputs['Vector'])
    lien(pluie.outputs['Fac'],tons.inputs[0])
    lien(tons.outputs['Color'],mix.inputs[2])
    lien(source,mix.inputs[1])
    lien(mix.outputs[0],cible)


def appliquer():
    r, a, b, p = [bpy.data.objects[k].data for k in (REMPLAGE,ROULEAUX,BRAS,PIGNON)]
    if r.get(SIGNATURE):
        return dict(deja_applique=True)
    assert all(mesh.users==1 for mesh in (r,a,b,p))
    assert all(a.materials[i]==r.materials[i+4] for i in range(3))
    assert p.materials[7]==r.materials[2]
    assert b.materials[14].name=='Archivolte • lits autour des oculi'
    stats = _metrique(r)
    copies = []

    def copie(source, nom):
        m = source.copy()
        m.name = 'Accord nord • '+nom
        copies.append(m.name)
        return m

    g = copie(p.materials[7], 'pignon et lichens gris')
    _pignon(g)
    p.materials[7] = r.materials[2] = g
    t = copie(b.materials[14], 'assises des écoinçons')
    _granite(t,(1.142,1.185,1.27),True)
    b.materials[14] = t
    j = copie(r.materials[1], 'piédroits et ogives')
    _granite(j)
    r.materials[1] = j
    for i, (nom,teinte) in enumerate((
        ('blond',(1.28,1.335,1.446)), ('clair',(1.578,1.636,1.789)),
        ('patiné',(.978,1.018,1.128)), ('joints',(.489,.518,.567)))):
        bloc = copie(a.materials[i],nom)
        _granite(bloc,teinte)
        a.materials[i] = bloc
        if i < 3:
            r.materials[4+i] = bloc
    r[SIGNATURE] = True
    return dict(materiaux=copies, uv=stats)
