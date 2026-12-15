"""Matériaux de la salle. Coordonnées métriques en espace monde, sans images externes."""
import bpy

def surface(nom,base,grain=.1,brillant=.62,teinte=None,bois=False,verre=0):
    m=bpy.data.materials.new("Chevaliers • "+nom)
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
        li(co,v.inputs[0]);v.inputs[1].default_value=(6,6,.35)
        co=v.outputs[0]
    def noise(x,y,scale,detail,rough=.58):
        n=node('TexNoise',x,y)
        li(co,n.inputs['Vector'])
        for k,t in [('Scale',scale),('Detail',detail),('Roughness',rough)]:
            n.inputs[k].default_value=t
        return n
    ombre=noise(-850,440,1.45 if verre else .91,5)
    gl=noise(-850,90,17,4)
    fine=noise(-850,-270,135 if not bois else 16,2.4)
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
    if 'chaux patinée' in nom:
        v=variation(variation(c,gl,-50,380,.41),fine,340,340,.46)
    else:
        v=variation(variation(c,gl,-50,380,.71),fine,340,340,.91)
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
        b=node('Bump',305,-335)
        b.inputs['Distance'].default_value=.006
        b.inputs['Strength'].default_value=grain
        connect(t,0,b,'Height');connect(b,0,p,'Normal')
    return m

def palette():
    mats={
     'pierre':surface('Granit taillé',(.275,.233,.185),.30),
     'colonne':surface('Tambours • Chausey',(.222,.193,.164),.29,.51,(.165,.151,.137)),
     'sculpture':surface('Feuillage et crochets',(.335,.279,.22),.23),
     'joint':surface('Mortier de chaux',(.425,.379,.314),.24),
     'dalle':surface('Pavage usé',(.218,.213,.2),.22,.37,(.116,.118,.118)),
     'suie':surface('Pierre enfumée',(.062,.049,.041),.41,.87),
     'enduit':surface('Voûtains • chaux patinée',(.568,.511,.433),.34,.82,(.24,.202,.158)),
     'fer':surface('Fer bruni',(.029,.023,.022),.23,.42),
     'bois':surface('Chêne ciré',(.106,.044,.021),.19,.51,bois=True),
     'plomb':surface('Barlotières',(.037,.031,.032),.2,.5),
     'verre':surface('Verre soufflé • baie',(.62,.815,.98),.02,.26,verre=6.8),
     'verre2':surface('Verre soufflé • couchant',(.905,.923,.946),.02,.22,verre=12.),
     'laiton':surface('Patine',(.24,.128,.045),.07,.32)
    }
    for m in ['fer','plomb','laiton']:
        mats[m].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.73
    for i,c in enumerate([(.19,.17,.152),(.284,.238,.186),(.225,.204,.184),(.25,.225,.192),(.298,.268,.223),(.244,.211,.184)]):
        mats['bloc'+str(i)]=surface('Moellon '+str(i+1),c,.34)
    for i,c in enumerate([(.21,.203,.199),(.177,.173,.161),(.247,.234,.207),(.206,.205,.197)]):
        mats['sol'+str(i)]=surface('Dalle '+str(i+1),c,.21,.39)
    return mats
