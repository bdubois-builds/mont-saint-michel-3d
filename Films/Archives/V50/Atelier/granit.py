"""Granites du parvis. Couleur en espace linéaire, relief en mètres et patines à l'échelle du Mont."""
import bpy
TONS={
 'mortier':('Lit de chaux',(.127,.109,.090)),
 'rose':('Granit rosé',(.245,.167,.128)),'fauve':('Ocre clair',(.238,.182,.138)),
 'lin':('Gris lin',(.227,.193,.166)),'perle':('Granit perle',(.202,.174,.150)),
 'sable':('Sable',(.218,.174,.139)),'terre':('Rose fané',(.185,.137,.111)),
 'gris':('Gris bleu',(.159,.150,.140)),
 'marche':('Marches grises',(.139,.131,.126)),'marche2':('Marches patinées',(.159,.142,.126)),
 'mur1':('Appareil brun',(.157,.126,.097)),'mur2':('Appareil ocre',(.204,.156,.111)),
 'mur3':('Appareil perle',(.207,.189,.148)),'mur4':('Appareil gris',(.149,.142,.130)),
 'mur5':('Appareil terre',(.177,.133,.097)),
 'rive1':('Rive occidentale',(.176,.143,.112)),'rive2':('Rive grise',(.154,.140,.121)),
 'rive3':('Rive brune',(.193,.153,.129))}
def granit(k):
    titre,ton=TONS[k];nom='V50 • '+titre
    m=bpy.data.materials.new(nom);m.use_nodes=True
    m.diffuse_color=(*ton,1)
    t=m.node_tree;t.nodes.clear()
    def node(ty,label,x,y):
        a=t.nodes.new('ShaderNode'+ty);a.location=(x,y);a.label=label;return a
    def lien(sock,o):
        if isinstance(o,bpy.types.NodeSocket):t.links.new(o,sock)
        else:sock.default_value=o
    sortie=node('OutputMaterial','Surface',880,150)
    bs=node('BsdfPrincipled','Granit de la terrasse',560,170);lien(sortie.inputs['Surface'],bs.outputs[0])
    co=node('NewGeometry','Coordonnées du Mont',-1530,260).outputs['Position']
    def bruit(label,y,f,d,rough):
        a=node('TexNoise',label,-1300,y);a.noise_dimensions='3D'
        a.inputs['Scale'].default_value=f;a.inputs['Detail'].default_value=d;a.inputs['Roughness'].default_value=rough
        lien(a.inputs[0],co);return a.outputs['Fac']
    def rampe(label,x,y,v,pts):
        a=node('ValToRGB',label,x,y);a.width=204;lien(a.inputs[0],v)
        r=a.color_ramp;e=r.elements;e.remove(e[-1])
        for j,(p,c)in enumerate(pts):
            q=e.new(p)if j else e[0];q.position=p
            q.color=(*([c]*3 if isinstance(c,(int,float))else c),1)
        return a.outputs[0]
    def mix(label,x,y,a,b,ratio,mode='MIX'):
        c=node('MixRGB',label,x,y);c.blend_type=mode
        for sock,v in zip(c.inputs,[ratio,a,b]):lien(sock,v)
        return c.outputs[0]
    joint=k=='mortier';rive=k.startswith('rive');mur=k.startswith('mur')
    expose=rive or mur
    nuages=bruit('Humidité',700,1.36 if expose else .61,5.8,.721)
    veine=bruit('Granite altéré',380,7.9 if expose else 4.9,5.8,.691)
    bruit_fin=bruit('Feldspath',60,62.,3.5,.68)
    grain=bruit('Grain du granite',-260,198.,2.1,.64)
    def teinte(f):return tuple(f*a for a in ton)
    pierre=rampe('Variations du lit',-985,480,veine,[(.21,teinte(.46)),(.44,teinte(.81)),(.57,teinte(1.1)),(.77,teinte(1.54))])
    humide=rampe('Séchage inégal',-970,745,nuages,[(.28,.35 if expose else .59),(.51,.83),(.72,1.22)])
    pierre=mix('Patine',-655,590,pierre,humide,.87,'MULTIPLY')
    inclusions=rampe('Quartz et mica',-975,136,bruit_fin,[(.23,.21),(.353,.61),(.484,1),(.61,1.12),(.737,1.9)])
    pierre=mix('Cristaux',-427,494,pierre,inclusions,.73,'MULTIPLY')
    sable=rampe('Piqûres',-970,-220,grain,[(.26,.1),(.37,.42),(.47,.96),(.61,1.18),(.708,2.06)])
    pierre=mix('Inclusions',-220,350,pierre,sable,.70,'MULTIPLY')
    if expose:
        plaques=bruit('Colonies',-601,14.7,4.8,.617)
        micro=mix('Croissance',-934,-482,bruit_fin,grain,.38)
        masque=mix('Microclimat',-660,8,plaques,micro,.185)
        spore=rampe('Lichens des rives',-405,18,masque,[(.543,0),(.584,.05),(.609,.53),(.68,.96)] if rive else [(.614,0),(.651,.01),(.673,.22),(.711,.75)])
        if rive:
            patine=rampe('Humidité du chaperon',-665,-520,veine,[(.356,.25),(.49,.575),(.64,.895)])
            pierre=mix('Patine du chaperon',-157,54,pierre,patine,.77,'MULTIPLY')
        pierre=mix('Croûtes claires',50,354,pierre,(.598,.583,.489,1),spore)
    lien(bs.inputs['Base Color'],pierre)
    rug=rampe('Poli par le passage',-176,764,nuages,[(.34,.71 if expose or joint else .465),(.62,.923 if expose or joint else .786)])
    lien(bs.inputs['Roughness'],rug)
    hauteur=mix('Érosion',-618,-261,veine,bruit_fin,.62)
    relief=node('Bump','Microrelief',-138,-172)
    lien(relief.inputs['Height'],grain);relief.inputs['Distance'].default_value=.00098
    relief.inputs['Strength'].default_value=.54
    bosse=node('Bump','Grain et usure',148,-21)
    lien(bosse.inputs['Height'],hauteur);lien(bosse.inputs['Normal'],relief.outputs[0])
    bosse.inputs['Distance'].default_value=.0081 if expose else .0048
    bosse.inputs['Strength'].default_value=.74 if expose else .61
    lien(bs.inputs['Normal'],bosse.outputs[0])
    return m

