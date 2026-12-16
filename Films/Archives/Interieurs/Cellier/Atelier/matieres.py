"""Matières métriques du Cellier, sources entièrement internes à Blender."""
import bpy
from mathutils import Vector
def teinte(v):
    return (*v,1.) if len(v)==3 else v
def couleur(c,k):
    return tuple(a*k for a in c)
def peinture(nom,c,rough=.8,metal=0):
    m=bpy.data.materials.new('CL • '+nom)
    m.diffuse_color=teinte(c)
    m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=teinte(c)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m
class Graphe:
    def __init__(self,m):
        self.t=m.node_tree
        self.bs=self.t.nodes['Principled BSDF']
        self.bs.location=(1000,500);self.t.nodes['Material Output'].location=(1340,510)
        self.uv=self.noeud('TexCoord',-1730,520).outputs['Object']
    def noeud(self,type,x,y,label=''):
        n=self.t.nodes.new('ShaderNode'+type)
        n.location=x,y;n.label=label
        return n
    def alimenter(self,entree,val):
        if isinstance(val,bpy.types.NodeSocket):self.t.links.new(val,entree)
        else:entree.default_value=val
    def grain(self,x,y,ech,ordre,nom,uv=None,rug=.68):
        n=self.noeud('TexNoise',x,y,nom)
        self.alimenter(n.inputs[0],uv if uv else self.uv)
        n.inputs['Scale'].default_value=ech;n.inputs['Roughness'].default_value=rug;n.inputs['Detail'].default_value=ordre
        return n.outputs[0]
    def courbe(self,x,y,fac,p,nom):
        n=self.noeud('ValToRGB',x,y,nom)
        self.alimenter(n.inputs[0],fac)
        r=n.color_ramp.elements
        for i,(f,c) in enumerate(p):
            a=r[i] if i<2 else r.new(f)
            a.position=f
            a.color=teinte(c if isinstance(c,tuple) else (c,c,c))
        return n.outputs[0]
    def mix(self,x,y,fac,a,b,op='MIX'):
        n=self.noeud('MixRGB',x,y);n.blend_type=op
        for k,v in enumerate((fac,a,b)):self.alimenter(n.inputs[k],v)
        return n.outputs[0]
    def bump(self,x,y,height,force,dist,norm=None):
        n=self.noeud('Bump',x,y,'Relief en mètres')
        n.inputs['Strength'].default_value=force;n.inputs['Distance'].default_value=dist
        self.alimenter(n.inputs['Height'],height)
        if norm:self.alimenter(n.inputs['Normal'],norm)
        return n.outputs['Normal']
def roche(nom,c,mode):
    sol=mode in ('pave','terre');enduit=mode in ('chaux','mur','fut','chap','embr','encad');bois=mode in ('bois','brun');poli=enduit
    m=peinture(nom,c,.77)
    g=Graphe(m)
    v=g.uv
    if bois:
        n=g.noeud('VectorMath',-1480,400,'Fil du chêne');n.operation='MULTIPLY'
        g.alimenter(n.inputs[0],v);n.inputs[1].default_value=(.49,9.,15.)
        v=n.outputs[0]
    a=g.grain(-1330,1100,1.37 if not sol else 3.2,5,'Patine diffuse',v)
    b=g.grain(-1330,670,13 if not bois else 3.4,5,'Grain de taille',v)
    f=g.grain(-1330,245,68 if not bois else 12,3.7,'Inclusions minérales',v)
    micro=g.grain(-1330,-170,272 if not bois else 28,2.3,'Cristaux et sable',v)
    attr=g.noeud('Attribute',-922,1410,'Nuance propre à chaque pierre')
    attr.attribute_name='assise'
    k=.53 if not poli else (.82 if mode=='chaux' else .699)
    e=g.courbe(-1000,1050,a,[(.255,couleur(c,k)),(.718,couleur(c,1.28 if not poli else 1.09)),(.455,couleur(c,.92))],'Sels, reprises et auréoles')
    ton=g.mix(-632,1150,1,e,attr.outputs['Color'],'MULTIPLY')
    b2=g.courbe(-1000,660,b,[(.28,(.39,.38,.39)),(.67,(1.16,1.12,1.045)),(.455,(.81,.815,.845))],'Veines et lits anciens')
    ton=g.mix(-390,945,.72 if not poli else .35,ton,b2,'MULTIPLY')
    gr=g.courbe(-1000,245,f,[(.30,.17),(.68,1.39),(.405,.62),(.536,1.0)],'Cavités')
    ton=g.mix(-160,746,.59 if not poli else .26,ton,gr,'MULTIPLY')
    mi=g.courbe(-1000,-187,micro,[(.328,.145),(.68,1.52),(.501,.88)],'Mica')
    ton=g.mix(75,640,.159 if enduit else .42,ton,mi,'MULTIPLY')
    if not sol and not bois and not poli:
        sep=g.noeud('SeparateXYZ',-922,-563,'Hauteur du parement')
        g.alimenter(sep.inputs[0],g.uv)
        pied=g.courbe(-632,-527,sep.outputs[2],[(0.,.46),(.68,1.)],'Usure au pied des murs')
        ton=g.mix(310,686,1,ton,pied,'MULTIPLY')
    if mode in ('arc','granit','pave','base'):
        trous=g.courbe(-655,-257,f,[(.284,1.),(.378,0.)],'Porosité des blocs')
        ton=g.mix(535,660,trous,ton,(.092,.072,.065,1.))
    if enduit:
        incr=g.courbe(-623,388,b,[(.239,.57),(.333,0)],'Lacunes du badigeon')
        ton=g.mix(545,635,incr,ton,(.28,.235,.187,1))
    g.alimenter(g.bs.inputs['Base Color'],ton)
    g.bs.inputs['Specular IOR Level'].default_value=.29 if not sol else .39
    rug=g.courbe(280,380,f,[(.26,.275 if sol else .48),(.78,.68 if sol else .94)],'Polissage irrégulier')
    g.alimenter(g.bs.inputs['Roughness'],rug)
    echelle=.177 if poli or bois else (.372 if sol else .595)
    relief=g.bump(-344,85,b,.73,.025*echelle)
    relief=g.bump(-86,5,gr,.61,.0073*echelle,relief)
    relief=g.bump(193,-145,mi,.51,.0018*echelle,relief)
    g.alimenter(g.bs.inputs['Normal'],relief)
    return m
