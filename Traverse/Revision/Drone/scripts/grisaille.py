"""Grisaille observée côté baie. Conserver les anciens chemins d'éclairage indirect."""
import bpy

TAG='msm_drone_verre'
def ajuster(m, gothique=False, fond=False):
    if m.get(TAG):return
    a=m.node_tree
    n=a.nodes
    def l(prise,v):
        if isinstance(v, bpy.types.NodeSocket):a.links.new(v,prise)
        else:prise.default_value=v
    def nouv(typ,nom,x,y):
        k=n.new('ShaderNode'+typ); k.label=nom; k.location=x,y
        return k
    def math(op,nom,x,y,u,v=None):
        k=nouv('Math',nom,x,y);k.operation=op;l(k.inputs[0],u)
        if v is not None:l(k.inputs[1],v)
        return k.outputs[0]
    def ancien(nom):return next(o for o in n if o.label==nom)
    if fond:
        # Seul usage restant du verre générique dans l'absidiole.
        output=next(v for v in n if v.type=='OUTPUT_MATERIAL' and v.is_active_output)
        prise=output.inputs['Surface']; init=prise.links[0].from_socket
        chemin=nouv('LightPath','Vue et reflet',500,-1850)
        vu=math('MAXIMUM','Rayons directs',700,-1780,chemin.outputs['Is Camera Ray'],chemin.outputs['Is Glossy Ray'])
        face=nouv('MixShader','Face extérieure',1530,-1350)
        l(face.inputs[1],init);l(prise,face.outputs[0])
        bs=nouv('BsdfPrincipled','Grisaille de l’absidiole',700,-2260)
    else:
        face=ancien('Reflet et lumière' if gothique else 'Face extérieure')
        bs=ancien('Reflet de la grisaille' if gothique else 'Contre-jour • reflet extérieur')
    x,y=[int(k)for k in bs.location]
    g=nouv('Group','Emprise des maçonneries',x-520,y-1160)
    g.node_tree=bpy.data.node_groups['Église • emprise et volumes']
    # Empêche les panneaux opposés de luire quand ils sont vus au travers de l'édifice.
    branche=math('MULTIPLY' if fond else 'MAXIMUM','Vue depuis la baie',x-250,y-1110,g.outputs['Extérieur'],
                  vu if fond else face.inputs[0].links[0].from_socket)
    l(face.inputs[0],branche)
    if not gothique:
        couple=nouv('CombineXYZ','Un échantillon par losange',x-1150,y+115)
        for i,j in enumerate(('Math.002','Math.007')):
            l(couple.inputs[i],math('FLOOR','Rang du carreau',x-1380,y+150-i*200,n[j].outputs[0]))
        part=nouv('TexWhiteNoise','Inclusions du verre soufflé',x-920,y+120)
        l(part.inputs['Vector'],couple.outputs[0])
        teinte=nouv('ValToRGB','Verre fumé et reflets du ciel',x-710,y+120)
        l(teinte.inputs[0],part.outputs['Value'])
        nuance=part.outputs['Value']
        plomb=n['Math.010'].outputs[0]
        teintes=[(.034,.042,.052,1),(.055,.065,.079,1),(.087,.088,.084,1)]
    else:
        teinte=ancien('Nuance du verre par losange')
        nuance=teinte.inputs[0].links[0].from_socket
        teintes=[(.002,.006,.010,1),(.009,.018,.028,1),(.032,.023,.015,1)]
    e=teinte.color_ramp.elements
    e[0].color=teintes[0];e[1].color=teintes[2];e.new(.59).color=teintes[1]
    base=teinte.outputs[0]
    relief=n['Noise Texture'].outputs['Fac']
    if not gothique:
        trait=nouv('MixRGB','Plomb mat et verre',x-390,y+60)
        l(trait.inputs[0],plomb);l(trait.inputs[1],base);l(trait.inputs[2],(.007,.0065,.006,1))
        base=trait.outputs[0]
        relief=math('MAXIMUM','Sertissage',x-710,y-553,plomb,math('MULTIPLY','Verre ondulé',x-961,y-530,relief,.17))
    bump=nouv('Bump','Ondulation de surface',x-450,y-509)
    l(bump.inputs['Strength'],.32);l(bump.inputs['Distance'],.0014 if not gothique else .0006)
    l(bump.inputs['Height'],relief);l(bs.inputs['Normal'],bump.outputs[0])
    l(bs.inputs['Base Color'],base)
    l(bs.inputs['Metallic'],.22 if gothique else .13)
    l(bs.inputs['Specular IOR Level'],.105 if gothique else .235)
    rug=math('MULTIPLY','Irrégularité',x-730,y-259,nuance,.156)
    l(bs.inputs['Roughness'],math('ADD','Poli',x-433,y-256,rug,.345 if gothique else .232))
    # Le verre mince transmet une part filtrée de la lumière de la salle, hors des cames.
    filtre=nouv('BsdfTransparent','Teinte dans l’épaisseur',x+280,y-365)
    l(filtre.inputs['Color'],(.49,.50,.48,1.) if not gothique else (.32,.39,.43,1.))
    v=nouv('MixShader','Verre et lumière traversante',x+518,y-180)
    passage=.052 if gothique else math('MULTIPLY','Hors plomb',x+251,y-94,n['Math.014'].outputs[0],.091)
    l(v.inputs[0],passage);l(v.inputs[1],bs.outputs[0]);l(v.inputs[2],filtre.outputs[0])
    l(face.inputs[2],v.outputs[0])
    m[TAG]=True
    return {'mix_filtre':.052 if gothique else .091,'interieur':'conservé','losanges':'maillage' if gothique else 'cames procédurales'}
