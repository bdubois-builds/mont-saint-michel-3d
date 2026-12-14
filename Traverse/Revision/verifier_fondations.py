"""Contrôler le composant Profondeurs 1.0 sans l'enregistrer. Blender 4.5 ou bpy 4.5."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / 'scripts')]
from crypte_lien import h
from fondations import appliquer


def indexer(scene, sol):
    """Utiliser le repère mondial et les mêmes objets marqués sol que la navigation."""
    sommets, triangles = [], []
    for objet in scene.objects:
        if objet.type != 'MESH' or bool(objet.get('sol')) != sol:
            continue
        m = objet.data
        m.calc_loop_triangles()
        xyz = np.empty(3*len(m.vertices), np.float32)
        m.vertices.foreach_get('co', xyz)
        mat = np.array(objet.matrix_world)
        pts = xyz.reshape(-1,3) @ mat[:3,:3].T + mat[:3,3]
        faces = np.empty(3*len(m.loop_triangles), np.int32)
        m.loop_triangles.foreach_get('vertices', faces)
        triangles.extend((faces.reshape(-1,3) + len(sommets)).tolist())
        sommets.extend(pts.tolist())
    return BVHTree.FromPolygons(sommets, triangles, all_triangles=True)


def sonder(scene, points):
    sols, murs = indexer(scene, True), indexer(scene, False)
    bas = Vector((0,0,-1))
    haut = -bas
    mesures = []
    for x,y,z in points:
        p = sols.ray_cast(Vector((x,y,z+.24)), bas, .48)[0]
        obstacle = murs.ray_cast(Vector((x,y,z+.055)), haut, 1.845)[0]
        mesures.append((np.nan if p is None else p.z-z, obstacle is not None))
    return np.array(mesures).T


def empreintes():
    """Comparer au fichier sauvegardé les positions, la topologie, les indices et la patine."""
    def lire(donnees, nom, n=1, type_='i4'):
        tab = np.empty(n*len(donnees), dtype=type_)
        donnees.foreach_get(nom, tab)
        return tab

    resultat = {}
    for m in bpy.data.meshes:
        hachage = sha256(lire(m.vertices, 'co', 3, 'f4'))
        hachage.update(lire(m.loops, 'vertex_index'))
        hachage.update(lire(m.polygons, 'loop_total'))
        hachage.update(lire(m.polygons, 'material_index'))
        if 'Patine' in m.attributes:
            hachage.update(lire(m.attributes['Patine'].data, 'value', 1, 'f4'))
        resultat[m.name] = hachage.hexdigest()
    return resultat


def cameras():
    return {o.name:(tuple(o.location), tuple(o.rotation_euler), o.data.lens, o.data.shift_y)
            for o in bpy.context.scene.objects if o.type == 'CAMERA'}


def verifier(fichier_corrige=None):
    with np.load(ICI.parent/'scripts'/'crypte.npz') as grille:
        k,j,i = np.where(grille['height'] < 32767)
        x = grille['x'] + i*grille['d']
        y = grille['y'] + j*grille['d']
        z = grille['height'][k,j,i]
        points = np.array(h(x, y, z*.001)).T
        raccord = (z == 9000) & (y >= -1.88)
    bpy.ops.wm.open_mainfile(filepath=str(ICI.parent/'Construction'/'Profondeurs.blend'),
                             use_scripts=False, load_ui=False)
    scene = bpy.context.scene
    initial, cadrages = empreintes(), cameras()
    avant, obstacle_a = sonder(scene, points)
    bilan = appliquer()
    assert bilan.get('panneaux') == 2 and bilan.get('fûts') == 22, 'Utiliser la version 1.0 initiale'
    assert not appliquer(), 'La seconde application doit laisser la scène intacte'
    bpy.context.view_layer.update()
    apres, obstacle_b = sonder(scene, points)
    assert np.array_equal(np.isnan(avant), raccord)
    assert np.array_equal(np.isnan(apres), raccord)
    assert not np.any(obstacle_b > obstacle_a)
    ecart = float(np.nanmax(abs(apres-avant)))
    assert ecart < .01
    for objet in scene.objects:
        if objet.type == 'MESH':
            copie = objet.data.copy()
            try:
                assert not copie.validate(), objet.name
            finally:
                bpy.data.meshes.remove(copie)
    final = empreintes()
    assert cameras() == cadrages
    bilan['maillages_modifiés'] = sorted(n for n in final if final[n] != initial.get(n))
    if fichier_corrige:
        bpy.ops.wm.open_mainfile(filepath=str(Path(fichier_corrige).resolve()), use_scripts=False, load_ui=False)
        assert final == empreintes(), 'Écart entre le résultat en mémoire et la sauvegarde'
        assert cameras() == cadrages
        bilan['maillages_rouverts'] = len(final)
        bilan['caméras_vérifiées'] = len(cadrages)
    print(json.dumps(dict(cellules=len(points), sols=int(np.isfinite(apres).sum()),
                          raccord_refectoire=int(raccord.sum()), obstacles=int(obstacle_b.sum()),
                          variation_max_mm=round(ecart*1000, 3), bilan=bilan), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parametres = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    verifier(*parametres)
