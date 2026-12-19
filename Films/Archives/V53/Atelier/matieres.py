from granit import *
def nuance(nom,base,rug,metal,taille,var):
    m=bpy.data.materials.new('V53 • '+nom);m.use_nodes=True
    m.diffuse_color=(*base,1.)
    t=m.node_tree
    def node(ty,x,y):
        n=t.nodes.new('ShaderNode'+ty);n.location=(x,y);return n
    bs=t.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rug;bs.inputs['Metallic'].default_value=metal
    g=node('NewGeometry',-1120,0)
    n=node('TexNoise',-910,40);t.links.new(g.outputs['Position'],n.inputs['Vector'])
    n.inputs['Scale'].default_value=taille;n.inputs['Detail'].default_value=6.;n.inputs['Roughness'].default_value=.66
    r=node('ValToRGB',-638,77);t.links.new(n.outputs[0],r.inputs[0])
    for e,a,k in zip(r.color_ramp.elements,[.27,.72],[1.-var,1.+var]):e.position=a;e.color=(*(k*t for t in base),1)
    t.links.new(r.outputs[0],bs.inputs['Base Color'])
    b=node('Bump',-356,-100);b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.0035
    t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    return m

def atlas_mat():
    m={k:granit(k)for k in TONS}
    m['faitiere']=nuance('Crête de terre cuite',(.137,.064,.046),.75,.01,14,.48)
    for i,(n,c) in enumerate([('Bleuté',(.067,.078,.10)),('Graphite',(.055,.063,.079)),('Glauque',(.063,.075,.082)),('Cendré',(.081,.087,.102)),('Foncé',(.044,.049,.058))]):
        m['schiste'+str(i+1)]=nuance('Ardoise • '+n,c,.52+.025*(i%3),.033,14,.58)
    for k,n,c,r,f in [('solin','Plomb du raccord',(.114,.124,.130),.65,.32),('zinc','Zinc patiné',(.164,.17,.174),.47,.55),('fer','Barlotières',(.043,.042,.037),.52,.47),('came','Plomb des verres',(.083,.084,.073),.55,.38),('verre','Vitre de lucarne',(.034,.049,.061),.22,.39),('chene','Chêne vieilli',(.081,.053,.032),.76,0.)]:
        m[k]=nuance(n,c,r,f,23,.57)
    return m

