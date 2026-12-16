"""Adaptation de la vue et du ciel. Les clés de la scène 25 sont reportées sans rééchantillonnage."""
import bpy
from mathutils import Vector
from mouvement import N
def eclairer(v,v25,rep):
    v.world=v25.world.copy();v.world.name='RF • Jour de la baie'
    arbre=v.world.node_tree
    arbre.animation_data_clear()
    ciel=arbre.nodes['Background'].inputs[1]
    for t,e,d in [(0,.86,4.33),(14,.81,4.31),(20,.43,3.81),(24,.48,2.43),(30,.64,2.42),
                  (36,.38,2.89),(43,.54,2.81),(49,.6,1.74),(55,.49,2.08),
                  (60,.28,4.16),(66,.19,4.91),(79,.31,5.12),(88,.12,4.36)]:
        v.view_settings.exposure=e;v.view_settings.keyframe_insert(data_path='exposure',frame=1+24*t)
        ciel.default_value=d;ciel.keyframe_insert(data_path='default_value',frame=1+24*t)
    for item,nom,src in [(ciel,'default_value',v25.world.node_tree),(v.view_settings,'exposure',v25)]:
        courbe,=src.animation_data.action.fcurves
        for cle in courbe.keyframe_points:
            t,val=cle.co
            setattr(item,nom,val);item.keyframe_insert(data_path=nom,frame=int(t)+N)
    c=bpy.data.collections.new('RF • Lumière des liaisons');v.collection.children.link(c)
    def lampe(n,p,t,w,r,ton=(1.,.77,.53),h=None):
        d=bpy.data.lights.new('RF • '+n,'AREA');d.energy=w;d.color=ton;d.size=r
        if h:d.shape='RECTANGLE';d.size_y=h
        else:d.shape='DISK'
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o);o.location=p
        o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    bleu=(.702,.849,1.)
    for x in (20.25,25.8,31.35,36.9,42.45,48):
        lampe('Jour réfléchi des lancettes',(x,8.53,13.27),(x-.36,1.15,9.),93.,2.56,bleu,3.44)
    lampe('Reflet du dallage',(21.27,2.55,9.28),(21.,1.28,16.),58.,3.7,(1.,.835,.69))
    lampe('Ébrasement ouest',(19.1,.07,11.49),(19.11,-3.95,10.38),31.,1.37,bleu)
    for y in (-4.64,-7.05):
        lampe('Jours du retour',(31.78,y,8.37),(26.47,y,6.75),140.,.718,bleu,3.11)
    lampe('Ressaut du noyau',(28.17,-4.45,9.9),(24.6,-5.55,9.5),36.,1.88,bleu)
    lampe('Dalles et tailloirs',(26.23,-7.51,6.31),(23.24,-6.49,3.03),51.,1.65,bleu)
    lampe('Dernière volée',(23.11,-3.68,4.84),(23.11,-1.55,1.69),29.,.9,bleu)
    for a,h0,h1,y,nb in [(23.63,9.,5.55,-6.01,20),(24.25,2.44,5.55,-8.45,18)]:
        for j in (2,nb//2,nb-3):
            x=a+.31*(j+.5);h=h0+(h1-h0)*(j+.5)/nb
            lampe('Rebond sous la grille',(x,y+.112,h+.404),(x,y+.442,h),2.35,.095,(1.,.617,.326))
    # Les appliques et les rebonds des jours latéraux de la scène de tournage
    # sont recréés sans les animations de changement de saison.
    for i in range(1,8):
        x=16.69+4.2775*i
        for k in (-1,1):
            lampe('Contre-jour sur les lames',(x,3.5+4.86*k,15.81),(x,3.5+3*k,19.),62,.155,(1.,.669,.39),.32)
        lampe('Diffusion du midi',(x,-1.11,13.3),(x,5.7,10.15),94.,3.15,(.874,.928,1.),2.74)
    for k,x,step,ids in [(1,17.44,33.23/31,(1,6,10,15,20,25,29)),(-1,50.67,-28.76/27,(2,6,12,16,21,25))]:
        for j in ids:
            u=x+j*step+.36
            lampe('Lumière rasante du trumeau',(u,3.5+k*5.17,10.22),(u-.31,3.5+k*5.397,12.02),6.35,.165,(1.,.693,.379),.082)
    lampe('Franchissement du cloître',(14.91,3.5,11.02),(16.31,3.51,9.01),56.,1.35,bleu)
