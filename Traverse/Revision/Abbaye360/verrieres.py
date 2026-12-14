"""Diffusion de la grisaille et reflets extérieurs. Conserver les rayons d'éclairage."""
from math import sin, cos
import bpy
from espace import ANG,nef
MARQUE='msm_verrieres_360'

def node(a,typ,nom,x,y):
    n=a.nodes.new('NodeGroupOutput' if typ=='GroupOutput' else 'ShaderNode'+typ)
    n.label=nom
    n.location=x,y
    return n

def branche(a,prise,masque,shader,nom):
    x,y=prise.node.location
    n=node(a,'MixShader',nom,x,y)
    prise.node.location.x+=245
    ancien=prise.links[0].from_socket
    for i,v in enumerate((masque,ancien,shader)):
        a.links.new(v,n.inputs[i])
    a.links.new(n.outputs[0],prise)
    return n

def reflet(a,masque,entree):
    x,y=entree.node.location
    b=node(a,'BsdfPrincipled','Contre-jour • reflet extérieur',x-285,y-445)
    b.inputs['Base Color'].default_value=(.021,.037,.056,1.)
    b.inputs['Specular IOR Level'].default_value=.16
    b.inputs['Roughness'].default_value=.36
    b.inputs['Metallic'].default_value=.19
    return branche(a,entree,masque,b.outputs[0],'Face extérieure')

def normale(a,axe,x,y):
    g=node(a,'NewGeometry','Face vue',x-490,y)
    d=node(a,'VectorMath','Orientation',x-260,y)
    d.operation='DOT_PRODUCT'
    a.links.new(g.outputs['True Normal'],d.inputs[0])
    d.inputs[1].default_value=axe
    test=node(a,'Math','Face tournée vers le dehors',x,y)
    test.operation='GREATER_THAN'
    a.links.new(d.outputs['Value'],test.inputs[0])
    test.inputs[1].default_value=.05
    return test.outputs[0]

def emission(a,couleur,flux,x,y):
    l=node(a,'Emission','Jour diffus à travers les carreaux',x,y)
    if isinstance(couleur,tuple):
        l.inputs[0].default_value=couleur
    else:
        a.links.new(couleur,l.inputs[0])
    if isinstance(flux,float):
        l.inputs[1].default_value=flux
    else:
        a.links.new(flux,l.inputs[1])
    return l

