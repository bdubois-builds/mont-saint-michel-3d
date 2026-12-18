"""Fanils • matières liées aux textures déjà empaquetées du Mont."""
import bpy
def couleur(val):
    return tuple(((int(val[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
def composer():
    mats={}
    def mat(k,nom,base,rough=.74,metal=0):
        nonlocal tree,bs,pos
        m=bpy.data.materials.new('Fanils 38 • '+nom)
        m.use_nodes=True;mats[k]=m
        tree=m.node_tree;bs=tree.nodes['Principled BSDF']
        bs.location=(510,60);tree.nodes.get('Material Output').location=(825,60)
        m.diffuse_color=couleur(base)
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        pos=None
        return m
    tree=bs=pos=None
    def node(k,x,y,label):
        n=tree.nodes.new('ShaderNode'+k);n.location=(x,y);n.label=label;return n
    def link(t,s):
        if isinstance(s,bpy.types.NodeSocket):tree.links.new(s,t)
        else:t.default_value=couleur(s)if isinstance(s,str)else s
    def xyz():
        nonlocal pos
        if pos==None:pos=node('NewGeometry',-1960,240,'Coordonnées du Mont').outputs['Position']
        return pos
    def noise(s,x,y,detail=5):
        n=node('TexNoise',x,y,'Échelle du grain')
        link(n.inputs[0],xyz());n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.645
        return n.outputs['Fac']
    def op(k,a,b,x,y,lim=False):
        n=node('Math',x,y,k);n.operation=k;n.use_clamp=lim
        link(n.inputs[0],a);link(n.inputs[1],b);return n.outputs[0]
    def mix(a,b,f,x,y,nom='Nuance',mode='MIX'):
        n=node('MixRGB',x,y,nom);n.blend_type=mode
        for i,val in enumerate((f,a,b)):link(n.inputs[i],val)
        return n.outputs[0]
    def image(nom,pas,x,y):
        t=node('VectorMath',x-195,y,'Projection en mètres');t.operation='SCALE'
        link(t.inputs[0],xyz());link(t.inputs['Scale'],1/pas)
        im=node('TexImage',x,y,nom)
        im.image=bpy.data.images[nom+'_couleur.jpg'];im.projection='BOX';im.projection_blend=.15
        link(im.inputs[0],t.outputs[0]);return im.outputs[0]
    def relief(a,force,hauteur):
        n=node('Bump',228,-296,'Relief du parement')
        link(n.inputs['Height'],a);link(n.inputs['Distance'],hauteur);link(n.inputs['Strength'],force)
        link(bs.inputs['Normal'],n.outputs[0]);return n
    def finish(c):
        link(bs.inputs['Base Color'],c)
    def patine(a):
        z=node('SeparateXYZ',-1230,-595,'Altitude NGF')
        link(z.inputs['Vector'],xyz())
        wet=op('MULTIPLY',op('SUBTRACT',7.32,z.outputs['Z'],-997,-605),.56,-798,-625,True)
        return mix(a,'685A49',op('MULTIPLY',wet,.66,-577,-548),-120,102,'Humidité du pied','MULTIPLY')
    def mouchetures(a):
        # Patine discontinue dans la pierre sous l’enduit et dans les joints.
        n=noise(13.3,-1429,-789,4)
        t=noise(76.5,-1432,-1150,2.75)
        gros=op('MULTIPLY',op('SUBTRACT',n,.442,-1219,-857),4.95,-1017,-860,True)
        fin=op('MULTIPLY',op('SUBTRACT',t,.438,-1202,-1288),4.32,-979,-1267,True)
        granule=mix('EDE3D2','685241',gros,-762,-889,'Oxyde en surface')
        fin=mix('F9F3E7','5D5249',fin,-746,-1203,'Grain')
        return mix(mix(a,granule,.49,-433,322,'Granit et quartz','MULTIPLY'),fin,.5,-254,521,'Inclusions','MULTIPLY')
    for k,title,tone,tex,amt,sc,rough in [
       ('pierre','Encadrement • granite blond','A27E5E','taille',.36,1.25,.72),
       ('gres','Moellon • teintes ferrugineuses','936C4D','taille',.27,1.3,.8),
       ('clair','Granite clair de taille','C1AD96','taille',.41,1.1,.77),
       ('froid','Pierre de taille • gris','847B71','taille',.38,1.25,.77),
       ('mortier','Mortier de chaux et sable','877E70','enduit',.37,1.86,.93),
       ('pave','Dalles de quai','80796E','granit2',.59,2.7,.84),
       ('schiste','Ardoise, reflets du ciel','282934','ardoise',.158,2.8,.76),
       ('badigeon','Chaux sur les tableaux','BEB09D','enduit',.5,1.3,.87),
       ('bois','Chêne grisé','807365','bois',.45,1.1,.77)]:
        mat(k,title,tone,rough)
        a=image(tex,sc,-1350,325)
        base=mix(tone,a,amt,-950,329,'Granulation')
        attr=node('Attribute',-992,-40,'Nuance de chaque élément');attr.attribute_name='Nuance'
        base=mix(base,attr.outputs['Color'],.91,-684,275,'Variation de taille','MULTIPLY')
        if k=='schiste':
            link(bs.inputs['Specular IOR Level'],.22)
            spot=op('MULTIPLY',op('SUBTRACT',noise(3.9,-1515,-140),.603,-1290,-242),5.8,-1075,-312,True)
            base=mix(base,'84501F',spot,-295,116,'Lichen des ardoises')
        elif k=='mortier':base=patine(base)
        elif k!='bois':base=patine(mouchetures(base))
        finish(base)
        bump=relief(a,.55,.021 if k!='schiste' else .009)
        b=node('Bump',-35,-352,'Grain du feldspath')
        link(b.inputs['Strength'],.27);link(b.inputs['Distance'],.008);link(b.inputs['Height'],noise(94,-437,-336,3))
        link(bump.inputs['Normal'],b.outputs[0])
    for k,title,w in [('ocre','Moellons de grève','ABA08E'),('mur','Soubassement de la maison','B7A891')]:
        mat(k,title,w,.83)
        a=image('granit2',3.76,-1387,405);b=image('granit',3.8,-1394,48)
        color=mix(a,b,noise(.79,-1460,-310),-899,183,'Assises de granite')
        finish(patine(mouchetures(mix(color,w,.082,-619,125,'Mortier adouci'))))
        relief(color,.81,.071)
    mat('enduit','Chaux • enduit lavé par les embruns','E5DCC7',.84)
    pierre=image('granit2',3.76,-1478,285)
    c=image('enduit',1.88,-1450,718)
    a=noise(1.18,-1660,-80);b=noise(6.5,-1650,-505)
    t=node('SeparateXYZ',-1530,-947,'Érosion au-dessus du talus')
    link(t.inputs[0],xyz())
    eff=op('MULTIPLY',op('SUBTRACT',15.7,t.outputs['Z'],-1315,-751),.062,-1130,-692,True)
    big=op('MULTIPLY',a,.67,-1159,-48)
    little=op('MULTIPLY',b,.33,-1158,-358)
    usure=op('ADD',op('ADD',big,little,-932,-159),eff,-727,-252)
    bord=op('MULTIPLY',op('SUBTRACT',usure,.688,-531,-121),8.2,-329,-144,True)
    chaux=mix('DDD2BA',c,.28,-1002,635,'Chaux claire')
    sali=op('MULTIPLY',op('SUBTRACT',usure,.47,-761,195),.94,-559,217,True)
    chaux=mix(chaux,'C6A176',sali,-330,325,'Érosion diffuse')
    # Dans la zone mise à nu, prolonger le matériau du soubassement jusque dans la chaux.
    assises=image('granit',3.8,-1560,-1400)
    parement=mix(pierre,assises,noise(.79,-1788,-1621),-1301,-1580,'Assises de granite')
    pierre=mouchetures(mix(parement,'B7A891',.082,-993,-1555,'Mortier adouci'))
    pied=op('MULTIPLY',op('SUBTRACT',11.26,t.outputs['Z'],-1327,-1930),1.7,-1124,-1906,True)
    bord=op('MAXIMUM',pied,bord,-351,-1744)
    finish(mix(chaux,pierre,bord,64,186,'Limite irrégulière du crépi'))
    bump=relief(mix(c,parement,bord,-16,-138,'Grain et joints'),.81,.071)
    link(bump.inputs['Distance'],op('ADD',.019,op('MULTIPLY',bord,.052,-376,-2081),-219,-2017))
    for k,t,v,r,m in [('fer','Fer des ancrages','3C3530',.57,.62),('zinc','Zinc patiné','555253',.46,.62),('ardoisier','Faîtage en plomb','655F59',.50,.7),('blanc','Menuiserie peinte','B9B7A9',.6,.05),('fond','Intérieur des baies','221F20',.95,0),('ombre','Fond des trous de boulin','322D26',.9,0),('voile','Étoffe en retrait','70695D',.91,0)]:
        mat(k,t,v,r,m)
    mat('verre','Petits carreaux de verre soufflé','ACBFCA',.126)
    link(bs.inputs['IOR'],1.51);link(bs.inputs['Transmission Weight'],.89)
    relief(noise(7.,-345,-257,3),.17,.009)
    return mats

