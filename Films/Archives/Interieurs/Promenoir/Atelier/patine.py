"""Matériaux de la salle. Coordonnées métriques en espace monde, sans images externes."""
import bpy

def surface(nom,base,grain=.1,brillant=.62,teinte=None,bois=False,verre=0):
    m=bpy.data.materials.new("Promenoir • "+nom)
    m.diffuse_color=(*base,1)
    m.use_nodes=True
    N=m.node_tree.nodes
    li=m.node_tree.links.new
    p=N.get('Principled BSDF')
    p.location=(580,20)
    N.get('Material Output').location=(910,20)
    def node(typ,x,y):
        n=N.new('ShaderNode'+typ)
        n.location=x,y
        return n
    def connect(n,s,t,k):
        li(n.outputs[s],t.inputs[k])
    def mix(x,y,value,a,b):
        n=node('MixRGB',x,y)
        n.inputs[0].default_value=value
        n.inputs[1].default_value=(*a,1)
        n.inputs[2].default_value=(*b,1)
        return n
    g=node('NewGeometry',-1320,100)
    co=g.outputs['Position']
    if bois:
        v=node('VectorMath',-1100,120)
        v.operation='MULTIPLY'
        li(co,v.inputs[0]);v.inputs[1].default_value=(.36,6,7)
        co=v.outputs[0]
    def noise(x,y,scale,detail,rough=.58):
        n=node('TexNoise',x,y)
        li(co,n.inputs['Vector'])
        for k,t in [('Scale',scale),('Detail',detail),('Roughness',rough)]:
            n.inputs[k].default_value=t
        return n
    ombre=noise(-850,440,1.45 if verre else .78,5)
    gl=noise(-850,90,17,4)
    fine=noise(-850,-270,163 if not bois else 16,2.4)
    c=node('ValToRGB',-520,465)
    connect(ombre,0,c,0)
    ramp=c.color_ramp
    ramp.elements[0].position=.26
    ramp.elements[0].color=(*(teinte or tuple(.61*x for x in base)),1.)
    ramp.elements[1].position=.72
    ramp.elements[1].color=(*(x*1.23 for x in base),1.)
    ramp.elements.new(.48).color=(*base,1.)
    def variation(prev,n,x,y,k):
        f=mix(x-210,y-160,.5,(1-k,)*3,(1+k,)*3)
        connect(n,0,f,0)
        v=mix(x,y,1.,base,base)
        v.blend_type='MULTIPLY'
        connect(prev,0,v,1);connect(f,0,v,2)
        return v
    if "chaux patinée" in nom:
        # Les manques d'enduit suivent deux échelles de bruit, avec un bord vif.
        masque=noise(-838,790,2.1,7.5,.665)
        f=mix(-452,840,.29,base,base)
        connect(masque,0,f,1);connect(ombre,0,f,2)
        usure=node('ValToRGB',-191,855);connect(f,0,usure,0)
        r=usure.color_ramp
        r.elements[0].position=.374;r.elements[0].color=(.156,.133,.106,1)
        r.elements[1].position=.63;r.elements[1].color=(.63,.594,.535,1)
        for a,v in [(.427,(.291,.26,.231,1)),(.434,(.455,.425,.375,1)),(.48,(.55,.51,.464,1))]:
            r.elements.new(a).color=v
        v=variation(variation(usure,gl,-50,380,.64),fine,340,340,.64)
    else:
        v=variation(variation(c,gl,-50,380,.77),fine,340,340,.95)
        if nom.startswith('Maçonnerie'):
            # Patine claire au droit des pierres. L'altération se poursuit
            # au-delà du joint avec des coordonnées communes.
            q=noise(-848,804,2.22,6.9,.684)
            patine=node('ValToRGB',-450,812);connect(q,0,patine,0)
            r=patine.color_ramp
            r.elements[0].position=.489;r.elements[0].color=(0,0,0,1)
            r.elements[1].position=.651;r.elements[1].color=(.44,.44,.44,1)
            r.elements.new(.57).color=(.043,.043,.043,1)
            h=mix(104,871,.25,base,(.56,.54,.479))
            connect(patine,0,h,0);connect(v,0,h,1);v=h
    if not verre and not bois and grain>.19 and not nom.startswith(('Fer','Pavage','Dalle','Barlotières')):
        # Les pierres s'assombrissent au contact du sol. Décroissance
        # irrégulière sur les premières assises, hauteur en mètres NGF du projet.
        xyz=node('SeparateXYZ',-839,-731)
        li(co,xyz.inputs[0])
        t=node('Math',-643,-765)
        t.operation='ADD';connect(ombre,0,t,0);connect(xyz,'Z',t,1)
        e=node('MapRange',-428,-706)
        connect(t,0,e,'Value')
        for key,vv in [('From Min',70.703),('From Max',71.49),('To Min',.604),('To Max',1.)]:
            e.inputs[key].default_value=vv
        w=mix(332,654,1,base,base)
        w.blend_type='MULTIPLY'
        connect(v,0,w,1);connect(e,0,w,2)
        v=w
    connect(v,0,p,'Base Color')
    p.inputs['Roughness'].default_value=brillant
    if verre:
        # Vitrage clair à faible transmission et lumière du ciel diffusée.
        p.inputs['Transmission Weight'].default_value=.24
        p.inputs['Emission Strength'].default_value=verre
        connect(v,0,p,'Emission Color')
        p.inputs['IOR'].default_value=1.51
    else:
        t=mix(-125,-370,.52,base,base)
        connect(fine,0,t,1);connect(gl,0,t,2)
        if 'chaux patinée' in nom:
            h=mix(91,-694,.62,base,base)
            connect(t,0,h,1);connect(usure,0,h,2)
            t=h
        b=node('Bump',305,-335)
        b.inputs['Distance'].default_value=.026 if 'chaux patinée' in nom else .011
        b.inputs['Strength'].default_value=grain
        connect(t,0,b,'Height');connect(b,0,p,'Normal')
    return m

