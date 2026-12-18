"""Accord du chevet V39, à appliquer sur le master V38."""
import bpy,json
from couverture import TABLE,empreintes,tracer

CLE='Chevet • accord de la pierre et du zinc V39'
SOLEIL='Soleil • lumière rasante'
LIBRE='V39 • soleil intérieur actif'
def cible(o):
    return (o.name.startswith('Élévation ') and 'triforium et verrière' in o.name
        or o.name.startswith('Travée ') and 'chapelle' in o.name
        or o.name in ('Chevet • cadres des verrières et des chapelles','Rond-point • meneaux et remplages extérieurs'))

def noeud(t,typ,label,x,y):
    n=t.nodes.new('ShaderNode'+typ)
    n.label=label;n.location=x,y
    return n

def correction(m,sun):
    c=m.copy()
    c.name='V39 • '+m.name.replace('Baie • Chevet • ','')
    c['origine V38']=m.name
    t=c.node_tree
    def lib(label):return next(n for n in t.nodes if n.label==label)
    sortie=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    melange=sortie.inputs['Surface'].links[0].from_node
    assert melange.label in ('Traitement extérieur','Revers du chevet')
    # L'état direct, les rebonds et les volumes intérieurs restent séparés.
    # Le soleil lié aux intérieurs est masqué dans le film extérieur.
    ancien=melange.inputs[0].links[0].from_socket
    x,y=melange.location
    masque=noeud(t,'Math',LIBRE,x-218,y+228)
    masque.operation='MULTIPLY';masque.name=LIBRE
    t.links.new(ancien,masque.inputs[0]);t.links.new(masque.outputs[0],melange.inputs[0])
    masque.inputs[1].default_value=0.
    fc=masque.inputs[1].driver_add('default_value')
    dv=fc.driver
    v=dv.variables.new();v.name='cache';v.type='SINGLE_PROP'
    v.targets[0].id=sun;v.targets[0].data_path='hide_render'
    dv.expression='1.0 - cache'
    if m.name.endswith('granite appareillé des baies'):
        # Réduire le damier de teintes, tout en gardant relief et UV d'origine.
        # Limiter cette nuance au seul regard direct depuis la baie.
        appareil=lib('Assises de 32 cm')
        for inp,rgb in [('Color1',(.825,.800,.765)),('Color2',(1.22,1.18,1.115)),('Mortar',(.409,.383,.35))]:
            x,y=appareil.location
            n=noeud(t,'MixRGB','Parement extérieur • '+inp,x-330,y-180*['Color1','Color2','Mortar'].index(inp))
            n.inputs[1].default_value=appareil.inputs[inp].default_value[:]
            n.inputs[2].default_value=(*rgb,1)
            t.links.new(lib('Vue extérieure directe').outputs[0],n.inputs[0])
            t.links.new(n.outputs[0],appareil.inputs[inp])
    return c

def pierre(s):
    cache={};cibles={};soleil=s.objects[SOLEIL]
    for o in s.objects:
        if o.type!='MESH' or not cible(o):continue
        changes=[]
        for j,slot in enumerate(o.material_slots):
            m=slot.material
            if not m or not m.use_nodes:continue
            if not any(n.type=='MIX_SHADER' and n.label in ('Traitement extérieur','Revers du chevet')for n in m.node_tree.nodes):continue
            if m.name not in cache:cache[m.name]=correction(m,soleil)
            assert not o.library and 'Verre' not in m.name and 'Plombs' not in m.name
            slot.link='OBJECT';slot.material=cache[m.name]
            changes.append(j)
        if changes:cibles[o.name]=changes
    assert len(cibles)==22,(len(cibles),list(cibles))
    return dict(emplacements=cibles,materiaux={n:c.name for n,c in cache.items()})

def zinc():
    m=bpy.data.materials.new('V39 • Zinc laminé, patine de la baie')
    m.use_nodes=True
    m.diffuse_color=(.194,.198,.20,1)
    t=m.node_tree;connect=t.links.new
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value=.41
    pos=noeud(t,'NewGeometry','Position sur le Mont',-1500,550).outputs['Position']
    uv=noeud(t,'TexCoord','Axe des lés',-1500,-130).outputs['UV']
    ox=noeud(t,'Attribute','Par feuille',-1450,818)
    ox.attribute_name='Oxydation'
    def echelle(coord,v,x,y):
        k=noeud(t,'VectorMath','Sens des coulures',x,y);k.operation='MULTIPLY'
        connect(coord,k.inputs[0]);k.inputs[1].default_value=v
        return k.outputs[0]
    def bruit(coord,label,f,x,y):
        b=noeud(t,'TexNoise',label,x,y)
        connect(coord,b.inputs['Vector'])
        for key,val in [('Scale',f),('Detail',4),('Roughness',.658)]:b.inputs[key].default_value=val
        return b.outputs[0]
    def facteur(a,label,g,b,x,y):
        n=noeud(t,'Math',label,x,y);n.operation='MULTIPLY_ADD'
        connect(a,n.inputs[0]);n.inputs[1].default_value=g
        if type(b) is float:n.inputs[2].default_value=b
        else:connect(b,n.inputs[2])
        return n.outputs[0]
    def produit(u,v,x,y):
        n=noeud(t,'Math','Patine',x,y);n.operation='MULTIPLY'
        connect(u,n.inputs[0]);connect(v,n.inputs[1])
        return n.outputs[0]
    a=bruit(pos,'Patine du métal',2.5,-1240,540)
    b=bruit(echelle(uv,(13,1.7,1),-1230,80),'Lavage suivant la pente',1.7,-1000,80)
    grain=bruit(pos,'Grain du zinc',108,-1020,-286)
    gouttes=bruit(pos,'Piqûres',18.2,-765,-411)
    k=facteur(a,'Plages mates',.44,.781,-1000,560)
    k=produit(k,facteur(b,'Ressuyage',.50,.75,-754,217),-531,517)
    k=produit(k,ox.outputs['Fac'],-325,581)
    k=produit(k,facteur(gouttes,'Sels',.29,.855,-510,-255),-299,349)
    base=noeud(t,'VectorMath','Zinc à la lumière du jour',-107,597)
    base.operation='SCALE';base.inputs[0].default_value=(.194,.202,.205)
    connect(k,base.inputs['Scale']);connect(base.outputs[0],p.inputs['Base Color'])
    connect(facteur(b,'Matité',.39,.402,-267,51),p.inputs['Roughness'])
    normal=None
    for j,(src,nom,h,force) in enumerate([(b,'Ondulations du laminage',.007,.225),(grain,'Oxydation fine',.0008,.34)]):
        n=noeud(t,'Bump',nom,-298+j*217,-357)
        n.inputs['Strength'].default_value=force;n.inputs['Distance'].default_value=h
        connect(src,n.inputs['Height'])
        if normal:connect(normal,n.inputs['Normal'])
        normal=n.outputs['Normal']
    connect(normal,p.inputs['Normal'])
    return m

def appliquer(s):
    if CLE in s:return json.loads(s[CLE])
    q=pierre(s)
    lots,stat=tracer(*empreintes(s))
    col=bpy.data.collections.new('V39 • Zinc du déambulatoire')
    s.objects[TABLE].users_collection[0].children.link(col)
    m=zinc()
    q['terrasse']=stat
    q['lots']={'Zinc • '+nom:lot.objet('Zinc • '+nom,m,col) for nom,lot in lots.items()}
    s[CLE]=json.dumps(q,ensure_ascii=False)
    bpy.context.view_layer.update()
    return q

