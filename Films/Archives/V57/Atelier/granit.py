"""Granite des infirmeries, schistes, plomb et zinc. Teintes linéaires et textures en mètres."""
import bpy
TONS={
 'bas':('Schiste de soubassement',(.123,.121,.095)),
 'mortier':('Chaux vieillie',(.179,.163,.133)),
 'ter1':('Granit blond',(.256,.218,.17)),'ter2':('Ocre clair',(.263,.201,.139)),
 'ter3':('Gris lin',(.227,.193,.166)),'ter4':('Gris perle',(.197,.176,.146)),
 'ter5':('Granite rosé',(.239,.176,.139)),'ter6':('Gris bleu',(.172,.163,.147)),
 'ter7':('Sable',(.215,.181,.145)),'ter8':('Bistre',(.167,.135,.105)),
 'rive1':('Gris de rive',(.18,.155,.13)),'rive2':('Patine brune',(.224,.177,.123)),
 'rive3':('Pierre fauve',(.231,.194,.161)),'rive4':('Lichen',(.217,.195,.137))}

def granit(k):
    titre,ton=TONS[k];ton=tuple(c*.78+.22*sum(ton)/3 for c in ton);nom='V57 • '+titre
    if k.startswith('ter') or k=='mortier':ton=tuple(a*b for a,b in zip(ton,(1.314,1.312,1.147)))
    m=bpy.data.materials.new(nom);m.use_nodes=True
    m.diffuse_color=(*ton,1)
    t=m.node_tree;t.nodes.clear()
    def node(ty,label,x,y):
        a=t.nodes.new('ShaderNode'+ty);a.location=(x,y);a.label=label;return a
    def lien(sock,o):
        if isinstance(o,bpy.types.NodeSocket):t.links.new(o,sock)
        else:sock.default_value=o
    sortie=node('OutputMaterial','Surface',880,150)
    bs=node('BsdfPrincipled','Granit du Mont',560,170);lien(sortie.inputs['Surface'],bs.outputs[0])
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
    joint=k=='mortier';rive=k.startswith('rive');mur=k.startswith('ter')
    expose=rive or k in ('ter1','ter5','ter7')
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
        spore=rampe('Lichens des rives',-405,18,masque,[(.558,0),(.621,.025),(.658,.37),(.724,.71)] if rive else [(.614,0),(.651,.01),(.673,.22),(.711,.75)])
        if rive:
            patine=rampe('Humidité du chaperon',-665,-520,veine,[(.356,.25),(.49,.575),(.64,.895)])
            pierre=mix('Patine du chaperon',-157,54,pierre,patine,.77,'MULTIPLY')
        pierre=mix('Croûtes claires',50,354,pierre,(.518,.483,.353,1),spore)
    variation=rampe('Pierre mouillée et sels',-214,-824,bruit('Poches de ruissellement',-953,.395,5.1,.684),[(.34,(.43,.39,.337)),(.52,(.846,.818,.772)),(.65,(1.11,1.083,1.08))])
    pierre=mix('Patine des murs sud',-5,640,pierre,variation,.78,'MULTIPLY')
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