def palette():
    mats={
       'colonne':surface('Granit gris • tambours',(.276,.239,.206),.416,.62,(.20,.186,.162)),
       'pierre':surface('Calcaire • tailloir',(.371,.332,.28),.4,.65),
       'sculpture':surface('Corbeille • grain ouvert',(.358,.312,.262),.467,.7),
       'joint':surface('Joint de chaux',(.374,.337,.29),.53,.84),
       'fond':surface('Joint du dallage',(.127,.123,.119),.41,.83),
       'enduit':surface('Intrados • chaux patinée',(.558,.525,.472),.59,.85,(.15,.135,.117)),
       'fer':surface('Fer forgé',(.048,.037,.026),.36,.52),
       'bois':surface('Chêne • bancs',(.157,.075,.037),.235,.53,bois=True),
       'meneau':surface('Barlotières • fer noir',(.05,.043,.036),.19,.54),
       'rouille':surface('Fer oxydé',(.135,.068,.045),.48,.64),
       'verre':jour()
    }
    for m in ['fer','rouille','meneau']:
        mats[m].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.68
    for i,c in enumerate([(.227,.202,.173),(.302,.266,.224),(.286,.257,.222),(.32,.282,.237),(.351,.329,.292),(.274,.234,.2)]):
        mats['bloc'+str(i)]=surface('Maçonnerie • pierre '+str(i+1),c,.49,.762)
    for i,c in enumerate([(.263,.251,.232),(.237,.221,.203),(.288,.273,.256),(.24,.232,.216),(.251,.245,.232)]):
        mats['sol'+str(i)]=surface('Dalle patinée '+str(i+1),c,.22,.445,(.142,.128,.115))
    return mats

def jour():
    m=bpy.data.materials.new('Promenoir • verre clair, lumière du jour')
    m.diffuse_color=(.59,.746,.883,1);m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    p=nodes.get('Principled BSDF');p.location=(0,-160)
    p.inputs['Base Color'].default_value=(.78,.885,.938,1)
    p.inputs['Transmission Weight'].default_value=1.
    p.inputs['IOR'].default_value=1.498
    p.inputs['Roughness'].default_value=.12
    # Une lame mince laisse passer directement le jour. Reflets légers
    # sur verre ondulé. Le fond lumineux est situé au-delà des meneaux.
    t=nodes.new('ShaderNodeBsdfTransparent');t.location=(0,130)
    t.inputs[0].default_value=(.928,.974,1,1)
    f=nodes.new('ShaderNodeMixShader');f.location=(340,100);f.inputs[0].default_value=.175
    out=nodes.get('Material Output');out.location=(590,90)
    link(t.outputs[0],f.inputs[1]);link(p.outputs[0],f.inputs[2]);link(f.outputs[0],out.inputs['Surface'])
    return m
