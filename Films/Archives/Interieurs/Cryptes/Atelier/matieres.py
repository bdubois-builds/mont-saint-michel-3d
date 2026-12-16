"""Matières métriques des raccords de la Merveille, sources entièrement internes à Blender."""
import bpy
from mathutils import Vector
def teinte(v):
    return (*v,1.) if len(v)==3 else v
def couleur(c,k):
    return tuple(a*k for a in c)
def peinture(nom,c,rough=.8,metal=0):
    m=bpy.data.materials.new('CR • '+nom)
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
    ton=g.mix(75,640,.421 if enduit else .565,ton,mi,'MULTIPLY')
    if not sol and not bois and not poli:
        sep=g.noeud('SeparateXYZ',-922,-563,'Hauteur du parement')
        g.alimenter(sep.inputs[0],g.uv)
        pied=g.courbe(-632,-527,sep.outputs[2],[(-3.35,.58),(-1.72,1.)],'Usure au pied des murs')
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
    echelle=.316 if poli or bois else (.372 if sol else .595)
    relief=g.bump(-344,85,b,.73,.025*echelle)
    relief=g.bump(-86,5,gr,.61,.0073*echelle,relief)
    relief=g.bump(193,-145,mi,.51,.0018*echelle,relief)
    g.alimenter(g.bs.inputs['Normal'],relief)
    return m
def fabriquer():
    from pathlib import Path
    d={k:roche(nom,c,k) for k,nom,c in [
        ('granit','Granit taillé',(.338,.312,.285)),
        ('arc','Granit des claveaux',(.404,.37,.333)),
        ('moellon','Petit appareil à la chaux',(.342,.308,.272)),
        ('brut','Rocher du chevet',(.303,.273,.231)),
        ('chaux','Berceaux chaulés',(.66,.614,.539)),
        ('mur','Enduit sur maçonnerie',(.544,.479,.394)),
        ('joint','Mortier clair',(.391,.357,.322)),
        ('terre','Brique plate',(.42,.226,.153)),
        ('ferme','Terre pâlie',(.533,.356,.266)),
        ('pave','Dalles de granit',(.348,.321,.291)),
        ('schiste','Lits de schiste',(.173,.171,.166)),
        ('base','Socle gris',(.331,.304,.274)),
        ('sable','Joints du sol',(.215,.17,.136)),
        ('bois','Chêne',(.108,.061,.036)),
        ('brun','Banc en bois ciré',(.09,.05,.029))]}
    d['fer']=peinture('Fer forgé',(.049,.038,.029),.56,.65)
    d['table']=peinture('Pierre sombre polie',(.064,.05,.039),.283,.17)
    d['noir']=peinture('Fonds de joints',(.031,.022,.017),.97)
    m=peinture('Verre dépoli',(.91,.89,.72),.287)
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Transmission Weight'].default_value=.94
    b.inputs['IOR'].default_value=1.493
    g=Graphe(m)
    onde=g.grain(300,490,13,4,'Ondulations')
    g.alimenter(b.inputs['Normal'],g.bump(567,317,onde,.232,.0031))
    d['verre']=m
    d['calcaire']=roche('Corbeilles claires',(.48,.443,.392),'chap')
    d['fut']=roche('Granodiorite • fûts monolithes',(.339,.325,.311),'fut')
    d['voute']=roche('Blocage et chaux usés',(.419,.386,.351),'voute')
    d['algue']=roche('Dépôts sous les jours nord',(.219,.218,.164),'brut')
    d['clou']=peinture('Fer aux arêtes polies',(.149,.115,.082),.38,.76)
    d['nuit']=peinture('Obscurité',(.009,.007,.006))
    d['balise']=peinture('Balise de marche',(.684,.374,.123))
    bs=d['balise'].node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(1,.456,.117,1)
    bs.inputs['Emission Strength'].default_value=11
    return d
