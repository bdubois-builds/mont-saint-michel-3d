"""Appareil de granite et grisaille des élévations vus depuis le toit des chapelles."""
from verrieres import node
import bpy

def appliquer():
    # Le parement en pierre de taille existant du chevet est projeté dans
    # le repère global. Les assemblages radiaux partagent ainsi la même échelle.
    pierre=bpy.data.images['taille_couleur.jpg']
    bilan={}
    for nom in ('Granit blond • piles du chœur','Joints clairs • chaux et sable',
                'Taille fine • granit de la Merveille','Pierre ocrée du triforium'):
        m=bpy.data.materials[nom+' • revers']
        if m.get('msm_parements_360'):continue
        a=m.node_tree
        labels={n.label:n for n in a.nodes}
        geo=labels['Parement']
        k=labels['Vue extérieure directe'].outputs[0]
        l=labels['Soleil intérieur • compensation']
        bs=next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
        relief=bs.inputs['Base Color'].links[0].from_socket
        assert l.inputs[0].links[0].from_socket==relief
        x,y=l.location
        scale=node(a,'VectorMath','Échelle du parement',x-1510,y-1540)
        scale.operation='SCALE'
        scale.inputs['Scale'].default_value=.54
        a.links.new(geo.outputs['Position'],scale.inputs[0])
        texture=node(a,'TexImage','Pierre de la croisée',x-1280,y-1540)
        texture.image=pierre
        texture.projection='BOX'
        texture.projection_blend=.11
        a.links.new(scale.outputs[0],texture.inputs[0])
        # Le cliché de granite a une moyenne sRGB de 161, 151 et 129 sur 255.
        mult=node(a,'VectorMath','Lumière moyenne de la pierre',x-925,y-1540)
        mult.operation='MULTIPLY'
        a.links.new(texture.outputs[0],mult.inputs[0])
        mult.inputs[1].default_value=(2.34,2.71,3.65)
        teinte=node(a,'MixRGB','Modulation de la pierre extérieure',x-600,y-1540)
        teinte.blend_type='MULTIPLY'
        for i,v in enumerate([k,relief,mult.outputs[0]]):
            a.links.new(v,teinte.inputs[i])
        a.links.new(teinte.outputs[0],bs.inputs['Base Color'])
        a.links.new(teinte.outputs[0],l.inputs[0])
        m['msm_parements_360']=True
        bilan[nom]=pierre.name
    # Nuancer les reflets extérieurs par carreau, sans modifier la transmission.
    a=bpy.data.materials['Verre en losange • reflets ambrés et bleutés'].node_tree
    bs=next(n for n in a.nodes if n.label=='Reflet de la grisaille')
    if not bs.inputs['Base Color'].is_linked:
        x,y=bs.location
        col=node(a,'ValToRGB','Nuance du verre par losange',x-485,y-245)
        col.color_ramp.elements[0].color=(.002,.004,.009,1.)
        col.color_ramp.elements[1].color=(.007,.026,.037,1.)
        src=next(n for n in a.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='Nuance')
        a.links.new(src.outputs['Fac'],col.inputs[0])
        a.links.new(col.outputs[0],bs.inputs['Base Color'])
        bilan['verre']='Nuance'
    return bilan
