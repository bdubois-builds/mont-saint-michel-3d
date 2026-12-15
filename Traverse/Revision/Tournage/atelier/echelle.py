"""Échelles et points d'appui, en mètres. Lancer dans Blender 4.5 ou bpy
en ligne de commande avec les chemins du .blend puis du JSON de sortie.
Lecture partielle, aucun enregistrement du fichier source.
"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def points(obj):
    ob = obj
    mat = np.array(ob.matrix_world)
    if obj.instance_collection:
        ob = next(k for k in obj.instance_collection.objects if k.type == 'MESH')
        mat[:3,3] -= mat[:3,:3] @ np.array(obj.instance_collection.instance_offset)
        mat = mat @ np.array(ob.matrix_world)
    xyz = np.empty((len(ob.data.vertices), 3), 'f')
    ob.data.vertices.foreach_get('co', xyz.ravel())
    return xyz @ mat[:3,:3].T + mat[:3,3]


def surface(obj):
    return BVHTree.FromPolygons(points(obj), [p.vertices[:] for p in obj.data.polygons])


def ecart(p, surfaces):
    origine = p + (0., 0., .018)
    return min((k - .018 for t in surfaces if
                (k := t.ray_cast(origine, (0.,0.,-1.), .35)[3]) is not None), default=np.inf)


def mesurer(source):
    cha = 'Saint-Pierre • Chaise de velours'
    tab = 'Saint-Pierre • Table et chemins de lin'
    auberge = 'Dalles en pierre blonde'
    four = 'Fournil • '
    support = ('Comptoirs,', 'Panière', 'Corbeilles,', 'Corbeille en osier',
               'Four à bois', 'Cloches', 'Planche,')
    produits = ('Croissant au beurre', 'Tartelette aux pommes', 'Pain aux raisins', 'Baguette',
                'Brioche', 'Levain', 'Campagne', 'miche', 'pains-varies', 'bannetons', 'sac-farine','pelle')
    bancs = ('Nef • banc','Croisée • banc','Croisillon méridional • banc','Chœur • banc')
    lanternes = 'lanterne'
    plancher = 'Plancher • chêne posé à joints perdus.002'
    noms = (cha,tab,auberge,lanternes,plancher) + bancs + tuple(four+n for n in support+produits)
    with bpy.data.libraries.load(str(source)) as (a, b):
        b.objects = [n for n in a.objects if n.startswith(noms)]
    sc = bpy.context.scene
    for ob in b.objects:
        sc.collection.objects.link(ob)
    bpy.context.view_layer.update()

    def groupe(pref):
        return [ob for ob in b.objects if ob.name.startswith(pref) and
                (ob.type == 'MESH' or ob.instance_collection)]

    def bornes(valeurs):
        valeurs = list(v for v in valeurs if np.isfinite(v))
        return [round(float(k),4) for k in (min(valeurs),max(valeurs))] if valeurs else None

    def dimensions(pref):
        items = groupe(pref)
        return dict(nombre=len(items), hauteur_m=bornes(np.ptp(points(o)[:,2]) for o in items))
    def mobilier(pref):
        dalle = surface(groupe(auberge)[0])
        bilan = dimensions(pref)
        delta, appuis, ecarts = [], [], {}
        for obj in groupe(pref):
            v = points(obj)
            p = v[v[:,2] < min(v[:,2]) + .001]
            # Séparer les quatre pieds, sans supposer des axes alignés sur le monde.
            while len(p):
                local = np.linalg.norm(p - p[0], axis=1) < .135
                e = [ecart(k, [dalle]) for k in p[local]]
                appuis.append(min(e))
                delta.extend(e)
                if min(e) > .004:
                    ecarts[obj.name] = bornes(e)
                p = p[~local]
        return dict(**bilan, groupes_appui=len(appuis), au_moins_un_contact_a_4mm=sum(abs(k)<.004 for k in appuis),
                    ecart_par_appui_m=bornes(appuis), points_sur_joint_ou_hors_dalle=sum(not np.isfinite(k) for k in delta),
                    points_testes=len(delta), a_relire=ecarts)
    plan = [surface(ob) for ob in groupe((plancher,) + tuple(four+n for n in support))]
    fournil = {}
    for cle in produits:
        info = dimensions(four+cle)
        ecarts, suspects, superposes = [], {}, []
        for ob in groupe(four+cle):
            v = points(ob)
            p = v[v[:,2] < min(v[:,2]) + .001]
            d = min(ecart(k,plan) for k in p)
            # Une pâtisserie empilée peut reposer sur ses voisines.
            if d > .007 and cle in ('Brioche','Croissant au beurre','Baguette','Levain','Campagne'):
                bvh = surface(ob)
                if any(bvh.overlap(t) for t in plan):
                    info.setdefault('appuis_lateraux', []).append(ob.name)
                    continue
                if any(vv != ob and min(points(vv)[:,2]) < min(v[:,2]) and
                       bvh.overlap(surface(vv)) for vv in groupe(four+cle)):
                    superposes.append(ob.name)
                    continue
                # Rechercher aussi les appuis obliques, par exemple les pains inclinés.
                d = min(d, min(ecart(k,plan) for k in v[v[:,2] < min(v[:,2]) + .04]))
            ecarts.append(d)
            if not np.isfinite(d) or abs(d) > .01:
                suspects[ob.name] = round(float(d),4) if np.isfinite(d) else None
        info.update(ecart_minimal_m=bornes(ecarts), contact_entre_produits=superposes, a_relire=suspects)
        fournil[cle] = info
    return dict(auberge=dict(chaises=mobilier(cha),tables=mobilier(tab)), fournil=fournil,
                abbatiale={n:dimensions(n) for n in bancs}, rue=dimensions(lanternes))


if __name__ == '__main__':
    bilan = mesurer(Path(sys.argv[-2]))
    Path(sys.argv[-1]).write_text(json.dumps(bilan, ensure_ascii=False, indent=2)+'\n')
