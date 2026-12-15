"""Mesurer la lumière du chœur dans la scène du vol. À lancer avec bpy 4.5."""
import argparse
import json
import sys
from math import atan2, degrees
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOLEIL = 'Soleil • lumière rasante'
VERRE = 'Verre en losange • chœur, triforium et chapelles'
LARGEUR, HAUTEUR = 50, 180
# Limites de la zone des rayons en mètres, dans le repère monde du Mont.
MINIMUM = (1., -4., 79.)
MAXIMUM = (30., 12., 107.)
SOL = 80.6
DECALAGE = .0003


def eclairage(scene):
    """Le vol emploie la puissance VM définie dans reglages.soleil()."""
    sun = scene.objects[SOLEIL]
    direction = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    if sun.data.type != 'SUN' or direction.z >= 0:
        raise ValueError('Le soleil attendu est une source directionnelle descendante.')
    air = scene.objects['Atmosphère de l’abbatiale'].data.materials[0]
    milieu = next(n for n in air.node_tree.nodes if n.type == 'VOLUME_SCATTER')
    noeuds = bpy.data.materials[VERRE].node_tree.nodes
    jour = next(n for n in noeuds if n.label == 'Jour diffus à travers les carreaux')
    rampe = noeuds['Color Ramp'].color_ramp.elements

    def rgb(c):
        return [round(float(x), 5) for x in c[:3]]

    return dict(
        direction=list(direction), to_sun=list(-direction),
        energy=28.2, energy_blend=float(sun.data.energy),
        angle_rad=round(sun.data.angle, 6), color=rgb(sun.data.color),
        receiver=sun.light_linking.receiver_collection.name,
        blocker=sun.light_linking.blocker_collection.name,
        scatter=dict(color=rgb(milieu.inputs['Color'].default_value),
                     density=round(milieu.inputs['Density'].default_value, 6),
                     anisotropy=round(milieu.inputs['Anisotropy'].default_value, 5)),
        camera_strength=round(jour.inputs['Strength'].default_value, 5),
        indirect_strength=round(noeuds['Emission'].inputs['Strength'].default_value, 5),
        windows=[], grid='jour-libre.npy',
        grid_axes=('(5,180,50) float32, indices 3 à 7, de z0 à z1, tangent de '
                   '-width/2 à +width/2. Longueur en mètres après traversée du verre, '
                   'valeur nulle si occulté côté soleil. Mesure sur les maillages de base '
                   'des bloqueurs de l’Église haute en excluant le verre, plafonnée au plan Z 80,6 m.'),
        shadow_filter_palette=[rgb(stop.color) for stop in rampe],
        beam_color_linear_estimate=[1., .718, .428],
        angle_basis=('Azimuts depuis +X vers +Y en degrés. Normales vers l’extérieur, '
                     'direction du soleil de l’extérieur vers la nef. Centre de '
                     'l’enveloppe du vitrage en mètres.'))


def baie(obj, numero, vers_soleil):
    mesh = obj.data
    index = mesh.materials.find(VERRE)
    if index < 0:
        raise ValueError(f'Verre introuvable dans {obj.name}')
    sommets = np.array([obj.matrix_world @ p.co for p in mesh.vertices])
    vitrage = sommets[[i for p in mesh.polygons if p.material_index == index
                       for i in p.vertices]]
    # Séparer la verrière haute et le triforium dans les cinq travées.
    vitrage = vitrage[vitrage[:, 2] > 95.5]
    xy = vitrage[:, :2]
    n = np.linalg.svd(xy - xy.mean(0), full_matrices=False)[2][-1]
    if n[0] < 0:
        n = -n
    normale = np.r_[n, 0.]
    tangente = np.array([-n[1], n[0], 0.])
    t = vitrage @ tangente
    z0, z1 = vitrage[:, 2].min(), vitrage[:, 2].max()
    centre = (vitrage @ normale).mean() * normale + (t.min() + t.max()) / 2 * tangente
    centre[2] = (z0 + z1) / 2
    depart_ogive = vitrage[t > t.max() - DECALAGE, 2].max()
    return dict(id=numero, center=centre.tolist(), width=t.max() - t.min(),
                height=z1 - z0, z0=z0, z1=z1, arch_start=round(float(depart_ogive), 3),
                azimuth_deg=degrees(atan2(n[1], n[0])),
                normal=normale.tolist(), tangent=tangente.tolist(),
                cos_incidence=normale @ vers_soleil)