def descente():
    # La vue vers l'est révèle une seconde source blanche derrière la tourelle.
    # Elle est propre à l'escalier, distincte des lancettes de la salle.
    o=bpy.data.objects['Descente • murs, lumière et ferronneries']
    j=o.data.materials.find('Lumière du jour • verre')
    if j<0:return {}
    m=o.data.materials[j].copy()
    m.name='Descente • verre sur cour'
    # Conserver le réseau complet de l'escalier, y compris les normales et le bruit.
    t=m.node_tree
    ancienne=t.nodes['Principled BSDF']
    sortie=t.nodes['Material Output']
    def creer(typ,label,x,y):
        v=t.nodes.new('ShaderNode'+typ);v.location=(x,y);v.label=label
        return v
    geo=creer('NewGeometry','Incidence',350,-950)
    direction=creer('VectorMath','Vers le pignon',570,-935)
    direction.operation='DOT_PRODUCT'
    direction.inputs[1].default_value=tuple(o.matrix_world.to_3x3().col[0].normalized())
    t.links.new(geo.outputs['Incoming'],direction.inputs[0])
    ext=creer('Math','Vue depuis la cour',780,-935);ext.operation='GREATER_THAN'
    ext.inputs[1].default_value=0.
    t.links.new(direction.outputs['Value'],ext.inputs[0])
    p=creer('LightPath','Chemin de lumière',350,478)
    vu=creer('Math','Direct ou reflet',665,418);vu.operation='MAXIMUM'
    for i,x in enumerate(('Is Camera Ray','Is Glossy Ray')):t.links.new(p.outputs[x],vu.inputs[i])
    cond=creer('Math','Revers visible',996,357);cond.operation='MULTIPLY'
    t.links.new(vu.outputs[0],cond.inputs[0]);t.links.new(ext.outputs[0],cond.inputs[1])
    bs=creer('BsdfPrincipled','Verre grisé',1000,-360)
    bs.inputs['Base Color'].default_value=(.034,.051,.067,1.)
    bs.inputs['Alpha'].default_value=.967
    bs.inputs['Specular IOR Level'].default_value=.24
    bs.inputs['Roughness'].default_value=.328
    t.links.new(ancienne.inputs['Normal'].links[0].from_socket,bs.inputs['Normal'])
    mix=creer('MixShader','Face exposée',1370,187)
    for i,s in enumerate([cond,ancienne,bs]):t.links.new(s.outputs[0],mix.inputs[i])
    sortie.location=(1610,180)
    t.links.new(mix.outputs[0],sortie.inputs[0])
    o.data.materials[j]=m
    return {'verre':m.name,'faces':sum(1 for f in o.data.polygons if f.material_index==j)}

def appliquer():
    bilan={m.name:ajuster(m,m.name.startswith('Verre en'),m.name.endswith('filets de plomb'))
            for m in bpy.data.materials if m.name.startswith(('Verre soufflé • grisaille romane • ','Verre soufflé • grisaille et filets de plomb','Verre en losange • reflets ambrés et bleutés'))}
    bilan["escalier"]=descente()
    return bilan
