"""Granit extérieur. Conserver les shaders intérieurs et l'éclairage physique du projet."""
import bpy

def temperer(m, gris, gain=1., ocre=.22):
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind,label,x,y):
        a=nt.nodes.new('ShaderNode'+kind)
        a.label=label
        a.location=(bs.location.x+x,bs.location.y+y)
        return a
    labels={n.label:n for n in nt.nodes if n.label}
    if 'Gris et ocres du parement' in labels:
        r=labels['Gris et ocres du parement'].color_ramp.elements
        r[3].color=(.861,.762,.677,1.)
        r[4].color=(.481,.415,.392,1.)
    if 'Patine irrégulière' in labels:
        labels['Patine irrégulière'].color_ramp.elements[2].color=(.745,.715,.667,1.)
    if 'Lichen ocre' in labels and not labels['Lichen ocre'].inputs['To Max'].is_linked:
        n=labels['Lichen ocre']
        geo=node('NewGeometry','Pierres à découvert',-1320,-1220)
        axe=node('SeparateXYZ','Normale verticale',-1120,-1220)
        nt.links.new(geo.outputs['True Normal'],axe.inputs[0])
        pente=node('MapRange','Lichen sur les replats',-920,-1220)
        pente.interpolation_type='SMOOTHSTEP'
        for j,v in enumerate([-.07,.62,ocre,.80],1):pente.inputs[j].default_value=v
        nt.links.new(axe.outputs['Z'],pente.inputs[0])
        nt.links.new(pente.outputs[0],n.inputs['To Max'])
    source=bs.inputs['Base Color'].links[0].from_socket
    # Le parement possède parfois deux chemins, pour la lumière liée et pour l'ambiance.
    sorties=[l.to_socket for l in source.links if l.to_socket==bs.inputs['Base Color'] or l.to_node.label=='Granite éclairé côté baie']
    if 'Granite éclairé côté baie' in labels:assert len(sorties)==2
    bw=node('RGBToBW','Luminance du granit',-710,490)
    nt.links.new(source,bw.inputs[0])
    mix=node('MixRGB','Fond gris de la pierre',-515,550)
    mix.inputs[0].default_value=gris
    nt.links.new(source,mix.inputs[1])
    nt.links.new(bw.outputs[0],mix.inputs[2])
    sat=node('VectorMath','Réflectance de la pierre',-298,548)
    sat.operation='SCALE'
    sat.inputs['Scale'].default_value=gain
    nt.links.new(mix.outputs[0],sat.inputs[0])
    for prise in sorties:nt.links.new(sat.outputs[0],prise)
    v=m.diffuse_color[:3]
    L=sum(x*y for x,y in zip(v,(.2126,.7152,.0722)))
    m.diffuse_color=tuple((x*(1-gris)+gris*L)*gain for x in v)+(1.,)
    assert all(e.is_valid for e in nt.links)
    return m

def assises(m):
    """Lits continus sur le pignon et sa reprise. Garde les cartes de détail du granit."""
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def noeud(typ,label,x,y):
        n=t.nodes.new('ShaderNode'+typ)
        n.label=label
        n.location=(bs.location.x+x,bs.location.y+y)
        return n
    geo=noeud('NewGeometry','Position du pignon',-1520,1100)
    def projection(nom,axe,y):
        n=noeud('VectorMath',nom,-1320,y)
        n.operation='DOT_PRODUCT'
        t.links.new(geo.outputs['Position'],n.inputs[0])
        n.inputs[1].default_value=axe
        return n.outputs['Value']
    v=noeud('CombineXYZ','Assises communes',-1110,1030)
    t.links.new(projection('Largeur',(.966,.259,0),1240),v.inputs[0])
    t.links.new(projection('Hauteur',(0,0,1),1010),v.inputs[1])
    n=noeud('TexBrick','Granit appareillé du transept',-900,1080)
    t.links.new(v.outputs[0],n.inputs[0])
    n.offset=.42
    n.offset_frequency=2
    for k,val in [('Scale',1.),('Mortar Size',.0055),('Mortar Smooth',.46),('Brick Width',.511),('Row Height',.242),
                  ('Color1',(.73,.72,.715,1)),('Color2',(1.,.98,.96,1)),('Mortar',(.45,.45,.42,1))]:
        n.inputs[k].default_value=val
    base=bs.inputs['Base Color']
    mix=noeud('MixRGB','Nuance par bloc',-371,925)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.72
    t.links.new(base.links[0].from_socket,mix.inputs[1])
    t.links.new(n.outputs['Color'],mix.inputs[2])
    t.links.new(mix.outputs[0],base)
    bump=noeud('Bump','Joints du pignon',-327,-621)
    bump.invert=True
    bump.inputs['Strength'].default_value=.48
    bump.inputs['Distance'].default_value=.006
    t.links.new(n.outputs['Fac'],bump.inputs['Height'])
    a=bs.inputs['Normal']
    if a.is_linked:t.links.new(a.links[0].from_socket,bump.inputs['Normal'])
    t.links.new(bump.outputs[0],a)
    return m

def appliquer():
    params={'Chevet • granite appareillé des baies':(.575,1.025),
            'Chevet • granite des meneaux extérieurs':(.50,1.01),
            'Chevet • appuis patinés':(.40,1.025),
            'Chevet • moulures blondes':(.49,1.015),
            'Chevet • claveaux gris':(.23,1.015),
            'Volées • granite appareillé des baies':(.45,1.02),
            'Volées • appuis patinés':(.36,1.015),
            'Volées • moulures blondes':(.37,1.01),
            'Croisée • granite gris brun et lichens':(.32,1.10),
            'Tailloirs et claveaux • granite blond':(.36,1.)}
    pignon='Bras du transept • couvertures, balustrades et pignons'
    oculus='Reprise • oculus et fenêtres du transept sud'
    # Dans les deux pans du même pignon, seul le morceau réinséré autour
    # des trois ouvertures recevait en plus le soleil de l'intérieur.
    soleil=bpy.data.objects['Soleil • lumière rasante']
    r=soleil.light_linking.receiver_collection
    assert oculus in r.all_objects and pignon not in r.all_objects
    mur=bpy.data.objects[oculus]
    facade=bpy.data.objects[pignon]
    assert [c.name for c in mur.users_collection]==['Bras nord et sud • verrière, oculi et chapelle']
    assert [c.name for c in facade.users_collection]==['Abbaye']
    facade.users_collection[0].objects.link(mur)
    bpy.data.collections['Bras nord et sud • verrière, oculi et chapelle'].objects.unlink(mur)
    bpy.context.view_layer.update()
    assert oculus not in r.all_objects
    copies={}
    journal={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        for e in o.material_slots:
            k=e.name
            if k not in params:continue
            if k.startswith(('Croisée','Tailloirs')) and o.name not in (pignon,oculus):continue
            if k not in copies:
                m=e.material.copy()
                m.name='Baie • '+k
                copies[k]=temperer(m,*params[k])
                if k.startswith("Croisée"):assises(m)
                journal[k]=dict(nouveau=m.name,gris=params[k][0],gain=params[k][1],objets=[])
            e.link='OBJECT'
            e.material=copies[k]
            journal[k]['objets'].append(o.name)
    assert len(journal['Chevet • granite appareillé des baies']['objets'])==20
    return dict(parements=journal,soleil_interieur=soleil.name,exclusion=oculus)
