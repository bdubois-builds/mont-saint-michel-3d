"""Présence de matière aux trois culées sud. Lecture partielle sans sauvegarde.

Exemple de contrôle sur le fichier de départ et la copie de travail
    python verifier_culees.py Traverse-Pinacles.blend Traverse-Passages.blend resultat.json

Le test contrôle les trois supports sur leur demi-cercle sud, hors partie
arrière et sans les toits du premier plan. Les rayons sont des tests locaux
de continuité, indépendants de l'éclairage et de l'apparence de la matière.
"""
from collections import Counter
import json
from math import radians
from pathlib import Path
import sys

import bpy
import numpy as np

import culees
import plots


def charger(chemin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    with bpy.data.libraries.load(str(chemin.resolve()),link=False) as (source,copie):
        copie.objects = [n for n in source.objects if n in ('Abbatiale','Merveille',culees.TOUR)
                         or n.startswith(('Chevet •','Arcs-boutants •','Pinacle • E'))]
    for ob in copie.objects:
        s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    return s


def sonder(s):
    dg = bpy.context.evaluated_depsgraph_get()
    rays = {}
    for j,(x,y,angle,_) in enumerate([*plots.AXES, (*culees.P[:2],-59.85362,0.)],1):
        nom = f"E{j:02}"
        niveaux = 145 if j==3 else 29
        for i in range(niveaux):
            z = 90.605 + i*.08
            for k in range(-66,67,2):
                a = radians(angle+k)
                d,e = np.cos(a), np.sin(a)
                depart = (x+2.99*d,y+2.99*e,z)
                h,pt,n,f,o,m = s.ray_cast(dg,depart,(-d,-e,0.),distance=3.03)
                rays[nom,i,k] = o.name if h else None
    return rays


def comparer(avant,apres):
    assert avant.keys() == apres.keys()
    sorties = {}
    for nom in ('E01','E02','E03'):
        cles = [k for k in avant if k[0] == nom]
        scan = [k for k in cles if avant[k] == 'Abbatiale']
        sorties[nom] = dict(rayons=len(cles),
            sans_contact_avant=sum(avant[k] is None for k in cles),
            sans_contact_apres=sum(apres[k] is None for k in cles),
            atteignant_scan_avant=len(scan),
            cibles_de_ces_rayons_apres=dict(Counter(apres[k] for k in scan)))
    return sorties


if __name__ == "__main__":
    source,scene,rapport = map(Path,sys.argv[-3:])
    a = sonder(charger(source))
    b = sonder(charger(scene))
    bilan = comparer(a,b)
    rapport.write_text(json.dumps(bilan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assert not any(s["sans_contact_apres"] for s in bilan.values())
