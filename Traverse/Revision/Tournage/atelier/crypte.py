"""Préserver le flux diffus de la crypte et les fers devant les panneaux à contre-jour."""
import bpy

def appliquer():
    o=bpy.context.scene.objects['Mur occidental, déambulatoire et chapelles']
    src=bpy.data.materials['Lumière du jour • verre']
    index=o.data.materials.find(src.name)
    if index<0:raise RuntimeError('Vitrage des chapelles introuvable')
    assert o.data.users==1 and sum(f.material_index==index for f in o.data.polygons)>0
    m=src.copy()
    m.name='Gros Piliers • jour des cinq chapelles'
    t=m.node_tree
    b=t.nodes['Principled BSDF']
    x=b.inputs['Emission Strength']
    initial=x.default_value
    assert not x.is_linked and abs(initial-4.1)<1.e-5
    p=t.nodes.new('ShaderNodeLightPath')
    p.label='Jour visible depuis le déambulatoire'
    p.location=b.location.x-710,b.location.y-905
    v=t.nodes.new('ShaderNodeMath')
    v.label='Jour direct et reflets'
    v.operation='MAXIMUM'
    v.location=b.location.x-490,b.location.y-900
    for i,cle in enumerate(('Is Camera Ray','Is Glossy Ray')):
        t.links.new(p.outputs[cle],v.inputs[i])
    force=t.nodes.new('ShaderNodeMath')
    force.operation='MULTIPLY_ADD'
    force.label='Conserver le flux indirect'
    force.location=b.location.x-260,b.location.y-900
    force.inputs[1].default_value=1.69-initial
    force.inputs[2].default_value=initial
    t.links.new(v.outputs[0],force.inputs[0])
    t.links.new(force.outputs[0],x)
    assert all(l.is_valid for l in t.links)
    o.data.materials[index]=m
    return dict(objet=o.name,source=src.name,materiau=m.name,initial=initial,direct=1.69,indirect=initial)
