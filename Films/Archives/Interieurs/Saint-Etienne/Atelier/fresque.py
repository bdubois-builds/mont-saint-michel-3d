"""Fragment peint. Cliché AlSepPhoenix, Wikimedia Commons CC BY 4.0.
L'image source est empaquetée sans retouche. Reprojection limitée à l'enduit du panneau.
"""
import bpy,math
from pathlib import Path
from tailleur import *
def poser(col,parent,mats):
    tableau=Pierres('Fresque de l’infirmerie • enduit et châssis')
    # Pixels repères du secteur peint, en partant de la cassure basse à droite.
    pts=[(676,541),(731,494),(705,414),(674,348),(647,297),(614,247),
         (566,194),(530,155),(472,107),(417,69),(365,38),(307,10),
         (213,3),(198,24),(137,539)]
    def cle(u,v):
        t=(542-v)/539
        return (.163+2.179*(u-131-t*63)/(603-27*t),3.009+2.256*t)
    forme=Polygon([cle(*p) for p in pts])
    tableau.extrusion(forme.buffer(.012,join_style=2),murx(.078),-.034,.036,'brun')
    tableau.extrusion(forme,murx(.126),-.016,.0,'fond')
    ob=tableau.finir(col,mats,parent)
    im=bpy.data.images.load(str(Path(__file__).with_name('Fresque-AlSepPhoenix.jpg')))
    im.name='SE • Fresque de l’infirmerie • AlSepPhoenix • CC BY 4.0'
    im.pack();im.filepath='//Atelier/Fresque-AlSepPhoenix.jpg'
    im['Auteur']='AlSepPhoenix'
    im['Licence']='https://creativecommons.org/licenses/by/4.0/'
    im['Source']='https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chapelle_Saint-Etienne_-_Fresque_infirmerie.jpg'
    m=mats['fond'].copy();m.name='SE • Pigments sur enduit • AlSepPhoenix'
    nt=m.node_tree;b=nt.nodes['Principled BSDF']
    txt=nt.nodes.new('ShaderNodeTexImage');txt.location=(258,1427);txt.image=im
    m1=nt.nodes.new('ShaderNodeMixRGB');m1.location=(776,1037);m1.blend_type='MULTIPLY'
    base=b.inputs['Base Color']
    nt.links.new(base.links[0].from_socket,m1.inputs[2])
    nt.links.new(txt.outputs[0],m1.inputs[1]);m1.inputs[0].default_value=.305
    nt.links.new(m1.outputs[0],base)
    # Les chants gardent leur épaisseur et leur teinte de terre.
    me=ob.data;me.materials.append(m)
    uv=me.uv_layers.new(name='Correspondance au fragment')
    for f in me.polygons:
        if f.normal.x>.95 and f.center.x>.125:
            f.material_index=len(me.materials)-1
        for i in f.loop_indices:
            p=me.vertices[me.loops[i].vertex_index].co
            t=max(0,min(1,(p.z-3.009)/2.256))
            u=((p.y-.163)/2.179*(603-27*t)+131+t*63)
            uv.data[i].uv=(u/860.,1-(542-539*t)/572.)
    # Pattes de retenue visibles sous le châssis.
    fix=Pierres('Pattes de la peinture murale')
    for y in (.322,1.263,2.):
        fix.bloc(.021,.14,y-.022,y+.022,2.979,3.037,'fer')
    fix.finir(col,mats,parent,.002,2)
