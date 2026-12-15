"""Jour d'été entrant par les baies du lecteur et demi-jour des chapelles."""
import math,bpy
from mathutils import Vector
D=(-.17,1.,-.74)
def regler(s):
    if s.get('prise_rayons'):return
    s['prise_rayons']=1
    mur=s.objects['Mur sud et chaire • réfectoire']
    rayon=mur.matrix_world.to_3x3() @ Vector(D).normalized()
    sun=s.objects['Soleil du sud-ouest']
    sun.rotation_euler=rayon.to_track_quat('-Z','Y').to_euler()
    sun.data.energy=19.8
    sun.data.angle=.012
    sun.data.color=(1.,.789,.545)
    # Augmenter la transmission des rayons d’ombre tout en conservant la texture des vitres face à la caméra.
    for cote in ('sud','nord','est','ouest'):
        m=bpy.data.materials['Réfectoire • grisaille • '+cote]
        arbre=m.node_tree
        n=next(n for n in arbre.nodes if n.label=='Grisaille diffusante')
        n.inputs['Strength'].default_value=2.05 if cote=='sud' else 1.57
        if cote=='sud':
            base=arbre.nodes.get('Principled BSDF')
            chemin=next(n for n in arbre.nodes if n.type=='LIGHT_PATH')
            vis=arbre.nodes.new('ShaderNodeMath')
            vis.operation='MULTIPLY_ADD';vis.inputs[1].default_value=-.31;vis.inputs[2].default_value=.48
            vis.label='Jour à travers la grisaille';vis.location=base.location+Vector((-240.,-285.))
            arbre.links.new(chemin.outputs['Is Shadow Ray'],vis.inputs[0])
            arbre.links.new(vis.outputs[0],base.inputs['Alpha'])
    for o in s.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith('Éclairage de charpente'):
            o.data.energy=66
            o.data.color=(1.,.605,.305)
        elif o.name.startswith('Fenêtres • diffusion'):
            o.data.energy*=1.02
    bpy.context.view_layer.update()