def fabriquer():
    d={k:roche(nom,c,k) for k,nom,c in [
      ('bande','Liseré des piles',(.267,.242,.228)),('granit','Socles en granit',(.416,.399,.376)),('base','Granite usé',(.391,.366,.326)),
      ('arc','Encadrement de granit',(.431,.416,.389)),
      ('chaux','Badigeon clair des voûtes',(.688,.634,.541)),
      ('mur','Enduit • blanc cassé',(.578,.538,.463)),
      ('embr','Chaux des embrasures',(.606,.585,.541)),
      ('encad','Bords de taille',(.562,.542,.502)),
      ('fut','Badigeon sur granit',(.518,.497,.463)),('chap','Chapiteaux et tailloirs',(.646,.619,.573)),
      ('joint','Mortier de chaux',(.403,.386,.355)),
      ('pave','Dalles de granite polies',(.303,.28,.254)),('sable','Joints du dallage',(.21,.197,.174)),
      ('brun','Chêne des barres',(.174,.085,.042)),('bois','Chêne des vantaux',(.111,.049,.021))]}
    for cle,nom,c,r,t in [('fer','Pentures en fer',(.05,.044,.039),.44,.66),('plomb','Plomb oxydé',(.038,.043,.048),.46,.57),('noir','Retraits de menuiserie',(.039,.03,.024),.92,0)]:
        d[cle]=peinture(nom,c,r,t)
    for i,c in enumerate([(.818,.882,.892),(.891,.912,.907),(.759,.825,.865),(.814,.865,.837)]):
        m=peinture('Verre soufflé • '+str(i+1),c,.062)
        g=Graphe(m);bs=g.bs
        bs.inputs['Transmission Weight'].default_value=.988;bs.inputs['IOR'].default_value=1.51
        nr=g.grain(300,490,7,4,'Ondulation du verre')
        g.alimenter(bs.inputs['Normal'],g.bump(588,365,nr,.25,.0027))
        lp=g.noeud('LightPath',1070,900,'Transmission des ombres')
        cl=g.noeud('BsdfTransparent',1315,440,'Jour filtré');cl.inputs[0].default_value=teinte(couleur(c,.92))
        mix=g.noeud('MixShader',1580,580)
        for j,p in enumerate((lp.outputs['Is Shadow Ray'],bs.outputs[0],cl.outputs[0])):g.alimenter(mix.inputs[j],p)
        sort=g.t.nodes['Material Output'];sort.location=(1840,615)
        g.alimenter(sort.inputs[0],mix.outputs[0])
        d['v'+str(i)]=m
    m=peinture('Lentilles des suspensions',(.89,.816,.726),.34)
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(1.,.78,.533,1.)
    b.inputs['Emission Strength'].default_value=3.85
    d['verrine']=m
    return d
