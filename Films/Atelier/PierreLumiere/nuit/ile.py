"""Matériaux du Mont pour un axe de prise de vues depuis le nord de la baie."""
import lzma
import bpy
import numpy as np


def matiere(nom, rugosite, relief, echelle, metal=0, force=0):
    m=bpy.data.materials.new(nom)
    m.use_nodes=True
    g=m.node_tree
    g.nodes.clear()
    def n(typ,x,y,**kw):
        node=g.nodes.new('ShaderNode'+typ)
        node.location=(x,y)
        for cle,v in kw.items():node.inputs[cle].default_value=v
        return node
    l=g.links.new
    bs=n('BsdfPrincipled',450,50,Roughness=rugosite,Metallic=metal)
    out=n('OutputMaterial',800,50)
    l(bs.outputs[0],out.inputs[0])
    pig=n('Attribute',-760,470)
    pig.attribute_name='Pigments'
    geo=n('NewGeometry',-1120,160)
    def patine(f,y):
        b=n('TexNoise',-815,y,Scale=f,Detail=4.,Roughness=.69)
        l(geo.outputs['Position'],b.inputs['Vector'])
        return b.outputs['Fac']
    t=patine(echelle,170)
    grain=patine(echelle*7.8,-180)
    ramp=n('ValToRGB',-430,240)
    l(t,ramp.inputs[0])
    for el,position,c in zip(ramp.color_ramp.elements,(.31,.7),((.34,.29,.24,1),(1.38,1.47,1.56,1))):
        el.position=position
        el.color=c
    p=n('MixRGB',-35,310)
    p.blend_type='MULTIPLY'
    p.inputs[0].default_value=.77
    l(pig.outputs[0],p.inputs[1])
    l(ramp.outputs[0],p.inputs[2])
    l(p.outputs[0],bs.inputs[0])
    if relief:
        prev=None
        for i,f in enumerate((t,grain)):
            b=n('Bump',-410+i*245,-170,Strength=.65,Distance=relief/(1+i*5))
            l(f,b.inputs['Height'])
            if prev:l(prev,b.inputs['Normal'])
            prev=b.outputs[0]
        l(prev,bs.inputs['Normal'])
    if force:
        l(p.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=force
    return m


def feuillage(xyz, couleurs):
    """Petites touffes en relief à la surface du modèle de houppier V6.

    Les écailles sont attachées aux faces de la canopée. Une échelle
    légèrement supérieure à la feuille isolée évite de scintiller en plan large.
    """
    rng=np.random.default_rng(135237)
    points=xyz.astype('f')*.005
    surface=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    aire=np.linalg.norm(surface,axis=1)
    garder=(aire>.12)&(points[:,:,2].mean(1)>8)
    p=points[garder]
    n=len(p)
    normale=surface[garder]/aire[garder,None]
    milieu=p.mean(1)
    diam=np.clip(np.sqrt(aire[garder])*.29,.075,.39)*rng.uniform(.65,1.33,n)
    premier=(p[:,1]-p[:,0])
    premier/=np.linalg.norm(premier,axis=1)[:,None]
    second=np.cross(normale,premier)
    axe=rng.uniform(-np.pi,np.pi,(n,1))
    b=milieu+normale*(rng.uniform(.56,1.2,n)*diam)[:,None]
    sommet=b+rng.uniform(.018,.11,(n,1))*np.array([0,0,1])
    coins=[sommet]
    for i in range(4):
        a=axe+np.pi*.5*i
        v=premier*np.cos(a)+.79*second*np.sin(a)
        coins.append(milieu+v*diam[:,None]+rng.uniform(-.055,.055,(n,1))*normale)
    pts=np.stack(coins,axis=1).astype('f')
    faces=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,1]],dtype='i')
    ids=faces[None]+np.arange(n,dtype='i')[:,None,None]*5
    m=bpy.data.meshes.new('Lisières • bouquets')
    m.vertices.add(n*5)
    m.vertices.foreach_set('co',pts.ravel())
    m.loops.add(n*12)
    m.loops.foreach_set('vertex_index',ids.ravel())
    m.polygons.add(n*4)
    m.polygons.foreach_set('loop_start',np.arange(0,n*12,3,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(n*4,dtype='?'))
    m.update(calc_edges=True)
    c=np.ones((n,4),'f')
    teint=1+.18*np.sin(milieu[:,0]*.94+milieu[:,2]*.48)
    c[:,:3]=couleurs[garder]*(teint*rng.uniform(.78,1.89,n))[:,None]
    a=m.attributes.new('Pigments','FLOAT_COLOR','FACE')
    a.data.foreach_set('color',np.repeat(c,4,axis=0).ravel())
    m.materials.append(matiere('Feuilles • nervures',.73,.048,3.2))
    o=bpy.data.objects.new('Lisières • bouquets',m)
    bpy.context.collection.objects.link(o)
    return o


def construire(chemin, lisieres=True):
    with lzma.open(chemin) as f:
        q=np.frombuffer(f.read(),np.uint8).reshape(22,-1).T.copy()
    xyz=q[:,:18].view('<i2').reshape(-1,3,3)
    xyz[:,1:]+=xyz[:,:1]
    r,g,b=q[:,18:21].astype('f').T
    k=q[:,21]
    verre=(np.abs(g-r*66/54)<1.4)&(np.abs(b-r*73/54)<1.4)&(r>=50)&(r<58)&((k==2)|(k==5)|(k==7))
    cat=np.zeros(len(k),np.int32)
    cat[k==0]=1
    cat[(k==9)&(g>r)]=2
    cat[((k==9)&(g<=r))|((r>g*1.24)&(r<122)&(g<88))]=3
    cat[(k==6)|(k==3)|((b>r)&(b>g)&(k!=0))]=4
    cat[k==8]=5
    cat[verre]=6
    rgb=q[:,18:21].astype('f')/255
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    # Les triangles qui partagent un sommet appartiennent à une même baie.
    ids=np.flatnonzero(verre)
    racines=list(range(len(ids)))
    def source(i):
        while racines[i]!=i:
            racines[i]=racines[racines[i]]
            i=racines[i]
        return i
    liaison={}
    for i,triangle in enumerate(xyz[ids]):
        for v in triangle:
            j=liaison.setdefault(tuple(v),i)
            racines[source(i)]=source(j)
    cle=np.array([source(i) for i in range(len(ids))])
    rng=np.random.default_rng(71676)
    energie=rng.uniform(.38,1.6,len(ids))[cle]
    feu=rng.random(len(ids))[cle]
    froid=rng.random(len(ids))[cle]
    actif=feu<np.where(k[ids]==5,.71,.54)
    ids=ids[actif]
    t=froid[actif]
    cat[ids]=7
    rgb[ids]=np.column_stack((np.ones_like(t),.265+.22*t,.061+.115*t))*energie[actif,None]
    noms=[('Granite • façades',.76,.098,1.1),('Roche • grève',.71,.245,.57),
          ('Feuillages • nord',.85,.36,1.4),('Chêne • charpentes',.64,.067,2.),
          ('Ardoise et plomb',.39,.043,2.6,.23),('Archange',.31,.03,1.9,.75,.34),
          ('Verre • nuit',.18,0,1.,.4),('Verre • chandelles',.22,0,1.5,.18,5.2)]
    objects=[]
    for j,spec in enumerate(noms):
        selection=cat==j
        N=int(selection.sum())
        if not N:continue
        mesh=bpy.data.meshes.new(spec[0])
        pts=np.ascontiguousarray(xyz[selection].reshape(-1,3))
        uniq,inv=np.unique(pts.view('V6').ravel(),return_inverse=True)
        p=uniq.view('<i2').astype('f')*.005
        mesh.vertices.add(len(uniq))
        mesh.vertices.foreach_set('co',p)
        mesh.loops.add(N*3)
        mesh.loops.foreach_set('vertex_index',inv.ravel().astype('i'))
        mesh.polygons.add(N)
        mesh.polygons.foreach_set('loop_start',np.arange(0,N*3,3,dtype='i'))
        mesh.update(calc_edges=True)
        if j==2:
            mesh.polygons.foreach_set('use_smooth',np.ones(N,dtype='?'))
        c=np.ones((N,4),'f')
        c[:,:3]=rgb[selection]
        a=mesh.attributes.new('Pigments','FLOAT_COLOR','FACE')
        a.data.foreach_set('color',c.ravel())
        m=matiere(*spec)
        mesh.materials.append(m)
        m.diffuse_color=tuple(c.mean(0))
        o=bpy.data.objects.new(spec[0],mesh)
        bpy.context.collection.objects.link(o)
        objects.append(o)
        print(o.name,N,flush=True)
    if lisieres:
        objects.append(feuillage(xyz[cat==2],rgb[cat==2]))
    return objects
