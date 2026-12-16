"""Adaptation de la vue et du ciel. Les clés de la scène 24 sont reportées sans rééchantillonnage."""
import bpy
from mathutils import Vector
from mouvement import N
def eclairer(v,v24,rep):
    v.world=v24.world.copy();v.world.name='HT • Jour de la baie'
    arbre=v.world.node_tree
    arbre.animation_data_clear()
    ciel=arbre.nodes['Background'].inputs[1]
    for t,e,d in [(0,.12,4.36),(8,.19,4.9),(21,.325,5.38),(29,.251,4.73),
                  (36,.44,1.84),(42,.45,1.38),(45,.19,1.47),(50,-.16,1.96),(61,-.16,1.96)]:
        v.view_settings.exposure=e;v.view_settings.keyframe_insert(data_path='exposure',frame=1+24*t)
        ciel.default_value=d;ciel.keyframe_insert(data_path='default_value',frame=1+24*t)
    for item,nom,src in [(ciel,'default_value',v24.world.node_tree),(v.view_settings,'exposure',v24)]:
        courbe,=src.animation_data.action.fcurves
        for cle in courbe.keyframe_points:
            t,val=cle.co
            setattr(item,nom,val);item.keyframe_insert(data_path=nom,frame=int(t)+N)
    c=bpy.data.collections.new('HT • Lumière des liaisons');v.collection.children.link(c)
    def lampe(n,p,t,w,r,ton=(1.,.77,.53),h=None):
        d=bpy.data.lights.new('HT • '+n,'AREA');d.energy=w;d.color=ton;d.size=r
        if h:d.shape='RECTANGLE';d.size_y=h
        else:d.shape='DISK'
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o);o.location=p
        o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
    bleu=(.702,.849,1.)
    lampe('Reflet sur les deux hottes',(20.91,5.739,4.72),(17.28,3.491,3.445),89,2.42,bleu)
    lampe('Ressaut de granit',(20.432,-3.913,4.571),(20.188,-1.746,1.161),31,.856,bleu)
    lampe('Jour du palier',(23.415,-7.95,5.739),(20.38,-6.312,2.449),43,1.693,bleu)
    lampe('Pierre de taille',(19.37,-7.873,4.947),(20.286,-8.59,3.962),13,.712)
    lampe('Sous le premier doubleau',(19.789,-10.21,4.764),(20.793,-12.08,2.641),17,.998,bleu)
    lampe('Réflexion de la crypte',(21.912,-13.037,4.518),(20.69,-11.604,3.481),19,.73,(1.,.84,.67))
    for x in (20.40,23.11):
        for y,sg in [(-2.217,1),(-3.166,-1),(-4.283,1)]:
            z=(.437-y)*2.44/5.14
            lampe('Reflet de la veilleuse',(x+sg*.63,y,z+.32),(x+sg*.12,y+.13,z-.009),3.1,.121,(1.,.559,.244))
    lampe('Retour de la porte est',(25.52,-3.68,3.93),(25.84,-2.24,1.06),32,.744,(1.,.765,.537))
    lampe('Appareil des trois portes',(25.72,3.98,5.43),(23.81,-1.28,2.64),61,2.12,bleu)

def verriere(o):
    # Un verre pour chaque paire de lancettes. Garder les plombs et les tableaux.
    r=o.copy();r.data=o.data.copy();r.name='HT • Les trois portes du mur sud'
    for idx,vert in ((11,False),(12,True)):
        initial=r.data.materials[idx]
        assert 'verre' in initial.name
        m=initial.copy();m.name='HT • '+('Émeraude du midi' if vert else 'Verrière claire du midi')
        a=m.node_tree;b=next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Metallic'].default_value=0.
        b.inputs['Transmission Weight'].default_value=.315 if vert else .247
        b.inputs['IOR'].default_value=1.501
        b.inputs['Roughness'].default_value=.192 if vert else .174
        p=a.nodes.new('ShaderNodeLightPath');p.location=b.location.x-740,b.location.y-835
        p.label='Rayons de prise de vue'
        mix=a.nodes.new('ShaderNodeMath');mix.operation='MAXIMUM'
        mix.location=b.location.x-501,b.location.y-841
        for i,cl in enumerate(['Is Camera Ray','Is Glossy Ray']):
            a.links.new(p.outputs[cl],mix.inputs[i])
        e=a.nodes.new('ShaderNodeMath');e.operation='MULTIPLY_ADD'
        e.label='Préserver le jour diffus derrière le réseau de plomb'
        e.location=b.location.x-265,b.location.y-845
        ref=b.inputs['Emission Strength']
        e.inputs[1].default_value=(.132 if vert else .305)-ref.default_value
        e.inputs[2].default_value=ref.default_value
        a.links.new(mix.outputs[0],e.inputs[0]);a.links.new(e.outputs[0],ref)
        r.data.materials[idx]=m
    return r
