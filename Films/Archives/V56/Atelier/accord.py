"""Essai de raccord en mémoire. Conserve la couleur d’origine en entrée et se neutralise par le facteur."""
import bpy
from granit import TONS
NOM='V56 • Accord avec la courtine'
COEF=(1.314,1.312,1.147)
def appliquer(dose=1.):
    assert 0<=dose<=1
    resultat=[]
    for k,(nom,_) in TONS.items():
        if not k.startswith('ter') and k!='mortier':continue
        m=bpy.data.materials['V56 • '+nom]
        assert m.use_nodes and not m.library
        t=m.node_tree
        bs=next(a for a in t.nodes if a.type=='BSDF_PRINCIPLED')
        base=bs.inputs['Base Color']
        n=t.nodes.get(NOM)
        if n is None:
            assert len(base.links)==1
            src=base.links[0].from_socket
            assert src.node.label=='Patine des murs sud',m.name
            n=t.nodes.new('ShaderNodeMixRGB')
            n.name=n.label=NOM;n.blend_type='MULTIPLY'
            n.location=(301,417)
            t.links.new(src,n.inputs[1])
            t.links.new(n.outputs[0],base)
        n.inputs[0].default_value=dose
        n.inputs[2].default_value=(*COEF,1)
        assert len(base.links)==1 and base.links[0].from_node==n
        assert n.inputs[1].links[0].from_node.label=='Patine des murs sud'
        resultat.append(m.name)
    assert len(resultat)==9
    return resultat

