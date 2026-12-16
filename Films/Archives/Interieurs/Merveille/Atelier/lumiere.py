"""Adaptation photométrique sur un seul ciel. Les sources de remplissage sont hors champ."""
import bpy
from mathutils import Vector
from reperes import *
from ouvrage import ESC
def eclairer(v,v22,rep):
    v.world=v22.world.copy();v.world.name='MV • Jour maritime'
    arbre=v.world.node_tree
    arbre.animation_data_clear()
    ciel=arbre.nodes['Background'].inputs[1]
    v.view_settings.view_transform='AgX';v.view_settings.look='AgX - Medium High Contrast'
    for t,e,d in [(0,-.38,2.52),(16,-.38,2.52),(23,.24,.39),(30,.324,.31),(50,.324,.31),(54,-.28,1.94),(60,-.956,4.84),
           (76,-.956,4.84),(81,-.26,2.61),(87,.075,1.784),(91,-.781,2.631),(96,-1.29,3.56),(113,-1.29,3.56),
           (120,-.74,2.72),(125,.08,.84),(159,.08,.84),(166,-.154,2.89),(173,-.237,3.2),(189,-.237,3.2),(199,-.416,3.51),(212,-.416,3.51)]:
        v.view_settings.exposure=e;v.view_settings.keyframe_insert(data_path='exposure',frame=1+round(24*t))
        ciel.default_value=d;ciel.keyframe_insert(data_path='default_value',frame=1+round(t*24))
    c=bpy.data.collections.new('MV • Lumière des liaisons');v.collection.children.link(c)
    def lampe(n,p,t,w,r,ton=(1.,.77,.53),h=None):
        d=bpy.data.lights.new('MV • '+n,'AREA');d.energy=w;d.color=ton;d.size=r
        if h:d.shape='RECTANGLE';d.size_y=h
        else:d.shape='DISK'
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o);o.location=p
        o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    bleu=(.702,.849,1.)
    lampe('Sortie du promenoir',(-26.535,-27.02,2.344),(-23.52,-25.28,.611),91,.874,bleu)
    lampe('Retour sur les assises',(-21.3,-27.14,2.813),(-23.3,-27.02,.01),87,1.39)
    lampe('Écho du jour haut',(-22.104,-21.095,3.745),(-22.105,-24.58,.519),78,.885,bleu)
    lampe('Sous la voûte',(-22.197,-22.446,1.729),(-21.773,-23.854,3.4),13,.58)
    lampe('Galerie',(-21.505,-19.99,4.682),(-22.481,-18.499,2.14),103,1.63)
    for x,sg,ys in [(L,1,[-23.497]),(D,-1,[-24.49,-22.187])]:
        for y in ys:lampe('Témoin mural',(x+.094*sg,y,sol(y)+.569),(AX,y+.142,sol(y)+.05),5,.085)
    for a,z in ESC:
        lampe('Jour du noyau',(*pol(a,R+.175),z+.45),(CX,CY,z+.16),93,.23,bleu,.745)
        lampe('Tableau éclairé',(*pol(a,R-.29),z+.71),(*pol(a+pi,R),z-.27),22,.322,bleu)
    for i in range(10):
        a=1.41+(FIN-.981-1.41)*i/9
        z=hauteur(a)
        lampe('Balisage de la vis',(*pol(a,R-.097),z+.401),(*pol(a+.14,.462),z-.24),4.82,.095,(1.,.588,.327))
        lampe('Réflexion de la pierre',(*pol(a,.691),z+1.973),(*pol(a-.219,.96),z+.476),10,.502,(1.,.846,.677))
    for z in (0,BAS):
        lampe('Ébrasement',(-29.19,-3.339,z+1.968),(-28.685,-3.93,z+.143),29,.617)
        lampe('Retour du palier',(*pol(0,.849),z+1.836),(*pol(-.38,.556),z+.516),12,.395,bleu)
    lampe('Seuil du cellier',(-26.01,-4.15,CELL+2.513),(-28.913,-3.655,CELL+.824),93,.887,bleu)
    # Un seul soleil à travers les baies. Les autres lampes de jour proviennent des salles.
    d=bpy.data.lights.new('MV • Éclaircie','SUN');d.energy=12.6;d.color=(1.,.86,.705);d.angle=.084
    o=bpy.data.objects.new(d.name,d);c.objects.link(o);o.parent=rep
    o.rotation_euler=Vector((.719,-.451,-.419)).to_track_quat('-Z','Y').to_euler()
