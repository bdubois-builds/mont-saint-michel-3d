"""Adaptation photométrique sur un seul ciel. Les sources de remplissage sont hors champ."""
import bpy
from mathutils import Vector
from mouvement import AJOUT

def eclairer(v,v22,rep):
    v.world=v22.world.copy();v.world.name='CR • Jour maritime'
    arbre=v.world.node_tree
    arbre.animation_data_clear()
    ciel=arbre.nodes['Background'].inputs[1]
    v.view_settings.view_transform='AgX';v.view_settings.look='AgX - Medium High Contrast'
    suite=[(0,-.38,2.52),(16,-.38,2.52),(23,.24,.39),(30,.324,.31),(50,.324,.31),(54,-.28,1.94),(60,-.956,4.84),
           (76,-.956,4.84),(81,-.26,2.61),(87,.075,1.784),(91,-.781,2.631),(96,-1.29,3.56),(113,-1.29,3.56),
           (120,-.74,2.72),(125,.08,.84),(159,.08,.84),(166,-.154,2.89),(173,-.237,3.2),(189,-.237,3.2),(199,-.416,3.51),(212,-.416,3.51)]
    debut=[(0,-.16,1.96),(10,-.16,1.96),(14,.14,1.96),(20,.33,.68),(23,.33,.68),(27,-.52,2.23),(35,-.73,2.55),(41,-.58,2.44),(48,-.11,1.22),(51,.24,.79),(60,.24,.79),(64,-.33,1.28),(69,-.38,2.52)]
    for t,e,d in debut+[(t+AJOUT,e,d) for t,e,d in suite]:
        v.view_settings.exposure=e;v.view_settings.keyframe_insert(data_path='exposure',frame=1+round(24*t))
        ciel.default_value=d;ciel.keyframe_insert(data_path='default_value',frame=1+round(t*24))
    c=bpy.data.collections.new('CR • Lumière des liaisons');v.collection.children.link(c)
    def lampe(n,p,t,w,r,ton=(1.,.77,.53),h=None):
        d=bpy.data.lights.new('CR • '+n,'AREA');d.energy=w;d.color=ton;d.size=r
        if h:d.shape='RECTANGLE';d.size_y=h
        else:d.shape='DISK'
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o);o.location=p
        o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    bleu=(.702,.849,1.)
    lampe('Porte du déambulatoire',(9.311,5.745,3.038),(10.708,5.227,1.224),42,.71,bleu)
    lampe('Reflet au coude',(5.446,5.58,3.5),(6.691,5.83,1.196),38,.774)
    lampe('Dernière marche',(5.99,3.026,2.831),(3.04,2.774,1.19),14,.49,bleu)
    lampe('Retour sur le cintre',(-8.08,-2.91,3.682),(-6.219,-1.511,1.354),63,.827,bleu)
    lampe('Fond du palier',(-10.753,-1.893,3.612),(-11.723,-2.605,1.833),34,.865)
    lampe('Lumière de la descente',(-10.467,1.162,3.88),(-11.945,2.368,1.745),65,1.056,bleu)
    lampe('Réflexion de la rampe',(-14.233,1.22,2.342),(-13.07,2.239,.914),17,.56)
    lampe('Entre les arcs',(-18.276,1.545,1.176),(-16.053,1.864,-.67),54,.81,bleu)
    lampe('Entre les deux portes',(-18.426,.211,.997),(-19.145,-1.608,-1.02),23,.74,bleu)
    for x,y,z,sg in [(7.72,6.132,1.201,-1),(9.28,4.553,1.211,1),(-8.43,-3.407,1.672,1)]:
        lampe('Balise',(x,y+.083*sg,z),(x-.143,y+.57*sg,z-.532),5.5,.091,(1.,.531,.242))
    for x,sg in [(-12.421,1),(-13.587,-1),(-14.814,1),(-15.918,-1)]:
        z=1.225+(x+11.84)*2.365/4.5
        lampe('Marche éclairée',(x,1.467-sg*.79,z+.421),(x-.267,1.467,z-.07),6.5,.102,(1.,.588,.278))

    lampe('Reflet de la chapelle sud',(13.296,4.457,4.622),(10.263,3.645,1.487),118,2.116,(1.,.815,.636))
    lampe('Écho des voûtes',(12.094,8.89,2.987),(12.156,5.916,5.188),55,1.971,bleu)
