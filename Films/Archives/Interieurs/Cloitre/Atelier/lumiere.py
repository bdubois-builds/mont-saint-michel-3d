"""Préserver précisément le ciel et l’exposition à partir de la reprise."""
from mouvement import N
import bpy
from mathutils import Vector

def eclairer(v,orig,rep):
    v.world=orig.world.copy()
    v.world.name='CL • Lumière au-dessus du préau'
    arbre=v.world.node_tree
    arbre.animation_data_clear()
    ciel=arbre.nodes['Background'].inputs[1]
    for t,e,d in [(0,-.30,2.12),(3,-.47,1.98),(7,.016,2.17),(11,.16,2.30),
                (14.5,.31,2.60),(17.5,.61,2.89),(20,.72,3.67),(22,.68,3.98),
                (26,.74,4.1),(33,.75,4.16),(43,.62,4.23),(50,.8,4.28)]:
        v.view_settings.exposure=e;v.view_settings.keyframe_insert(data_path='exposure',frame=1+24*t)
        ciel.default_value=d;ciel.keyframe_insert(data_path='default_value',frame=1+24*t)
    for item,nom,src,dest in [(ciel,'default_value',orig.world.node_tree,arbre),(v.view_settings,'exposure',orig,v)]:
        courbe,=src.animation_data.action.fcurves
        for cle in courbe.keyframe_points:
            t,val=cle.co
            setattr(item,nom,val);item.keyframe_insert(data_path=nom,frame=int(t)+N)
        cible,=dest.animation_data.action.fcurves
        for ancien,point in zip(courbe.keyframe_points,list(cible.keyframe_points)[-len(courbe.keyframe_points):]):
            point.interpolation=ancien.interpolation
            point.handle_left_type=point.handle_right_type='FREE'
            point.handle_left=ancien.handle_left+Vector((N,0))
            point.handle_right=ancien.handle_right+Vector((N,0))
        cible.update()
    lot=bpy.data.collections.new('CL • Lumière indirecte de la galerie')
    v.collection.children.link(lot)
    def jour(n,p,t,w,r,h,ton):
        data=bpy.data.lights.new('CL • '+n,'AREA')
        data.color=ton;data.size=r;data.shape='RECTANGLE';data.size_y=h
        ob=bpy.data.objects.new(data.name,data);lot.objects.link(ob)
        ob.parent=rep;ob.location=p
        ob.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        ob.visible_camera=ob.visible_glossy=ob.visible_transmission=False
        for f,energie in [(1,w),(510,w),(746,0.)]:
            data.energy=energie;data.keyframe_insert(data_path='energy',frame=f)
    for y in [-4.7,-1.5,1.7,5.,7.87]:
        jour('Reflet du jardin',(10.82,y,10.89),(14.44,y,10.43),36,2.7,1.75,(.833,.92,1.))
        jour('Rebond du granit',(12.52,y,9.19),(12.56,y,12.9),29,1.94,2.73,(1.,.812,.616))
        jour('Revers des fûts',(13.34,y+.81,10.88),(11.23,y,10.92),19,2.7,1.95,(1.,.894,.763))
    for x in (-8.,-3.,2.,7.):
        jour('Arcade nord',(x,6.9,9.65),(x,9.45,12.63),36,3.75,1.87,(.87,.935,1.))
    # L’éclairage d’appoint de la scène 26 est vu de près au retour.
    # Seule la copie locale reçoit des clés, sans changer sa puissance après le raccord.
    parent=next(c for c in v.collection.children if c.name.startswith('RF • Lumière des liaisons'))
    source=next(ob for ob in parent.objects if ob.name.startswith('RF • Franchissement du cloître'))
    copie=parent.copy();copie.name='CL • Lumière du réfectoire'
    v.collection.children.unlink(parent);v.collection.children.link(copie)
    o=source.copy();o.name='CL • Reflet de l’embrasure'
    o.data=source.data.copy();o.data.animation_data_clear()
    copie.objects.unlink(source);copie.objects.link(o)
    for f,w in [(1,6.),(531,6.),(738,source.data.energy)]:
        o.data.energy=w;o.data.keyframe_insert(data_path='energy',frame=f)
    jour('Retour des trumeaux',(17.45,3.5,10.74),(14.7,3.5,10.65),9,1.15,1.63,(1.,.804,.66))

