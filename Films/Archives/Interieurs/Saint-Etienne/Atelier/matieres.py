"""Matières métriques de la crypte, sources entièrement internes à Blender."""
import bpy
from mathutils import Vector
def teinte(v):
    return (*v,1.) if len(v)==3 else v
def couleur(c,k):
    return tuple(a*k for a in c)
def peinture(nom,c,rough=.8,metal=0):
    m=bpy.data.materials.new('SE • '+nom)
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
    sol=mode in ('pave','terre');enduit=mode=='chaux';bois=mode in ('bois','brun');poli=mode in ('autel','voile','nacre','fond','fre','bord')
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
    k=.41 if not poli else .78
    e=g.courbe(-1000,1050,a,[(.255,couleur(c,k)),(.718,couleur(c,1.28 if not poli else 1.09)),(.455,couleur(c,.92))],'Sels, reprises et auréoles')
    ton=g.mix(-632,1150,1,e,attr.outputs['Color'],'MULTIPLY')
    b2=g.courbe(-1000,660,b,[(.28,(.39,.38,.39)),(.67,(1.16,1.12,1.045)),(.455,(.81,.815,.845))],'Veines et lits anciens')
    ton=g.mix(-390,945,.72 if not poli else .35,ton,b2,'MULTIPLY')
    gr=g.courbe(-1000,245,f,[(.30,.17),(.68,1.39),(.405,.62),(.536,1.0)],'Cavités')
    ton=g.mix(-160,746,.59 if not poli else .26,ton,gr,'MULTIPLY')
    mi=g.courbe(-1000,-187,micro,[(.328,.145),(.68,1.52),(.501,.88)],'Mica')
    ton=g.mix(75,640,.44,ton,mi,'MULTIPLY')
    if not sol and not bois and not poli:
        sep=g.noeud('SeparateXYZ',-922,-563,'Hauteur du parement')
        g.alimenter(sep.inputs[0],g.uv)
        pied=g.courbe(-632,-527,sep.outputs[2],[(0.,.46),(.68,1.)],'Usure au pied des murs')
        ton=g.mix(310,686,1,ton,pied,'MULTIPLY')
    if mode in ('arc','granit','pave'):
        trous=g.courbe(-655,-257,f,[(.284,1.),(.378,0.)],'Porosité des blocs')
        ton=g.mix(535,660,trous,ton,(.092,.072,.065,1.))
    if mode in ('nacre','voile'):
        occ=g.noeud('AmbientOcclusion',135,1145,'Taille en creux')
        occ.samples=5;occ.inputs['Distance'].default_value=.035
        ton=g.mix(327,989,.61,ton,occ.outputs[0],'MULTIPLY')
    if mode in ('nacre','voile','moellon'):
        stries=g.courbe(-623,568,b,[(.31,.64),(.435,0.)],'Vieillissement du relief')
        ton=g.mix(340,670,stries,ton,(.157,.13,.091,1))
        pores=g.courbe(-642,42,f,[(.284,.91),(.351,0.)],'Accidents de surface')
        ton=g.mix(537,680,pores,ton,(.086,.075,.065,1))
    if enduit:
        incr=g.courbe(-623,388,b,[(.292,.795),(.392,0)],'Lacunes du badigeon')
        ton=g.mix(545,635,incr,ton,(.159,.109,.069,1))
    g.alimenter(g.bs.inputs['Base Color'],ton)
    g.bs.inputs['Specular IOR Level'].default_value=.29 if not sol else .39
    rug=g.courbe(280,380,f,[(.26,.275 if sol else .48),(.78,.68 if sol else .94)],'Polissage irrégulier')
    g.alimenter(g.bs.inputs['Roughness'],rug)
    echelle=.22 if poli or bois else (.23 if mode=='terre' else (.44 if enduit else .83))
    relief=g.bump(-344,85,b,.73,.025*echelle)
    relief=g.bump(-86,5,gr,.61,.0073*echelle,relief)
    relief=g.bump(193,-145,mi,.51,.0018*echelle,relief)
    g.alimenter(g.bs.inputs['Normal'],relief)
    return m
def fabriquer():
    d={k:roche(nom,c,k) for k,nom,c in [
      ('terre','Terre cuite • rouge de four',(.217,.094,.063)),('nacre','Calcaire de la Pietà',(.523,.506,.43)),('fin','Appareil du mur sud',(.313,.279,.242)),('moellon','Pierre éclatée',(.347,.278,.218)),('voile','Voile en calcaire',(.398,.384,.322)),('bord','Filet ocre',(.407,.235,.129)),('fre','Sinopia de la fresque',(.286,.082,.051)),('fond','Pigment éteint',(.508,.432,.31)),('brun','Chêne ciré',(.094,.044,.021)),
      ('granit','Granit gris perle',(.375,.313,.263)),
      ('arc','Claveaux de granit taillé',(.328,.282,.247)),
      ('chaux','Chaux des voûtains',(.633,.572,.482)),
      ('joint','Mortier de chaux et sable',(.541,.493,.428)),
      ('pave','Pavés polis par le passage',(.247,.205,.17)),
      ('sable','Sol • joints anciens',(.508,.45,.39)),
      ('autel','Table • calcaire clair',(.555,.506,.435)),
      ('bois','Chêne et brou de noix',(.118,.054,.019))]}
    for cle,nom,c,r,t in [('creux','Calcaire en retrait',(.122,.111,.092),.82,0),('cire','Cire d’abeille',(.83,.669,.421),.48,0),('fer','Ferronnerie',(.045,.041,.036),.39,.68),('plomb','Verrière • plomb oxydé',(.021,.026,.027),.53,.59),
        ('bronze','Croix • bronze bruni',(.251,.142,.049),.32,.78),('lettre','Laiton mat',(.65,.5,.26),.51,.4),
        ('signe','Cartel • vert de gris',(.023,.063,.055),.7,0),('noir','Ombre des retraits',(.044,.035,.026),.94,0)]:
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
    return d
