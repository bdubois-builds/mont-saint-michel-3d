"""Essai de la lecture animée sur une caméra Blender sans décor."""
import sys
import bpy
import numpy as np

from lecture_poses import Piste
from verifier_mouvement import angle

def verifier(chemin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    total = 0
    for film in ['lent', 'drone']:
        piste = Piste(chemin, film)
        for n, poses in piste.plans.items():
            scene = bpy.data.scenes.new(f'{film}-{n}')
            bpy.context.window.scene = scene
            cam = bpy.data.objects.new('Essai', bpy.data.cameras.new('Essai'))
            scene.collection.objects.link(cam)
            scene.camera = cam
            for t in [.015, .5, .985]:
                piste.configure(scene, n, t)
            precedente = None
            for i in range(len(poses)+2):
                piste.image(scene, n, i)
                q = cam.rotation_quaternion.copy()
                if precedente:
                    q.make_compatible(precedente)
                precedente = q.copy()
                cam.rotation_quaternion = q
                for prop in ['location', 'rotation_quaternion']:
                    cam.keyframe_insert(data_path=prop, frame=i)
                for prop in ['lens', 'shift_x', 'shift_y']:
                    cam.data.keyframe_insert(data_path=prop, frame=i)
                scene.keyframe_insert(data_path='view_settings.exposure', frame=i)
            dg = bpy.context.evaluated_depsgraph_get()
            for i, attendu in enumerate(poses, 1):
                scene.frame_set(i)
                c = cam.evaluated_get(dg)
                assert np.linalg.norm(np.subtract(c.matrix_world.translation, attendu['eye'])) < 1e-4
                assert angle(c.matrix_world.to_quaternion(), attendu['rotation']) < 1e-3
                assert abs(scene.evaluated_get(dg).view_settings.exposure-attendu['expo']) < 1e-5
                assert all(abs(getattr(c.data, p)-attendu[p]) < 1e-5 for p in ['lens','shift_x','shift_y'])
                assert c.data.clip_start == attendu['near'] and c.data.clip_end == attendu['far']
                total += 1
            print(f'{film} {n} • {len(poses)} poses conformes')
    print(total, 'poses contrôlées')

if __name__ == '__main__':
    verifier(sys.argv[-1])
