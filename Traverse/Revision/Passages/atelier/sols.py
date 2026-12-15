"""Montée extérieure du Châtelet. Blender 4.5, repère de la Traversée.

Le nez manquant à l'intérieur du virage est prolongé dans la bande non
praticable séparant le passage du muret. La grille est inspirée de t120
(Panoramax, thosam, 14 juillet 2024). Les dimensions et le profil des
pierres sont estimés. Aucun média externe ni changement de grille de marche.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

MARCHES='Marches • pierres et nez adoucis'
PIERRE='Sols • granit de chaussée'
PAVES='Pavés des venelles et courtines • '
RUE='Pavés taillés • Avancée et Grande Rue.'
ZONE='Passages • raccord et fonte'
DECALAGE='Décalage minéral'
# Extraits de l’axe de marche, x, y et z en m.
AXE=np.array([[106.4,16,20.9],[103,23.1,22.2],[100.9,30.6,23.1],[97.2,37.7,24.2],
    [95.1,41.2,25.4],[88.6,47.4,27.4],[82.3,53.6,29.8],[77.1,60.3,31.4],
    [74.4,63.6,32.4],[71,66,33.3],[67.1,65.9,35.4],[63.4,64.7,36.6],
    [59.6,63.8,37.8],[55.8,63.1,39.1],[51.8,63,39.7],[50.3,60.4,40],
    [50.2,48.5,45.2],[49.7,36.6,49.7],[49.6,28.7,51.9],[48.7,24.9,52]],'f')

def bord(v):
    """Distance au centre de la montée, appliquée au bloc entier."""
    d2=np.full(len(v),1e5,'f')
    for a,b in zip(AXE[:-1],AXE[1:]):
        e=b-a
        f=np.clip(((v-a)@e)/(e@e),0.,1.)
        dv=v-a-e*f[:,None]
        d2=np.minimum(d2,np.einsum('ij,ij->i',dv,dv))
    return np.sqrt(d2)

def lire(cle,obj,dtype='i',n=1):
    a=np.empty((len(obj),n),dtype)
    obj.foreach_get(cle,a.ravel())
    return a if n>1 else a[:,0]

def carreau(m):
    return lire('co',m.vertices,'f',3)

def shader(escalier):
    """Copie indépendante. Les anciens matériaux restent affectés hors trajet."""
    mat=bpy.data.materials[PIERRE].copy()
    mat.name='Montée • '+('granit bouchardé et usure du nez' if escalier else 'pavés ressuyés')
    t=mat.node_tree
    nodes={n.label:n for n in t.nodes if n.label}
    # Conserver la variation locale d’humidité sans transformer la pente en miroir.
    n=nodes['Assombrissement']
    n.inputs[3].default_value=.79 if escalier else .71
    n.inputs[4].default_value=1.17
    nodes['Polissage humide'].inputs[3].default_value=.36 if escalier else .31
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    old=bs.inputs['Base Color'].links[0].from_node
    # Équilibre du granit gris en lumière diffuse.
    old.inputs[2].default_value=(1.49,1.50,1.50,1) if escalier else (1.43,1.46,1.47,1)
    if not escalier:return mat
    col=nodes['Feldspath, mica et quartz']
    coord=col.inputs[0].links[0].from_socket
    def noeud(type_,xy,label):
        obj=t.nodes.new('ShaderNode'+type_)
        obj.location=xy
        obj.label=label
        return obj
    offset=noeud('Attribute',(-1790,770),'Découpe par pierre')
    offset.attribute_name=DECALAGE
    add=noeud('VectorMath',(-1400,740),'Origine du bloc')
    add.operation='ADD'
    t.links.new(coord,add.inputs[0])
    t.links.new(offset.outputs['Vector'],add.inputs[1])
    t.links.new(add.outputs[0],col.inputs['Vector'])
    # Piqûres de taille, à l’échelle de la face vue à pied. Le nez lissé
    # et la face verticale ont chacun leur propre patine par anneau.
    pic=noeud('TexVoronoi',(-842,-700),'Boucharde • pas irrégulier')
    pic.inputs['Scale'].default_value=147.
    pic.inputs['Randomness'].default_value=.71
    t.links.new(coord,pic.inputs['Vector'])
    grain=nodes['Grain et piqûres']
    grain.inputs['Scale'].default_value=49.
    mix=noeud('MixRGB',(-324,-602),'Creux du granite')
    mix.inputs[0].default_value=.25
    t.links.new(grain.outputs['Fac'],mix.inputs[1])
    t.links.new(pic.outputs['Distance'],mix.inputs[2])
    bump=nodes['Relief en mètres']
    t.links.new(mix.outputs['Color'],bump.inputs['Height'])
    bump.inputs['Strength'].default_value=.56
    nodes['Grain atténué sous l’eau'].inputs[3].default_value=.0021
    return mat

def affecter(m,f,mat):
    assert m.users==1 and m.materials[0].name==PIERRE
    ids=lire('material_index',m.polygons)
    choix=(ids==0)&f
    ids[choix]=len(m.materials)
    m.materials.append(mat)
    m.polygons.foreach_set('material_index',ids)
    m.update()
    return int(choix.sum())

def coffrage(m,mat):
    # Les blocs du modèle initial sont composés de six anneaux et d’un dessus.
    tailles=lire('loop_total',m.polygons)
    fin=np.flatnonzero(tailles>4)
    debut=np.r_[0,fin[:-1]+1]
    n=tailles[fin]
    assert (fin-debut==5*n).all()
    xyz=carreau(m)
    assert 6*n.sum()==len(xyz)
    starts=6*(n.cumsum()-n)
    cent=np.add.reduceat(xyz,starts,axis=0)/(6*n[:,None])
    dist=bord(cent)
    sel=dist<3.65
    assert sel.any()
    at=m.color_attributes['Quartz']
    c=lire('color',at.data,'f',4)
    rng=np.random.default_rng(1470)
    delta=np.zeros((len(xyz),3),'f')
    # Conserver les sommets de circulation et le chanfrein qui les porte.
    # Au départ de la volée en éventail, la marche initiale finissait en pointe
    # contre la seconde. Dresser sa joue pour recevoir le retour.
    a=int(np.searchsorted(fin,96768))
    assert fin[a]==96768 and n[a]==18 and sel[a]
    q=xyz[starts[a]:starts[a]+108].reshape(6,18,3)
    assert np.linalg.norm(q[2,0]-[71.58842,65.493,32.910])<.002
    d=np.array([[71.622,65.462],[71.669,65.623],[71.514,65.441],[71.524,65.435],[71.616,65.436]])-q[2,[0,1,15,16,17],:2]
    q[:,[0,1,15,16,17],:2]+=np.array([1.,1.,1.,.98,.96,.77])[:,None,None]*d
    m.vertices.foreach_set('co',xyz.ravel())
    for k in np.flatnonzero(sel):
        # Le même décalage traverse les chanfreins et la contremarche.
        l=starts[k]
        r=l+6*n[k]
        delta[l:r]=rng.random(3)
        t=c[l:r].reshape(6,n[k],4)
        # Les joints latéraux sont plus sombres que la partie passant sous le pied.
        # Le centre du giron garde des tons proches des paliers.
        t[0,:,:3]*=.80
        t[1,:,:3]*=.89
        t[2,:,:3]*=.91
        t[3,:,:3]*=1.045
        t[3,:,3]*=.94
        t[4:,:,:3]*=np.array([1.018,1.,.986])
    at.data.foreach_set('color',c.ravel())
    a=m.attributes.new(DECALAGE,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',delta.ravel())
    nf=affecter(m,np.repeat(sel,fin+1-debut),mat)
    return dict(blocs=int(sel.sum()),faces=nf,profil_repris=96768)

def patiner_rue(m,mat):
    xyz=carreau(m)
    # Les pavés en bombé portent un anneau supplémentaire séparé en mémoire.
    # Tous les points d’un bloc sont liés par arêtes. Les indices minimum
    # se propagent aux anneaux pour conserver le même matériau sur tout le bloc.
    e=lire('vertices',m.edges,'i',2)
    p=np.arange(len(xyz),dtype='i')
    for _ in range(24):
        d=np.minimum(p[e[:,0]],p[e[:,1]])
        if (p[e[:,0]]==p[e[:,1]]).all():break
        np.minimum.at(p,e[:,0],d)
        np.minimum.at(p,e[:,1],d)
        p=p[p]
    else:raise RuntimeError('Pavés non séparés')
    sel=np.zeros(len(p),bool)
    unique=np.unique(p)
    sel[unique]=bord(xyz[unique])<3.35
    ident=p[lire('vertex_index',m.loops)[lire('loop_start',m.polygons)]]
    return int(sel.sum()),affecter(m,sel[ident],mat)

class Pierres:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.indice=[]

    def volume(self,anneaux,indice=0):
        """Anneaux convexes dans le sens trigonométrique, du bas vers le haut."""
        start=len(self.v)
        n=len(anneaux[0])
        self.f.append(tuple(range(start+n-1,start-1,-1)))
        self.v.extend(anneaux[0])
        for ring in anneaux[1:]:
            self.v.extend(ring)
            for i in range(n):
                a=start+i
                b=start+(i+1)%n
                self.f.append((a,b,b+n,a+n))
            start+=n
        self.f.append(tuple(range(start,start+n)))
        self.indice.extend([indice]*(2+(len(anneaux)-1)*n))

    def objet(self,nom,coll,mat):
        m=bpy.data.meshes.new(nom)
        m.from_pydata(self.v,[],self.f)
        for ma in mat:m.materials.append(ma)
        m.polygons.foreach_set('material_index',self.indice)
        m.update()
        assert not m.validate()
        o=bpy.data.objects.new(nom,m)
        coll.objects.link(o)
        return o

def retour(coll,mat):
    # Rive du muret x=70,658…71,803 et face de la marche suivante
    # x=71,058…71,510. Le bloc repose dans le lit de la chaussée.
    p=np.array([[71.010,64.667],[71.342,64.723],[71.354,64.732],
                [71.610,65.412],[71.607,65.428],[71.494,65.428]])
    d=p.mean(axis=0)-p
    d/=np.linalg.norm(d,axis=1)[:,None]
    rings=[(32.661,0.),(32.905,0.),(32.918,.0035),(32.926,.012)]
    pierre=Pierres()
    pierre.volume([np.c_[p+delta*d,np.full(len(p),z)] for z,delta in rings])
    o=pierre.objet('Montée • retour du giron au jardin',coll,[mat])
    m=o.data
    tint=m.color_attributes.new('Quartz','FLOAT_COLOR','POINT')
    couleurs=[(.48,.52,.65,1.),(.68,.81,.97,1.),(.76,.88,1.02,.91),(.73,.84,.97,1.)]
    tint.data.foreach_set('color',np.repeat(np.array(couleurs,'f'),len(p),axis=0).ravel())
    m.attributes.new(DECALAGE,'FLOAT_VECTOR','POINT')
    m.update()
    return dict(nom=o.name,sommet=rings[-1][0],faces=len(m.polygons))

def metal(nom,col,brillance,rugosite):
    m=bpy.data.materials.new('Montée • '+nom)
    m.use_nodes=True
    m.diffuse_color=(*col,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=brillance
    bs.inputs['Roughness'].default_value=rugosite
    return m

def pente(center,ax,ay):
    # Relever le plan des pavés. Conserver le profil même dans les joints.
    q=np.linspace(-.225,.225,51)
    xy=center+q[:,None,None]*ax+q[None,:,None]*ay
    xy=xy.reshape(-1,2)
    z=np.zeros(len(xy))
    creux=0
    for nom in (RUE+'002',RUE+'005','Pavés et marches • réseau public'):
        m=bpy.data.objects[nom].data
        xyz=carreau(m)
        if nom.startswith(RUE):
            # Reprendre le lit sur les deux rives de la rue. Une même translation
            # verticale au même xy conserve l’épaisseur des blocs. Un glacis de
            # 7 cm rejoint la chaussée autour du cadre.
            voisin=np.flatnonzero((np.abs(xyz[:,:2]-center)<.49).all(axis=1))
            d=np.max(abs((xyz[voisin,:2]-center)@np.array([ax,ay]).T),axis=1)
            d=np.clip((.311-d)/.07,0.,1.)
            xyz[voisin,2]-=.0065*d
            creux+=int((d>0).sum())
            m.vertices.foreach_set('co',xyz.ravel())
            m.update()
        ids=lire('vertex_index',m.loops)
        ls=lire('loop_start',m.polygons)
        lt=lire('loop_total',m.polygons)
        idx=np.maximum.reduceat((np.abs(xyz[:,:2]-center)<.68).all(axis=1)[ids],ls)
        if not idx.any():continue
        faces=[ids[a:a+n]for a,n in zip(ls[idx],lt[idx])]
        keep=np.unique(np.concatenate(faces))
        bvh=BVHTree.FromPolygons(xyz[keep].tolist(),[np.searchsorted(keep,f).tolist() for f in faces])
        for i,(x,y) in enumerate(xy):
            h=bvh.ray_cast((x,y,23.2),(0,0,-1),1.)[0]
            if h is not None:z[i]=max(z[i],h.z)
    assert z.min()>22.4
    A=np.c_[xy-center,np.ones(len(xy))]
    a=np.linalg.lstsq(A,z,rcond=None)[0]
    # Les fentes sont borgnes pour ne pas percer le sol de marche.
    ecart=z-A@a
    a[2]+=ecart.max()+.00115
    assert np.linalg.norm(a[:2])<.16
    return a,float(np.median(A@a-z)),creux

def grille(coll):
    x=np.array([.951,.309])
    y=x[::-1]*[-1,1]
    center=np.array([101.446,27.687])
    p,e,creux=pente(center,x,y)
    g=Pierres()

    def plaque(x0,x1,y0,y1,z0,z1,chanfrein,indice):
        rings=[]
        for delta,z in [(0,z0),(0,z1-chanfrein),(chanfrein,z1)]:
            delta+=.00018
            u,v=x0+delta,x1-delta
            a,b=y0+delta,y1-delta
            pts=np.array([[u,a],[v,a],[v,b],[u,b]])
            xy=pts@np.array([x,y])
            rings.append(np.c_[xy+center,xy@p[:2]+p[2]+z])
        g.volume(rings,indice)

    plaque(-.224,.224,-.224,.224,-.031,0,.0017,0)
    for a,b in ((-.224,-.195),(.195,.224)):
        plaque(-.224,.224,a,b,-.0015,.0068,.0019,1)
        plaque(a,b,-.195,.195,-.0015,.0068,.0019,1)
    for u in np.arange(-4,5)*.039:
        plaque(u-.009,u+.009,-.195,.195,-.001,.006,.0014,2)
    for a,b in zip(np.arange(-.195,.17,.039)+.009,np.arange(-.156,.20,.039)-.009):
        plaque(a,b,-.010,.010,-.001,.0058,.0012,1)
    # Nervures d’extrémité, affleurant les deux joues du cadre.
    for a,b in ((-.195,-.186),(.186,.195)):
        plaque(a,b,-.195,.195,-.001,.006,.0013,2)
    ma=[metal('ombre du collecteur',(.006,.007,.006),.06,.92),
        metal('cadre en fonte grisée',(.094,.086,.078),.57,.68),
        metal('fonte polie du caniveau',(.138,.127,.115),.64,.49)]
    o=g.objet('Montée • grille du haut de la Grande Rue',coll,ma)
    o['Source']='Panoramax t120, thosam, 14 juillet 2024, CC BY-SA 4.0. Position et largeur interprétées.'
    return dict(nom=o.name,centre=[*center,p[2]+.0068],dessus_sur_lit_mediane_m=e+.0068,points_repris=creux,
                largeur_m=.448,faces=len(o.data.polygons))

def appliquer():
    if ZONE in bpy.data.collections:raise ValueError('Raccord déjà présent')
    coll=bpy.data.collections.new(ZONE)
    bpy.context.scene.collection.children.link(coll)
    escalier=shader(True)
    pierres=shader(False)
    marches=coffrage(bpy.data.objects[MARCHES].data,escalier)
    liste=[PAVES+str(i)for i in range(3,12)]+[RUE+'002',RUE+'005']
    compte={}
    for k in liste:
        m=bpy.data.objects[k].data
        nb,nf=patiner_rue(m,pierres)
        compte[k]=dict(blocs=nb,faces=nf)
    jonction=retour(coll,escalier)
    egout=grille(coll)
    bpy.context.view_layer.update()
    return dict(marches=marches,retour=jonction,grille=egout,paves=compte,
                blocs_paves=sum(p['blocs'] for p in compte.values()))
