from granit import *
def nuance(nom,base,rug,metal,taille,var):
    m=bpy.data.materials.new('V57 • '+nom);m.use_nodes=True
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
    m['laiton']=nuance('Laiton patiné',(.253,.167,.079),.53,.51,13,.44)
    for i,(n,c) in enumerate([('Bleuté',(.067,.078,.10)),('Graphite',(.055,.063,.079)),('Glauque',(.063,.075,.082)),('Cendré',(.081,.087,.102)),('Foncé',(.044,.049,.058))]):
        m['schiste'+str(i+1)]=nuance('Ardoise • '+n,c,.52+.025*(i%3),.033,14,.58)
    for k,n,c,r,f in [('solin','Plomb du raccord',(.114,.124,.130),.65,.32),('zinc','Zinc patiné',(.124,.15,.164),.63,.31),('fer','Barlotières',(.043,.042,.037),.52,.47),('came','Plomb des verres',(.083,.084,.073),.55,.38),('verre','Vitre de lucarne',(.034,.049,.061),.22,.39),('chene','Chêne vieilli',(.081,.053,.032),.76,0.)]:
        m[k]=nuance(n,c,r,f,7,.35) if k=='zinc' else nuance(n,c,r,f,23,.57)
    m['ombre']=nuance('Fond des jours',(.013,.014,.012),.93,0,8,.19)
    m['peinture']=nuance('Chêne peint et usé',(.347,.313,.234),.77,.016,67,.53)
    m['bac']=nuance('Métal bleui',(.118,.148,.166),.64,.28,6,.36)
    for i,c in enumerate([(.029,.055,.017),(.045,.082,.026),(.073,.126,.034),(.107,.149,.046)],1):
        m['feu'+str(i)]=nuance('Lierre du rocher '+str(i),c,.66,.01,21,.49)
    for j,c in enumerate([(.052,.079,.082),(.068,.091,.086),(.056,.073,.073)]):
        m['vitra'+str(j)]=nuance('Verre gris vert '+str(j+1),c,.232,.195,19,.49)
    m['planches']=nuance('Volet grisé',(.099,.078,.057),.72,.01,31,.52)
    for j,c in enumerate([(.091,.067,.047),(.084,.074,.056),(.067,.058,.053),(.102,.087,.064),(.061,.052,.043)],1):
        m['pav'+str(j)]=nuance('Empierrement humide '+str(j),c,.85,.012,18,.63)
    m['joint']=nuance('Terre de pente',(.048,.044,.032),.924,.0,25,.585)
    m['mousse']=nuance('Mousses du glacis',(.094,.102,.029),.91,.0,39,.61)
    m['lichen']=nuance('Lichen de pente',(.203,.138,.041),.895,.0,36,.64)
    m['ecorce']=nuance('Rameaux patinés',(.056,.038,.021),.913,.0,33,.51)
    m['herbe']=nuance('Herbe tendre',(.119,.151,.027),.84,.0,28,.418)
    m['foin']=nuance('Herbe sèche',(.242,.184,.068),.866,.0,29,.57)
    for k,n,c in [('pourpre','Prunus',(.068,.019,.023)),('bronze','Folioles rouges',(.097,.031,.022)),('ivoire','Tôle peinte',(.539,.582,.595)),('blanc','Laque blanche',(.722,.738,.734)),('acier','Métal nervuré',(.314,.372,.399)),('patine','Ardoise altérée',(.129,.116,.078))]:m[k]=nuance(n,c,.58,.128,18,.22)
    for i,c in enumerate([(.251,.213,.176),(.264,.231,.202),(.234,.210,.188)],1):
        m['dalle'+str(i)]=nuance('Pierre des terrasses '+str(i),c,.76,0.,11.,.27)
    m['lin']=nuance('Toile gris bleuté',(.181,.235,.24),.94,.0,29,.22)
    m['feu5']=nuance('Feuilles de l’année',(.159,.205,.041),.71,.0,29,.513)
    return m
