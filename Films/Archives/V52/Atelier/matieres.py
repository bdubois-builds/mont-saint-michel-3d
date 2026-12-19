"""Patine et irrégularités à l’échelle du mètre. Aucune texture d’éclairage projetée."""
def surface(nom,palette,rug,metal,genre):
    import bpy
    m=bpy.data.materials.new('V52 • '+nom);m.use_nodes=True
    m.diffuse_color=(*palette[1],1);m.roughness=rug;m.metallic=metal
    t=m.node_tree;t.nodes.clear()
    def node(ty,label,x,y):
        a=t.nodes.new('ShaderNode'+ty);a.location=(x,y);a.label=label;return a
    def lie(dst,v):
        if isinstance(v,bpy.types.NodeSocket):t.links.new(v,dst)
        else:dst.default_value=v
    def mult(v,a):
        n=node('VectorMath','Traînées selon la pente',-1570,220);n.operation='MULTIPLY'
        lie(n.inputs[0],v);lie(n.inputs[1],a);return n.outputs[0]
    def bruit(label,y,co,f,d,gl):
        n=node('TexNoise',label,-1260,y);n.noise_dimensions='3D'
        lie(n.inputs['Vector'],co);lie(n.inputs['Scale'],f);lie(n.inputs['Detail'],d);lie(n.inputs['Roughness'],gl)
        return n.outputs['Fac']
    def mix(nom,x,y,a,b,f,mode='MIX'):
        n=node('MixRGB',nom,x,y);n.blend_type=mode
        for s,v in zip(n.inputs,[f,a,b]):lie(s,v)
        return n.outputs[0]
    def rampe(nom,x,y,v,stops):
        n=node('ValToRGB',nom,x,y);lie(n.inputs[0],v)
        for i,(pos,col) in enumerate(stops):
            e=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(pos)
            e.position=pos;e.color=(*(col if isinstance(col,tuple)else (col,)*3),1)
        return n.outputs[0]
    sortie=node('OutputMaterial','Surface',805,230)
    bs=node('BsdfPrincipled',nom,474,230);lie(sortie.inputs['Surface'],bs.outputs[0])
    xyz=node('NewGeometry','Coordonnées du Mont',-1820,312).outputs['Position']
    ar=genre=='A';orfin=genre=='O'
    ru=mult(xyz,(1.,1.,.71 if ar else .35))
    fond=bruit('Oxydation' if not ar else 'Exposition',590,xyz,1.38 if ar else 2.6,5.4,.69)
    train=bruit('Ruissellements',204,ru,17.1,5.,.69)
    fin=bruit('Grain',-177,xyz,118 if ar else 85,3.6,.67)
    veines=mix('Usure',-1005,270,fond,train,.36)
    couleur=rampe('Teintes locales',-694,260,veines,[(.315,palette[0]),(.493,palette[1]),(.676,palette[2])])
    mouche=rampe('Dépôts',-687,-115,mix('Efflorescences',-975,-50,fin,train,.48),[(.59,0.),(.675,.62 if ar else .43)])
    patine=mix('Patine',-304,220,couleur,(.46,.402,.235,1) if ar else (.9,.58,.24,1)if orfin else (.175,.217,.187,1),mouche)
    lie(bs.inputs['Base Color'],patine)
    lie(bs.inputs['Roughness'],rampe('Polissage',-327,602,veines,[(.37,rug-.087),(.66,rug+.129)]))
    if genre=='C':lie(bs.inputs['Metallic'],rampe('Oxydes et métal nu',-688,735,veines,[(.32,min(metal+.27,.9)),(.629,max(.08,metal-.31))]))
    else:lie(bs.inputs['Metallic'],metal)
    b=node('Bump','Martelage et grain',139,-120)
    lie(b.inputs['Height'],mix('Microrelief',-292,-145,fin,train,.44))
    lie(b.inputs['Strength'],.53 if ar else .31);lie(b.inputs['Distance'],.0028 if ar else .00072 if orfin else .0021)
    lie(bs.inputs['Normal'],b.outputs[0])
    return m

def atlas():
    a={}
    for k,n,t,mult in [
         ('cu','Cuivre du lanternon',(.068,.122,.111),1.),('co','Bronze des moulures',(.071,.098,.089),.90),
         ('cf','Cuivre de revers',(.034,.057,.056),.52),('cv','Vert-de-gris',(.102,.169,.148),1.16),
         ('c1','Tôle vert sombre',(.07,.122,.109),1.04),('c2','Tôle gris vert',(.086,.131,.127),1.13),
         ('c3','Tôle brune',(.108,.097,.075),.8),('c4','Tôle turquoise',(.097,.176,.159),1.26),
         ('c5','Tôle délavée',(.121,.149,.119),1.12)]:
        a[k]=surface(n,[(.029*mult,.024*mult,.022*mult),tuple(a*b for a,b in zip(t,(.84,.72,.717))),(.126*mult,.172*mult,.149*mult)],.484,.48,'C')
    for k,t in enumerate([(.061,.07,.091),(.049,.058,.079),(.061,.074,.089),(.074,.082,.105),(.044,.049,.059)]):
        a['a'+str(k)]=surface('Schiste '+str(k+1),[tuple(x*.42 for x in t),t,tuple(x*2.09 for x in t)],.535,.055,'A')
    for k,n,t,r,m in [
         ('pl','Plomb de rive',(.126,.132,.142),.56,.43),('fe','Fer noir',(.022,.021,.023),.68,.56),
         ('bo','Âme du poinçon',(.066,.043,.029),.69,.015),('fon','Lit des ardoises',(.027,.028,.04),.68,.02),
         ('or','Feuille d’or',(.795,.428,.091),.292,.895),('br','Laiton vieilli',(.424,.239,.078),.384,.76)]:
        a[k]=surface(n,[tuple(.49*x for x in t),t,tuple(min(1.,x*1.45)for x in t)],r,m,'O' if k in ('or','br') else 'F')
    return a

