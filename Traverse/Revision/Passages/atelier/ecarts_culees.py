"""Écarts radiaux des trois soubassements au relevé Drones-Center de 2022.

Recopier mesurer.py et releve.py de Pinacles/atelier dans le même dossier,
ou ajouter Pinacles/atelier au PYTHONPATH. Lancer sous Python avec bpy.
Arguments dans l'ordre
  Traverse-Pinacles.blend Traverse-Passages.blend Drones-Center.glb
  recalage_Drones.json ecarts-culees.json

Les traits horizontaux partent de 2,99 m du centre, aux pas de 2° et 8 cm.
La hauteur examinée est limitée à la zone de reprise et le secteur angulaire,
à 66° de chaque côté du nez. Les résultats décrivent le calage local sur ce
relevé déjà utilisé pour la modélisation.
"""
import json
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

import culees
from mesurer import triangles
import plots
from verifier_culees import charger


def sondes(scene,reference):
    dg = bpy.context.evaluated_depsgraph_get()
    sorties = {}
    for j,(x,y,angle,_) in enumerate([*plots.AXES, (*culees.P[:2],-59.85362,0.)],1):
        nom = f'E{j:02}'
        for i in range(145 if j==3 else 56):
            z = 90.605 + i*.08
            for k in range(-66,67,2):
                a = radians(angle+k)
                d,e = np.cos(a),np.sin(a)
                origine = (x+2.99*d,y+2.99*e,z)
                direction = (-d,-e,0.)
                h,pt,n,f,o,m = scene.ray_cast(dg,origine,direction,distance=3.03)
                p = reference.ray_cast(origine,direction,3.03)[0]
                if h and p is not None:
                    sorties[nom,k,i] = np.linalg.norm(np.array(p)-np.array(pt))
    return sorties


def mesurer(source,scene,glb,recalage):
    v = triangles(glb,recalage).reshape(-1,3)
    t = BVHTree.FromPolygons(v,np.arange(len(v)).reshape(-1,3),all_triangles=True)
    avant = sondes(charger(source),t)
    apres = sondes(charger(scene),t)
    bilan = {}
    for nom in ('E01','E02','E03'):
        cles = [k for k in avant.keys() & apres.keys() if k[0]==nom]
        total = 67*(145 if nom=='E03' else 56)
        q = {'rayons':total,'communs':len(cles),'sans_triple_contact':total-len(cles)}
        for cle,donnees in (('avant',avant),('apres',apres)):
            ecarts = np.array([donnees[k] for k in cles])
            q[cle] = dict(mediane_m=float(np.median(ecarts)),
                          p90_m=float(np.quantile(ecarts,.9)),
                          p95_m=float(np.quantile(ecarts,.95)),
                          maximum_m=float(ecarts.max()))
        bilan[nom] = q
    return bilan


if __name__ == '__main__':
    source,scene,glb,recalage,rapport = map(Path,sys.argv[-5:])
    q = mesurer(source,scene,glb,recalage)
    rapport.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
