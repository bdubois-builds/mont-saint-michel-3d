"""Mesurer dans le modèle les deux triangles très fins signalés sur la Merveille."""
from pathlib import Path
import json, sys
import bpy
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent)]
import controle
from vues import CADRES


def mesurer(scene, rapport):
    noms = ['Photo • ' + vue for vue in CADRES]
    with bpy.data.libraries.load(str(scene)) as (src, dst):
        dst.objects = ['Merveille', *noms]
    for objet in dst.objects:
        while objet:
            if objet.name not in bpy.context.scene.objects:
                bpy.context.scene.collection.objects.link(objet)
            objet = objet.parent
    bpy.context.view_layer.update()
    objets = bpy.context.scene.objects
    scan = objets['Merveille']
    mesh = scan.data
    plats = controle.uv_plats(mesh, True)
    sujets = np.flatnonzero(plats & (controle.tableau(mesh.polygons, 'area', 1, 'f4') > 1e-7))
    for n in noms:
        optique = objets[n].data
        assert optique.sensor_fit == 'HORIZONTAL' and optique.sensor_width == 36
    cam = np.array([objets[n].matrix_world.translation[:] for n in noms])
    bilan = []
    for idx in sujets:
        face = mesh.polygons[int(idx)]
        mat = mesh.materials[face.material_index]
        if not any(n.type == 'TEX_IMAGE' and controle.source_uv(n, set()) for n in mat.node_tree.nodes):
            continue
        assert len(face.vertices) == 3
        p = np.array([(scan.matrix_world @ mesh.vertices[i].co)[:] for i in face.vertices])
        a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
        arete = np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1).max()
        centre = p.mean(axis=0)
        dist = np.linalg.norm(cam - centre, axis=1)
        masque = mesh.attributes['Chœur'].data[int(idx)].value
        bilan.append(dict(face=int(idx), materiau=mat.name, centre_m=centre.tolist(), sommets_m=p.tolist(),
                          aire_mm2=a * 1e6, arete_max_mm=arete * 1000, hauteur_min_mm=2 * a / arete * 1000,
                          masque_choeur=bool(masque), camera_proche=noms[dist.argmin()],
                          distance_centre_m=float(dist.min())))
    result = {'cameras': len(cam), 'triangles': bilan}
    rapport.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(result)


if __name__ == '__main__':
    mesurer(*(Path(v).resolve() for v in sys.argv[sys.argv.index('--') + 1:]))
