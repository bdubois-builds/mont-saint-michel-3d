"""Cinq caméras de la Merveille et des Gros Piliers. Lancer python cameras.py avec bpy 4.5.

Génère Cameras-Rayons.blend dans le dossier de parcours.json, reglages.py et optique.py.
Le plan de travail est une scène vide. Aucun décor ni éclairage n'est importé.
"""
import json
import sys
from itertools import groupby
from pathlib import Path

import bpy
from mathutils import Quaternion
from math import dist

DOSSIER = Path(__file__).resolve().parent
sys.path.insert(0, str(DOSSIER))
from reglages import regler
from optique import profondeur


def interpolation(objet, mode):
    animation = objet.animation_data
    courbes = animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves
    for courbe in courbes:
        for cle in courbe.keyframe_points:
            cle.interpolation = mode
        courbe.update()


def construire(s, poses):
    s.name = "Merveille et Gros Piliers • 25 secondes"
    s.frame_start, s.frame_end = 1, len(poses)
    r = s.render
    r.engine = 'CYCLES'
    r.fps, r.fps_base = 24, 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = 2560, 1072, 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.use_motion_blur = r.use_sequencer = r.use_stamp = False
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '16'
    r.image_settings.compression = 4
    r.filepath = '//Rendus/v'
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.cycles.samples = 40
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_min_samples = 12
    s.cycles.adaptive_threshold = .018
    s.cycles.max_bounces = 8
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 4
    s.cycles.transparent_max_bounces = 16
    s.cycles.transmission_bounces = 8
    s.cycles.sample_clamp_indirect = 7
    s.cycles.use_denoising = True
    z = profondeur(s)
    z.base_path = '//Rendus/Profondeur/'
    z.file_slots[0].path = 'zv'

    groupe = bpy.data.collections.new('Merveille et Gros Piliers • Caméras')
    s.collection.children.link(groupe)
    for numero, (nom, plan) in enumerate(groupby(poses, key=lambda p: p['plan']), 1):
        data = bpy.data.cameras.new(nom)
        cam = bpy.data.objects.new(f"{numero:02} • {nom}", data)
        groupe.objects.link(cam)
        cam['plan'] = nom
        data.display_size = .35
        precedente = None
        for p in plan:
            i = p['frame'] + 1
            if precedente is None:
                marqueur = s.timeline_markers.new(nom, frame=i)
                marqueur.camera = cam
                if i == 1:
                    s.camera = cam
            regler(cam, p)
            rotation = Quaternion(p['rotation'])
            if precedente is not None:
                rotation.make_compatible(precedente)
            precedente = rotation
            cam.rotation_quaternion = rotation
            data.dof.focus_distance = p['focus']
            s.view_settings.exposure = p['expo']
            for attribut in ('location', 'rotation_quaternion'):
                cam.keyframe_insert(data_path=attribut, frame=i)
            for attribut in ('lens', 'shift_x', 'shift_y', 'clip_start', 'dof.focus_distance'):
                data.keyframe_insert(data_path=attribut, frame=i)
            s.keyframe_insert(data_path='view_settings.exposure', frame=i)
        interpolation(cam, 'LINEAR')
        interpolation(data, 'LINEAR')
    interpolation(s, 'CONSTANT')
    s.frame_set(1)
    bpy.context.view_layer.objects.active = s.camera
    s.camera.select_set(True)

    notice = bpy.data.texts.new('Lire avant utilisation')
    notice.write("""La lumière de la Merveille • 600 images à 24 i/s
Les images 1 à 360 parcourent le réfectoire, puis 361 à 600 la crypte.
Plans à 1, 145, 241, 361 et 481. Le JSON du calcul commence à 0.
Coordonnées mondiales de Traverse-Tournage.blend au temps 398.
Le fichier de caméras seul ne contient aucun décor.
Pour ajouter les caméras et la lumière à une copie de la maquette, utiliser
preparer.py. La diffusion des rayons en suspension est calculée ensuite à
partir de la profondeur EXR et des distances aux obstacles.
""")


def verifier(s, poses):
    assert len(s.objects) == 5 and all(o.type == 'CAMERA' for o in s.objects)
    assert sorted(m.frame for m in s.timeline_markers if m.camera) == [1, 145, 241, 361, 481]
    assert (s.frame_start, s.frame_end) == (1, 600)
    assert s.render.fps / s.render.fps_base == 24
    assert (s.render.resolution_x, s.render.resolution_y) == (2560, 1072)
    assert s.view_layers[0].use_pass_z and s.render.use_compositing
    sortie = next(n for n in s.node_tree.nodes if n.type == 'OUTPUT_FILE')
    assert (sortie.format.file_format, sortie.format.color_depth) == ('OPEN_EXR', '16')
    ecart = 0
    for i, p in enumerate(poses, 1):
        s.frame_set(i)
        cam = s.camera
        data = cam.data
        assert cam['plan'] == p['plan'], i
        ecart = max(ecart, dist(cam.matrix_world.translation, p['eye']))
        assert abs(Quaternion(p['rotation']).dot(cam.matrix_world.to_quaternion())) > .999999, i
        assert data.type == 'PERSP' and data.sensor_fit == 'HORIZONTAL'
        assert data.sensor_width == p.get('capteur', 36)
        assert abs(data.lens - p['lens']) < .00001
        assert abs(data.clip_start - p['near']) < .000001
        assert data.clip_end == p.get('far', 80000)
        assert data.shift_x == p.get('shift_x', 0) and data.shift_y == p['shift_y']
        assert not data.dof.use_dof
        assert abs(data.dof.focus_distance - p['focus']) < .00001
        assert abs(s.view_settings.exposure - p['expo']) < .00001
    assert ecart < .00001
    s.frame_set(1)
    print(f'{len(poses)} poses vérifiées. Écart maximal de position {ecart:.8f} m.')


if __name__ == '__main__':
    if not bpy.app.background or bpy.data.filepath:
        raise SystemExit('Lancer le script depuis un processus Python dédié avec bpy 4.5.')
    poses = json.loads((DOSSIER / 'parcours.json').read_text(encoding='utf-8'))
    assert [p['frame'] for p in poses] == list(range(600))
    fichier = str(DOSSIER / 'Cameras-Rayons.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    construire(bpy.context.scene, poses)
    verifier(bpy.context.scene, poses)
    bpy.ops.wm.save_as_mainfile(filepath=fichier, compress=True)
    bpy.ops.wm.open_mainfile(filepath=fichier, use_scripts=False, load_ui=False)
    verifier(bpy.context.scene, poses)
