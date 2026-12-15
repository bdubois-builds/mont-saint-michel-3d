"""Copie Z linéaire en précision demi-flottante pour l'obturateur du travelling."""
from pathlib import Path
import bpy
def profondeur(s):
    s.use_nodes=True
    g=s.node_tree;g.nodes.clear()
    s.view_layers[0].use_pass_z=True
    rendu=g.nodes.new('CompositorNodeRLayers')
    image=g.nodes.new('CompositorNodeComposite')
    z=g.nodes.new('CompositorNodeOutputFile')
    z.format.file_format='OPEN_EXR'
    z.format.color_depth='16'
    z.format.color_mode='BW'
    z.format.exr_codec='ZIP'
    z.base_path=str(Path.cwd())
    g.links.new(rendu.outputs['Image'],image.inputs[0])
    g.links.new(rendu.outputs['Depth'],z.inputs[0])
    s.render.use_compositing=True
    return z
