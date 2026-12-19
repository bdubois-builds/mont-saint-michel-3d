"""Passes de contrôle du même cadrage. Les modifications restent dans la scène de rendu temporaire."""
import bpy
def configurer(scene,mode):
    couche=scene.view_layers[0]
    if mode=='Relief':
        scene.use_nodes=False
        couche.use_pass_diffuse_color=False
        m=bpy.data.materials.new('Étude du modelé • gris mat')
        m.use_nodes=True
        tree=m.node_tree
        tree.nodes.clear()
        bs=tree.nodes.new('ShaderNodeBsdfDiffuse')
        bs.inputs['Color'].default_value=(.45,.45,.45,1.)
        bs.inputs['Roughness'].default_value=.55
        sortie=tree.nodes.new('ShaderNodeOutputMaterial')
        tree.links.new(bs.outputs[0],sortie.inputs['Surface'])
        couche.material_override=m
    elif mode=='Couleur':
        couche.material_override=None
        couche.use_pass_diffuse_color=True
        scene.use_nodes=True
        tree=scene.node_tree
        tree.nodes.clear()
        source=tree.nodes.new('CompositorNodeRLayers')
        source.layer=couche.name
        couche.update_render_passes()
        cible=tree.nodes.new('CompositorNodeComposite')
        couleur=next((c for c in source.outputs if c.name in ('DiffCol','Diffuse Color') and c.enabled),None)
        assert couleur is not None,[(c.name,c.enabled)for c in source.outputs]
        tree.links.new(couleur,cible.inputs['Image'])
    else:
        raise ValueError(mode)
    bpy.context.view_layer.update()
