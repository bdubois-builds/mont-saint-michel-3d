"""Éclairage du décor et accords des prises. Valeurs RGB linéaires."""
import json
from pathlib import Path
from math import radians
from mathutils import Vector
import bpy

def soleil(s,film):
    sun=s.objects['Soleil du sud-ouest']
    fill=s.objects['Réverbération • nord']
    rasant=s.objects['Soleil • lumière rasante']
    fill.data.color=(.855,.91,1.)
    rasant.data.color=(1.,.677,.384)
    if film=='TR':
        sun.data.color=(1.,.862,.719)
        fill.data.energy=.64
        rasant.data.energy=29.5
    elif film=='VM':
        sun.rotation_euler=Vector((.88,.34,-.35)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=4.3
        sun.data.angle=.016
        sun.data.color=(1.,.83,.631)
        fill.data.energy=.53
        rasant.data.energy=28.2
    elif film=='SC':
        sun.rotation_euler=Vector((.924,.337,-.334)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=4.05
        sun.data.angle=radians(.68)
        sun.data.color=(1.,.793,.565)
        fill.data.energy=.49
        rasant.data.energy=27.8
    else:raise ValueError(film)

def appliquer():
    s=bpy.context.scene
    soleil(s,'TR')
    m=bpy.data.materials['Verre en losange • chœur, triforium et chapelles']
    n=next(n for n in m.node_tree.nodes if n.label=='Jour diffus à travers les carreaux')
    entree=n.inputs['Strength']
    initial=entree.default_value
    assert abs(initial-2.08)<1.e-5 and not entree.is_linked
    # Ce nœud ne pilote ni les ombres ni le flux d'éclairage indirect.
    entree.default_value=1.67
    return {'materiau':m.name,'noeud':n.label,'avant':initial,'apres':entree.default_value}

def appliquer_poses(tout):
    films=json.loads((Path(__file__).resolve().parents[1]/'mesures/poses-films-tournage.json').read_text())
    for k,p in list(tout.items()):
        if k[:2] in ('SC','VM'):
            tout[k]=next(v for v in films[k[:4]] if v['image']==p['image'])
        if k=='V18-03':p['expo']+=.42
