"""Lecture des poses relues, dans la caméra existante du décor de production.

Après mod.prepare(scene, plan), conserver ses lumières et ses réglages.
Pour un repérage, remplacer mod.configure par piste.configure.
Dans la boucle d'animation de rendre.py, remplacer l'appel à mod.configure par
piste.image(s, a.shot, frame), avant l'insertion des clés. L'image locale 1
est le début du plan. Une clé de chaque côté du plan assure le flou de mouvement.

    from lecture_poses import Piste
    piste = Piste('poses-films.json', a.film)
"""
import json
from pathlib import Path

from mathutils import Quaternion, Vector


class Piste:
    def __init__(self, chemin, film):
        code, durees = {
            'lent': ('SC', (10, 13, 13, 14, 15, 19)),
            'drone': ('VM', (14, 6, 9, 8, 7, 9, 7)),
        }[film]
        poses = json.loads(Path(chemin).read_text(encoding='utf-8'))
        self.plans = {n: poses[f'{code}{n:02d}'] for n in range(1, len(durees)+1)}
        self.raccords = {1, 3, 6} if film == 'drone' else set()
        numero = 1
        for plan, duree in enumerate(durees, 1):
            if len(self.plans[plan]) != duree*24:
                raise ValueError(f'Durée incorrecte pour le plan {plan}')
            for pose in self.plans[plan]:
                if pose['image'] != numero:
                    raise ValueError(f'Image manquante ou décalée à {numero}')
                numero += 1

    def _pose(self, plan, image):
        lignes = self.plans[plan]
        if image == 0 and plan-1 in self.raccords:
            return self.plans[plan-1][-1]
        if image == len(lignes)+1 and plan in self.raccords:
            return self.plans[plan+1][0]
        return lignes[max(0, min(image-1, len(lignes)-1))]

    def image(self, scene, plan, image):
        """Pose à l'image locale du plan, y compris les deux clés de garde."""
        if not 0 <= image <= len(self.plans[plan])+1:
            raise IndexError(image)
        self._appliquer(scene, self._pose(plan, image))

    def configure(self, scene, plan, t):
        """Repérage à temps normalisé, interpolation entre deux images."""
        u = 1 + min(max(t, 0.), 1.) * (len(self.plans[plan])-1)
        a = self._pose(plan, int(u))
        b = self._pose(plan, int(u)+1)
        self._appliquer(scene, a, b, u-int(u))

    @staticmethod
    def _appliquer(scene, a, b=None, t=0.):
        cam = scene.camera
        if cam.parent or cam.constraints:
            raise ValueError('Utiliser une caméra libre dans le repère de la maquette.')
        if not b or not t:
            p = a
        else:
            p = a.copy()
            p['eye'] = Vector(a['eye']).lerp(Vector(b['eye']), t)
            p['rotation'] = Quaternion(a['rotation']).slerp(Quaternion(b['rotation']), t)
            for k in ('lens', 'shift_x', 'shift_y', 'expo'):
                p[k] += t * (b[k]-a[k])
        cam.location = p['eye']
        cam.rotation_mode = 'QUATERNION'
        cam.rotation_quaternion = p['rotation']
        data = cam.data
        data.type = 'PERSP'
        data.sensor_fit = 'HORIZONTAL'
        data.sensor_width = 36.
        data.dof.use_dof = False
        data.clip_start = p['near']
        data.clip_end = p['far']
        data.lens = p['lens']
        data.shift_x = p['shift_x']
        data.shift_y = p['shift_y']
        scene.view_settings.exposure = p['expo']