def optique(a):
    out=next(n for n in a.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    x,y=out.location
    p=node(a,'LightPath','Vision et réflexion',x-660,y+600)
    v=node(a,'Math','Caméra ou reflet',x-396,y+600)
    v.operation='MAXIMUM'
    for i,k in enumerate(('Is Camera Ray','Is Glossy Ray')):
        a.links.new(p.outputs[k],v.inputs[i])
    return out.inputs['Surface'],v.outputs[0]

def romans():
    # Pour chaque orientation, un matériau partagé entre les travées d'un même mur.
    base=bpy.data.materials['Verre soufflé • grisaille et filets de plomb']
    variantes={}
    compte={}
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or base.name not in ob.data.materials:continue
        if ob.name.startswith(('Bas-côté • fenêtres','Tripartition •')):
            # Positions mesurées des deux files, la normale du vitrage varie suivant le maillage.
            milieu=nef(0.,0.)
            # Certains objets ont pour origine le centre de la nef. Utiliser le verre dans tous les cas.
            k=ob.data.materials.find(base.name)
            f=next((p for p in ob.data.polygons if p.material_index==k),None)
            if f is None:continue
            v=ob.matrix_world@f.center
            nord=-(v.x-milieu[0])*sin(ANG)+(v.y-milieu[1])*cos(ANG)
            cote='nord' if nord>0 else 'sud'
        elif ob.name.startswith(('Bras nord • quatre','Bras sud • baies en')):
            cote='nord' if ob.name.startswith('Bras nord') else 'sud'
        elif ob.name.startswith(('Bras sud • baie occidentale','Portail de la façade occidentale')):
            cote='ouest'
        else:continue
        if cote not in variantes:
            m=base.copy()
            m.name='Verre soufflé • grisaille romane • '+cote
            a=m.node_tree
            out,vision=optique(a)
            x,y=out.node.location
            # Losanges conservés en coordonnées objet. La forme carrée des ferrures reste géométrique.
            traits=a.nodes['Math.010']
            for entree in traits.inputs[:2]:
                test=entree.links[0].from_node
                test.inputs[1].default_value=.048
            l=emission(a,(.84,.907,1.,1.),a.nodes['Math.015'].outputs[0],x-205,y-240)
            k=branche(a,out,vision,l.outputs[0],'Grisaille diffusante')
            ang={'sud':ANG-1.570796326795,'nord':ANG+1.570796326795,'ouest':ANG+3.14159265359}[cote]
            externe=normale(a,(cos(ang),sin(ang),0.),x-560,y-1000)
            reflet(a,externe,k.inputs[2])
            k.location.y-=75
            variantes[cote]=m
        ob.data.materials[ob.data.materials.find(base.name)]=variantes[cote]
        compte[cote]=compte.get(cote,0)+1
    return compte

def choeur():
    # L'ancienne émission forte, réservée au transport indirect, éclairait uniformément les petits vitraux.
    a=bpy.data.materials['Verre en losange • reflets ambrés et bleutés'].node_tree
    out,vision=optique(a)
    x,y=out.node.location
    facteur=next(n for n in a.nodes if n.type=='MATH' and n.label=='Face vue depuis la baie')
    verre=next(n for n in a.nodes if n.label=='Reflet de la grisaille')
    # Nuance par losange. Éviter de noyer le plomb sous les hautes lumières.
    l=emission(a,a.nodes['Color Ramp'].outputs[0],2.75,x-385,y-400)
    jour=branche(a,out,vision,l.outputs[0],'Lisibilité des losanges')
    branche(a,jour.inputs[2],facteur.outputs[0],verre.outputs[0],'Reflet et lumière')
    return {'emission_directe':2.75}

def refectoire(nord):
    o=bpy.context.scene.objects['Mur nord • réfectoire' if nord else 'Mur sud et chaire • réfectoire']
    nom='Grisaille et verre clair • verrières'
    k=o.data.materials.find(nom)
    assert k>=0
    m=o.data.materials[k].copy()
    m.name='Réfectoire • grisaille côté baie' if nord else 'Réfectoire • grisaille côté chevet'
    a=m.node_tree
    out,vision=optique(a)
    x,y=out.node.location
    sens=1 if nord else -1
    ext=normale(a,(-sens*sin(ANG-.162),sens*cos(ANG-.162),0),x-455,y-700)
    p=node(a,'Math','Observateur côté mer' if nord else 'Observateur côté chevet',x-210,y+391)
    p.operation='MULTIPLY'
    a.links.new(ext,p.inputs[0])
    a.links.new(vision,p.inputs[1])
    reflet(a,p.outputs[0],out)
    o.data.materials[k]=m
    return m.name

def appliquer():
    s=bpy.context.scene
    if s.get(MARQUE):return {}
    b=dict(nef=romans(),choeur=choeur(),refectoire=[refectoire(True),refectoire(False)],exterieurs=limites())
    s[MARQUE]=True
    return b

def limites():
    """Distinguer l'intérieur de la nef et une vue proche du chevet à partir des emprises locales."""
    groupe=bpy.data.node_groups.new('Église • emprise et volumes','ShaderNodeTree')
    groupe.interface.new_socket(name='Extérieur',in_out='OUTPUT',socket_type='NodeSocketFloat')
    cam=node(groupe,'VectorTransform','Origine de la caméra',-2020,300)
    cam.vector_type='POINT'
    cam.convert_from='CAMERA'
    cam.convert_to='WORLD'
    def vec(op,v,w,x,y):
        n=node(groupe,'VectorMath',op,x,y)
        n.operation=op
        groupe.links.new(v,n.inputs[0])
        if w is not None:n.inputs[1].default_value=w
        return n.outputs['Value' if op in {'LENGTH','DOT_PRODUCT'} else 'Vector']
    def mini(u,v,x,y):
        n=node(groupe,'Math','Union des volumes',x,y)
        n.operation='MINIMUM'
        for i,a in enumerate([u,v]):groupe.links.new(a,n.inputs[i])
        return n.outputs[0]
    delta=vec('SUBTRACT',cam.outputs[0],nef(0,0),-1790,300)
    axes=[(cos(ANG),sin(ANG),0.),(-sin(ANG),cos(ANG),0.),(0.,0.,1.)]
    rep=node(groupe,'CombineXYZ','Repère de la nef',-1360,180)
    for i,axe in enumerate(axes):
        groupe.links.new(vec('DOT_PRODUCT',delta,axe,-1560,484-230*i),rep.inputs[i])
    def ecart(centre,portee,y):
        pos=vec('SUBTRACT',rep.outputs[0],centre,-1150,y)
        d=vec('ABSOLUTE',pos,None,-950,y)
        d=vec('SUBTRACT',d,portee,-740,y)
        d=vec('MAXIMUM',d,(0.,0.,0.),-510,y)
        return vec('LENGTH',d,None,-280,y)
    volumes=[((-23.3,0.,9.2),(13.1,10.25,10.)),
             ((-6.35,0.,9.7),(5.95,20.1,11.5)),
             ((12.8,0.,4.6),(14.18,13.95,5.9)),
             ((6.4,0.,16.5),(8.25,6.68,10.))]
    a,b,c,d=[ecart(*v,660-i*310) for i,v in enumerate(volumes)]
    marge=mini(mini(a,b,-60,540),mini(c,d,-60,-80),143,280)
    seuil=node(groupe,'MapRange','Transition au-delà des murs',350,280)
    seuil.interpolation_type='SMOOTHSTEP'
    seuil.inputs[1].default_value=.12
    seuil.inputs[2].default_value=1.65
    groupe.links.new(marge,seuil.inputs[0])
    groupe.links.new(seuil.outputs[0],node(groupe,'GroupOutput','',590,300).inputs[0])
    resultat=[]
    for m in bpy.data.materials:
        if not m.name.endswith(' • revers') or not m.use_nodes:continue
        a=m.node_tree
        par={n.label:n for n in a.nodes}
        porte=par.get('Vue extérieure directe')
        if porte is None:continue
        facteur=par['Observateur extérieur']
        g=node(a,'Group','Volumes de référence de l’église',*facteur.location)
        g.node_tree=groupe
        a.links.new(g.outputs[0],porte.inputs[0])
        for nom in ('Observateur extérieur','Emprise de l’église','Observateur'):
            a.nodes.remove(par[nom])
        resultat.append(m.name)
    assert len(resultat)==9
    return resultat
