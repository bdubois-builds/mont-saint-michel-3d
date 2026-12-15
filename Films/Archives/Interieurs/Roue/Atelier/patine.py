"""Matériaux de la salle. Coordonnées métriques en espace monde, sans images externes."""
import bpy

def surface(nom,base,grain=.1,brillant=.62,teinte=None,bois=False):
    m=bpy.data.materials.new("Roue • "+nom)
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
        uv=node('Attribute',-1450,425);uv.attribute_name='Fil du bois'
        v=node('VectorMath',-1100,120)
        v.operation='MULTIPLY';li(uv.outputs['Vector'],v.inputs[0])
        v.inputs[1].default_value=(.721,5.4,5.4)
        co=v.outputs[0]
    def noise(x,y,scale,detail,rough=.58):
        n=node('TexNoise',x,y)
        li(co,n.inputs['Vector'])
        for k,t in [('Scale',scale),('Detail',detail),('Roughness',rough)]:
            n.inputs[k].default_value=t
        return n
    ombre=noise(-850,440,1.1 if bois else .78,5)
    gl=noise(-850,90,6.8 if bois else 17,4)
    fine=noise(-850,-270,163 if not bois else 42,2.4)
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
    v=variation(variation(c,gl,-50,380,.6 if bois else .96),fine,340,340,.71 if bois else 1.16)
    if nom.startswith('Maçonnerie'):
        # Patine claire au droit des pierres. L'altération se poursuit
        # au-delà du joint avec des coordonnées communes.
        q=noise(-848,804,2.22,6.9,.684)
        patine=node('ValToRGB',-450,812);connect(q,0,patine,0)
        r=patine.color_ramp
        r.elements[0].position=.489;r.elements[0].color=(0,0,0,1)
        r.elements[1].position=.651;r.elements[1].color=(.44,.44,.44,1)
        r.elements.new(.57).color=(.043,.043,.043,1)
        h=mix(104,871,.25,base,(.565,.528,.429))
        connect(patine,0,h,0);connect(v,0,h,1);v=h
        # Zones patinées au bord des ouvertures et dans les retours.
        sel=node('ValToRGB',-459,1132);connect(q,0,sel,0)
        r=sel.color_ramp
        r.elements[0].position=.333;r.elements[0].color=(.241,.278,.194,1)
        r.elements[1].position=.476;r.elements[1].color=(1.,1.,1.,1)
        r.elements.new(.409).color=(.795,.774,.698,1)
        usure=mix(193,1186,.837,base,base);usure.blend_type='MULTIPLY'
        connect(v,0,usure,1);connect(sel,0,usure,2);v=usure
    if not bois and grain>.19 and not nom.startswith(('Fer','Chanvre','Pavage','Dalle','Barlotières')):
        # Les pierres s'assombrissent au contact du sol. Décroissance
        # irrégulière sur les premières assises, hauteur en mètres NGF du projet.
        xyz=node('SeparateXYZ',-839,-731)
        li(co,xyz.inputs[0])
        t=node('Math',-643,-765)
        t.operation='ADD';connect(ombre,0,t,0);connect(xyz,'Z',t,1)
        e=node('MapRange',-428,-706)
        connect(t,0,e,'Value')
        for key,vv in [('From Min',70.29),('From Max',71.27),('To Min',.604),('To Max',1.)]:
            e.inputs[key].default_value=vv
        w=mix(332,654,1,base,base)
        w.blend_type='MULTIPLY'
        connect(v,0,w,1);connect(e,0,w,2)
        v=w
    connect(v,0,p,'Base Color')
    p.inputs['Roughness'].default_value=brillant
    if bois:
        w=noise(-806,-606,4.5,4.2,.65)
        w.inputs['Distortion'].default_value=.21
        v2=node('ValToRGB',-468,-653);connect(w,0,v2,0)
        r=v2.color_ramp
        r.elements[0].position=.31;r.elements[0].color=(.363,.327,.292,1)
        r.elements[1].position=.639;r.elements[1].color=(1.27,1.25,1.26,1)
        for z,t in [(.443,.873),(.464,.612),(.482,.965),(.596,1.18)]:
            r.elements.new(z).color=(t,t,t,1)
        grainbois=mix(164,17,1.,base,base);grainbois.blend_type='MULTIPLY'
        connect(v,0,grainbois,1);connect(v2,0,grainbois,2)
        # Taches d'oxydation et de poussière, indépendantes du fil des fibres.
        co=g.outputs['Position']
        poussiere=noise(-1396,954,2.431,6.4,.683)
        taches=node('ValToRGB',-1083,956);connect(poussiere,0,taches,0)
        r=taches.color_ramp
        r.elements[0].position=.327;r.elements[0].color=(.316,.322,.261,1)
        r.elements[1].position=.605;r.elements[1].color=(1.,1.,1.,1)
        r.elements.new(.449).color=(.891,.888,.85,1)
        ancien=mix(392,936,.885,base,base);ancien.blend_type='MULTIPLY'
        connect(grainbois,0,ancien,1);connect(taches,0,ancien,2)
        connect(ancien,0,p,'Base Color')
    t=mix(-125,-370,.308,base,base)
    connect(fine,0,t,1);connect(v2 if bois else gl,0,t,2)
    b=node('Bump',305,-335)
    b.inputs['Distance'].default_value=.005 if bois else .014
    b.inputs['Strength'].default_value=grain
    connect(t,0,b,'Height');connect(b,0,p,'Normal')
    return m

def palette():
    mats={
       'pierre':surface('Granit • clé',(.371,.332,.28),.4,.65),
       'joint':surface('Joint de chaux',(.216,.194,.164),.53,.84),
       'fond':surface('Joint du dallage',(.127,.123,.119),.41,.83),
       'fer':surface('Fer forgé',(.048,.037,.026),.36,.52),
       'rouille':surface('Fer oxydé',(.148,.068,.045),.48,.64),
       'chanvre':surface('Chanvre • fibres',(.32,.26,.188),.47,.892,(.163,.139,.107)),
       'tar':surface('Fer • traces de goudron',(.031,.018,.011),.15,.71),
       'ombre':surface('Bois de bout • mortaise',(.018,.011,.007),.16,.758),
    }
    for i,col in enumerate([(.263,.172,.105),(.238,.158,.091),(.342,.249,.155),(.221,.146,.09),
                            (.303,.221,.155),(.269,.21,.156),(.144,.081,.042),(.372,.293,.215)]):
        mats['chene'+str(i)]=surface('Chêne • débit '+str(i+1),col,.419,.622,tuple(.31*a for a in col),True)
    for m in ['fer','rouille']:
        mats[m].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.68
    for i,c in enumerate([(.227,.202,.173),(.302,.266,.224),(.286,.257,.222),(.32,.282,.237),(.351,.329,.292),(.274,.234,.2)]):
        mats['bloc'+str(i)]=surface('Maçonnerie • pierre '+str(i+1),c,.49,.762)
    for i,c in enumerate([(.263,.251,.232),(.237,.221,.203),(.288,.273,.256),(.24,.232,.216),(.251,.245,.232)]):
        mats['sol'+str(i)]=surface('Dalle patinée '+str(i+1),c,.22,.445,(.142,.128,.115))
    return mats