def obstacles(collection):
    """Arbre d'intersection des maillages de base qui projettent des ombres."""
    sommets, faces = [], []
    total = 0
    for obj in collection.all_objects:
        if (obj.type != 'MESH' or obj.hide_render or not obj.visible_shadow
                or obj.name.startswith('Atmosphère')):
            continue
        boite = np.array([obj.matrix_world @ Vector(v) for v in obj.bound_box])
        if (boite.min(0) > MAXIMUM).any() or (boite.max(0) < MINIMUM).any():
            continue
        mesh = obj.data
        xyz = np.empty((len(mesh.vertices), 3), 'f')
        mesh.vertices.foreach_get('co', xyz.ravel())
        xyz = xyz @ np.array(obj.matrix_world.to_3x3()).T + np.array(obj.matrix_world.translation)
        tri = np.empty((len(mesh.loop_triangles), 3), 'i')
        mesh.loop_triangles.foreach_get('vertices', tri.ravel())
        mt = np.empty(len(tri), 'i')
        mesh.loop_triangles.foreach_get('material_index', mt)
        opaque = np.array([not m.name.startswith(('Verre', 'Grisaille'))
                           for m in mesh.materials] or [True])
        garder = opaque[mt]
        for axe in range(3):
            valeurs = xyz[:, axe][tri]
            garder &= (valeurs.min(1) <= MAXIMUM[axe]) & (valeurs.max(1) >= MINIMUM[axe])
        tri = tri[garder]
        if not len(tri):
            continue
        idx, table = np.unique(tri.ravel(), return_inverse=True)
        sommets.append(xyz[idx])
        faces.append(table.reshape(-1, 3) + total)
        total += len(idx)
    print(len(faces), 'objets,', sum(map(len, faces)), 'triangles', flush=True)
    return BVHTree.FromPolygons(np.vstack(sommets).tolist(),
                                np.vstack(faces).tolist(), all_triangles=True)


def sonder(arbre, fenetre, direction):
    centre = Vector(fenetre['center'])
    tangente = Vector(fenetre['tangent'])
    carte = np.zeros((HAUTEUR, LARGEUR), 'f')
    rayons = np.linspace(-fenetre['width'] / 2, fenetre['width'] / 2, LARGEUR)
    for i, z in enumerate(np.linspace(fenetre['z0'], fenetre['z1'], HAUTEUR)):
        for j, x in enumerate(rayons):
            pt = centre + float(x) * tangente
            pt.z = z
            # Une première sonde vers le soleil élimine les points à l'ombre.
            if arbre.ray_cast(pt - DECALAGE * direction, -direction, 15.)[3] is not None:
                continue
            dist = arbre.ray_cast(pt + DECALAGE * direction, direction, 30.)[3]
            carte[i, j] = min(30. if dist is None else dist, (z - SOL) / -direction.z)
    return carte


def statistiques(fenetre, carte):
    fenetre['fraction_open_8m'] = float(np.mean(carte >= 8))
    fenetre['fraction_open_16m'] = float(np.mean(carte >= 16))
    fenetre['max_length'] = float(carte.max())
    fenetre['bands_8m_from_bottom'] = [round(float(np.mean(x >= 8)), 4)
                                      for x in np.array_split(carte, 9)]
    yy, xx = np.where(carte >= 8)
    if len(xx):
        u = (xx.mean() / (LARGEUR - 1) - .5) * fenetre['width']
        centre = np.array(fenetre['center']) + u * np.array(fenetre['tangent'])
        centre[2] = fenetre['z0'] + yy.mean() / (HAUTEUR - 1) * fenetre['height']
        fenetre['open_centroid_8m'] = centre.tolist()
    else:
        fenetre['open_centroid_8m'] = None


def mesurer(modele, sortie):
    bpy.ops.wm.open_mainfile(filepath=str(modele.resolve()), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    if scene.frame_current != 398:
        scene.frame_set(398)
    resultats = eclairage(scene)
    arbre = obstacles(scene.objects[SOLEIL].light_linking.blocker_collection)
    cartes = []
    for k in range(3, 8):
        obj = scene.objects[f'Élévation {k:02d} • grande arcade, triforium et verrière']
        fenetre = baie(obj, k, np.array(resultats['to_sun']))
        carte = sonder(arbre, fenetre, Vector(resultats['direction']))
        statistiques(fenetre, carte)
        print('Baie', k, 'à 8 m', f"{fenetre['fraction_open_8m']:.1%}", flush=True)
        resultats['windows'].append(fenetre)
        cartes.append(carte)
    sortie.mkdir(exist_ok=True, parents=True)
    np.save(sortie / resultats['grid'], np.stack(cartes))
    (sortie / 'jour.json').write_text(json.dumps(resultats, ensure_ascii=False,
                                                  indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modele', type=Path, required=True)
    parser.add_argument('--sortie', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None)
    mesurer(args.modele, args.sortie)
