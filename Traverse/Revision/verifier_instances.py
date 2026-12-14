"""Complément à Construction/preuve.py pour les instances de collections.

Exécuter après preuve.py dans le même processus Blender, sur le même graphe.
Le tableau de points doit rester celui qu'a enregistré lib.park. Aucun changement
des données Blender ni du bilan principal. Écrire dans un fichier distinct.
"""
from collections import Counter
from pathlib import Path

import numpy as np


def verifier(preuve, sortie):
    points, labels = preuve["points"], preuve["labels"]
    lib, dg = preuve["lib"], preuve["dg"]
    if points.dtype != np.float64 or points.shape != (len(labels), 3) or not points.flags.c_contiguous:
        raise ValueError("Tampon différent de celui du contrôle des passages")
    if "Village" not in labels:
        raise ValueError("Relancer preuve.py avec ETENDRE=1")
    # Réutiliser l'index spatial C++. Les résultats sont indépendants des
    # éventuels obstacles signalés dans le premier contrôle.
    hauteur = np.full(len(points), -99., dtype=np.float64)
    sols = np.full(len(points), -1, dtype=np.int32)
    obstacles = np.full_like(sols, -1)
    mailles = []
    for instance in dg.object_instances:
        if not instance.is_instance:
            continue
        obj = instance.object
        parent = instance.parent
        if obj.type != "MESH" or obj.hide_render or not len(obj.data.polygons):
            continue
        if parent and parent.hide_render:
            continue
        matrice = np.asarray(instance.matrix_world)
        rotation, translation = matrice[:3,:3], matrice[:3,3]
        boite = np.asarray(obj.bound_box) @ rotation.T + translation
        if np.any(boite.min(0) > [156, 155, 83]) or np.any(boite.max(0) < [-135, -367, 5.6]):
            continue
        mesh = obj.data
        co = np.empty(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get("co", co)
        xyz = np.ascontiguousarray(co.reshape(-1,3) @ rotation.T + translation, dtype=np.float64)
        mesh.calc_loop_triangles()
        tri = np.empty(3*len(mesh.loop_triangles), np.int32)
        mesh.loop_triangles.foreach_get("vertices", tri)
        mailles.append((parent.name + " / " if parent else "") + obj.name)
        lib.scan(len(mailles)-1, len(tri)//3, *[
            a.ctypes.data for a in (tri, xyz, hauteur, sols, obstacles)
        ])
    ids = np.flatnonzero(obstacles >= 0)
    lieux = [labels[i] for i in ids]
    objets = [mailles[obstacles[i]] for i in ids]
    np.savez_compressed(Path(sortie), p=points[ids], k=np.asarray(lieux, dtype=str),
                        obj=np.asarray(objets, dtype=str), maillages=len(mailles))
    print("Maillages instanciés examinés", len(mailles), "positions bloquées", len(ids), flush=True)
    for (lieu, objet), n in Counter(zip(lieux, objets)).most_common():
        print(lieu, objet, n, flush=True)
    return len(ids)
