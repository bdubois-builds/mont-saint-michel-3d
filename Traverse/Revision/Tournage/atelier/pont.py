"""Mouillure irrégulière des pierres du pont, en unités du décor, stable en mouvement."""
import bpy

def appliquer():
    mat=bpy.data.materials['Pont • granit grisé']
    a=mat.node_tree
    pied=next(n for n in a.nodes if n.label=='Humidité à la base des culées')
    vert=pied.outputs[0].links[0].to_node
    assert vert.type=='MIX_RGB' and vert.blend_type=='MULTIPLY'
    pr=tuple(vert.inputs[2].default_value)
    coord=next(n for n in a.nodes if n.type=='TEX_COORD').outputs['Object']
    source=pied.inputs[0].links[0].from_socket
    def noeud(titre,nom,x,y):
        n=a.nodes.new('ShaderNode'+titre)
        n.label=nom
        n.location=x,y
        return n
    def calcul(op,titre,x,y,entree,b,c=0):
        n=noeud('Math',titre,x,y)
        n.operation=op
        a.links.new(entree,n.inputs[0])
        if isinstance(b,float):n.inputs[1].default_value=b
        else:a.links.new(b,n.inputs[1])
        if op=='MULTIPLY_ADD':n.inputs[2].default_value=c
        return n.outputs[0]
    def bruit(pas,titre,y):
        n=noeud('TexNoise',titre,-1890,y)
        n.inputs['Scale'].default_value=pas
        n.inputs['Detail'].default_value=4.5
        n.inputs['Roughness'].default_value=.64
        a.links.new(coord,n.inputs['Vector'])
        return n.outputs['Fac']
    # Échelle des coulures, puis des plages d'altération à l'intérieur d'une pierre.
    coulure=bruit(3.7,'Remontées capillaires',1510)
    taches=bruit(18.,'Lit de la pierre',1080)
    delta=calcul('MULTIPLY_ADD','Variation de la limite',-1560,1480,coulure,1.32,-.66)
    hauteur=calcul('ADD','Niveau de la mouillure',-1260,1410,source,delta)
    a.links.new(hauteur,pied.inputs[0])
    pied.inputs[1].default_value=67.29
    pied.inputs[2].default_value=66.43
    nuance=noeud('ValToRGB','Gris, brun et vert au pied du pont',-1240,1060)
    rampe=nuance.color_ramp
    rampe.elements[0].position=.31
    rampe.elements[0].color=(.56,.557,.441,1.)
    rampe.elements[1].position=.7
    rampe.elements[1].color=(.247,.367,.23,1.)
    a.links.new(taches,nuance.inputs[0])
    a.links.new(nuance.outputs[0],vert.inputs[2])
    assert all(l.is_valid for l in a.links)
    return dict(materiau=mat.name,filtre_initial=pr,niveaux=[67.29,66.43],echelles=[3.7,18.])
