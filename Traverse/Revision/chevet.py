"""Compenser le soleil intérieur sur le revers du chevet, après matieres.py.

Ce réglage visuel est calibré pour le soleil lié à l'église à 31,5.
La transition se fait entre 32 et 38 m du centre de l'église. La compensation
reste inactive dans les vues rapprochées et sur les rayons indirects. En cas de nouvel éclairage, refaire
le contrôle en désactivant ce soleil avant de recalibrer la compensation.
"""
import bpy
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Construction'))
from espace import nef, ANG
from math import cos, sin, radians

PIERRES=('Granit blond • piles du chœur','Joints clairs • chaux et sable',
         'Taille fine • granit de la Merveille','Pierre ocrée du triforium',
         'Voûtains du déambulatoire','Enduit de chaux • voûtes',
         'Nef • granit de taille, veines et reprises','Chaux • rejointoiement',
         'Calcaire • sculpture')
BRAS=('Bras nord • quatre lancettes et trois oculi','Bras sud • baies en plein cintre et oculus')


def parement(m):
    copie=m.copy()
    copie.name=m.name+' • revers'
    a=copie.node_tree
    out=next(n for n in a.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    bs=out.inputs['Surface'].links[0].from_node
    x,y=out.location
    def ajout(type_,dx,dy,nom):
        n=a.nodes.new('ShaderNode'+type_)
        n.location=x+dx,y+dy
        n.label=nom
        return n
    # L'observateur doit être hors du volume englobant l'église.
    cam=ajout('VectorTransform',-980,-690,'Observateur')
    cam.vector_type='POINT'
    cam.convert_from='CAMERA'
    cam.convert_to='WORLD'
    dist=ajout('VectorMath',-740,-690,'Emprise de l’église')
    dist.operation='DISTANCE'
    a.links.new(cam.outputs[0],dist.inputs[0])
    dist.inputs[1].default_value=nef(-4.5,0,7.5)
    test=ajout('MapRange',-510,-690,'Observateur extérieur')
    test.interpolation_type='SMOOTHSTEP'
    a.links.new(dist.outputs['Value'],test.inputs[0])
    test.inputs[1].default_value=32.
    test.inputs[2].default_value=38.
    path=ajout('LightPath',-500,-955,'Trajet de la caméra')
    gate=ajout('Math',-250,-720,'Vue extérieure directe')
    gate.operation='MULTIPLY'
    a.links.new(test.outputs[0],gate.inputs[0])
    a.links.new(path.outputs['Is Camera Ray'],gate.inputs[1])
    # Ne pas rabattre de nouveau les faces qui tournent le dos au soleil.
    geo=ajout('NewGeometry',-990,-1430,'Parement')
    az,el=ANG-radians(16),radians(53)
    incidence=ajout('VectorMath',-740,-1430,'Incidence du soleil lié')
    incidence.operation='DOT_PRODUCT'
    a.links.new(geo.outputs['True Normal'],incidence.inputs[0])
    incidence.inputs[1].default_value=(cos(az)*cos(el),sin(az)*cos(el),sin(el))
    poids=ajout('Math',-480,-1430,'Pénombre')
    poids.operation='MULTIPLY'
    poids.use_clamp=True
    a.links.new(incidence.outputs['Value'],poids.inputs[0])
    poids.inputs[1].default_value=8.
    face=ajout('Math',0,-945,'Face extérieure exposée')
    face.operation='MULTIPLY'
    a.links.new(gate.outputs[0],face.inputs[0])
    a.links.new(poids.outputs[0],face.inputs[1])
    correction=ajout('VectorMath',0,-440,'Soleil intérieur • compensation')
    correction.operation='MULTIPLY'
    a.links.new(bs.inputs['Base Color'].links[0].from_socket,correction.inputs[0])
    k=.45 if m.name.startswith(('Enduit','Chaux')) else 1.
    correction.inputs[1].default_value=(.074*k,.121*k,.237*k)
    ext=ajout('BsdfDiffuse',210,-440,'Granit extérieur')
    a.links.new(correction.outputs[0],ext.inputs['Color'])
    a.links.new(bs.inputs['Normal'].links[0].from_socket,ext.inputs['Normal'])
    mix=ajout('MixShader',450,0,'Revers du chevet')
    for i,v in enumerate((face.outputs[0],bs.outputs[0],ext.outputs[0])):
        a.links.new(v,mix.inputs[i])
    out.location.x+=700
    a.links.new(mix.outputs[0],out.inputs['Surface'])
    return copie


def appliquer():
    copies={}
    objets=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.data.users!=1:
            continue
        if o.name not in BRAS and not (o.name.startswith(('Élévation ','Travée ')) and
                ('triforium et verrière' in o.name or 'chapelle' in o.name)):
            continue
        for i,m in enumerate(o.data.materials):
            if m and m.name in PIERRES:
                if m not in copies:
                    copies[m]=parement(m)
                o.data.materials[i]=copies[m]
                if o.name not in objets:
                    objets.append(o.name)
    vitre=bpy.data.materials.get('Verre en losange • reflets ambrés et bleutés')
    if vitre:
        for n in vitre.node_tree.nodes:
            if n.label=='Reflet de la grisaille' and n.type=='BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value=(.003,.007,.014,1.)
                n.inputs['Roughness'].default_value=.47
                n.inputs['Specular IOR Level'].default_value=.08
    return {'parements':objets,'copies':len(copies)} if objets else {}
