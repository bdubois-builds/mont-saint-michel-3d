"""Raccorder les granits et la végétation du soubassement occidental."""
import bpy
import numpy as np

RELEVE='Tribunes et bâtiments monastiques'
ARCS='Terrasse ouest • claveaux et retours des arcades étagées'
MUR='Terrasse ouest • joints du petit appareil 1'
SOUCHE='Granite, ardoise et jardins   ·   04'
EXISTANT='Granit du soubassement occidental'
ACCORD='Terrasse ouest • raccord des vestiges'
VERSION='msm_accord_terrasse'


def _masque(ob):
    """Restreindre la reprise à la copie locale du relevé DC-04 et à ses abords."""
    m=ob.data
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    mat=np.array(ob.matrix_world)
    x,y,z=(p@mat[:3,:3].T+mat[:3,3]).T
    def attr(n):
        q=np.empty(len(x),'f')
        m.attributes[n].data.foreach_get('value',q)
        return q
    ancien=attr(EXISTANT)
    gaultier=attr('Granit du Saut-Gaultier')
    # Les plans du parement et des vestiges ne sont pas parallèles.
    e=y+27.32+.265*(x+46.5)
    bas=np.minimum.reduce([(z-62.66)*1.7,(70.58-z)*.87,(e+3.2)*.94,(2.09-e)*.97])
    e=y+25.5+.11*(x+44.)
    etage=np.minimum.reduce([(z-68.1)*.97,(78.84-z)*1.2,(e+4.0)*.8,(2.91-e)*1.2])
    bande=np.clip(np.minimum.reduce([(x+57.2)*.65,(-35.45-x)*.54,np.maximum(bas,etage)]),0,1)
    def fondu(t):
        return t*t*(3-2*t)
    masque=np.maximum(ancien,fondu(bande)).astype('f4')
    assert not np.any(masque*gaultier)
    r=np.empty(len(m.loops),'i4')
    m.loops.foreach_get('vertex_index',r)
    s=np.empty(len(m.polygons),'i4')
    m.polygons.foreach_get('loop_start',s)
    ids=np.empty(len(s),'i4')
    m.polygons.foreach_get('material_index',ids)
    local=m.materials.find(MUR)
    initial=m.materials.find(SOUCHE)
    assert local>=0 and initial>=0
    ajout=(np.maximum.reduceat(masque[r],s)>0)&(ids==initial)
    assert not np.any(np.maximum.reduceat(gaultier[r],s)[ajout])
    ids[ajout]=local
    m.polygons.foreach_set('material_index',ids)
    m.attributes.new(ACCORD,'FLOAT','POINT').data.foreach_set('value',masque)
    m.update()
    return dict(faces_raccordees=int(ajout.sum()),faces_locales=int((ids==local).sum()),
                sommets_communs_gaultier=int(np.sum(gaultier*masque>0)))


def _noeuds(m):
    nt=m.node_tree
    def chercher(n):
        return next(nd for nd in nt.nodes if nd.label==n)
    def creer(type_,nom,x,y):
        node=nt.nodes.new('ShaderNode'+type_)
        node.label=nom
        node.location=(x,y)
        return node
    return chercher,creer,nt.links.new


def _mur(m):
    chercher,creer,lien=_noeuds(m)
    def math(op,nom,a,b,x,y):
        n=creer('Math',nom,x,y)
        n.operation=op
        lien(a,n.inputs[0])
        if isinstance(b,float):
            n.inputs[1].default_value=b
        else:
            lien(b,n.inputs[1])
        return n.outputs[0]
    def plage(nom,a,b,c,d,e,x,y):
        n=creer('MapRange',nom,x,y)
        n.interpolation_type='SMOOTHSTEP'
        n.clamp=True
        lien(a,n.inputs[0])
        for i,k in enumerate((b,c,d,e),1):
            n.inputs[i].default_value=k
        return n.outputs[0]
    rep=chercher('Appareil de 2,30 m')
    pierre=chercher('Moellons et mortier')
    relief=chercher('Joints des moellons')
    couleur=chercher('Granit et relevé')
    # Déformation continue de la projection, surtout selon les lits.
    # Aucune superposition de deux échelles concurrentes de joints.
    pos=chercher('Repère métrique').outputs['Position']
    n=creer('TexNoise','Écart des lits dans la maçonnerie',-1590,-1170)
    n.inputs['Scale'].default_value=.56
    n.inputs['Detail'].default_value=2.1
    n.inputs['Roughness'].default_value=.52
    lien(pos,n.inputs[0])
    deformer=creer('VectorMath','Irrégularité des rangs',-1330,-1170)
    deformer.operation='MULTIPLY'
    deformer.inputs[1].default_value=(.24,.24,.046)
    lien(n.outputs['Color'],deformer.inputs[0])
    decaler=creer('VectorMath','Projection sans rupture',-1080,-1170)
    decaler.operation='ADD'
    lien(rep.outputs[0],decaler.inputs[0])
    lien(deformer.outputs[0],decaler.inputs[1])
    lien(decaler.outputs[0],pierre.inputs[0])
    # Lumière du relevé en espace linéaire. Conserver la lecture des baies
    # sombres et la transition vers les touffes verdâtres au pied des murs.
    photo=next(a for a in m.node_tree.nodes if a.type=='TEX_IMAGE' and a.image.name=='DC-04.jpg')
    lum=creer('RGBToBW','Valeurs du relevé',-1740,-1590)
    lien(photo.outputs[0],lum.inputs[0])
    clair=plage('Dégager le fond des jours',lum.outputs[0],.044,.115,0.,1.,-1510,-1590)
    rgb=creer('SeparateColor','Couleurs de la végétation',-1740,-1810)
    lien(photo.outputs[0],rgb.inputs[0])
    ecart=math('SUBTRACT','Part du vert',rgb.outputs[1],rgb.outputs[0],-1510,-1870)
    mineral=plage('Bord des touffes',ecart,.003,.022,1.,0.,-1280,-1870)
    zone=creer('Attribute','Portée du raccord',-1510,-2160)
    zone.attribute_name=ACCORD
    supplement=math('MULTIPLY','Vestiges et bords',clair,zone.outputs['Fac'],-1240,-1540)
    supplement=math('MULTIPLY','Patine conservée',supplement,.88,-1020,-1540)
    ancien=chercher('Emprise de la reprise').outputs['Fac']
    fusion=math('MAXIMUM','Reprendre le nu existant',ancien,supplement,-815,-1540)
    masque=math('MULTIPLY','Maçonnerie hors herbe',fusion,mineral,-600,-1540)
    fac=chercher('Préserver la patine du relevé')
    fac.inputs[1].default_value=.465
    lien(masque,fac.inputs[0])
    relief.inputs['Distance'].default_value=.029
    # Un seul grain fin modulant le relevé, y compris aux transitions.
    # Il conserve la teinte des touffes et des embrasures sans y créer de joints.
    grain=creer('TexNoise','Grain des pierres et de la mousse',-1520,-2440)
    lien(pos,grain.inputs[0])
    grain.inputs['Scale'].default_value=10.3
    grain.inputs['Detail'].default_value=3.5
    grain.inputs['Roughness'].default_value=.72
    ton=plage('Lumière diffuse locale',grain.outputs[0],.27,.73,.73,1.21,-1240,-2370)
    nuance=creer('MixRGB','Grain sur la couleur du relevé',-970,-2300)
    nuance.blend_type='MULTIPLY'
    lien(zone.outputs['Fac'],nuance.inputs[0])
    lien(couleur.inputs[1].links[0].from_socket,nuance.inputs[1])
    lien(ton,nuance.inputs[2])
    lien(nuance.outputs[0],couleur.inputs[1])
    return dict(moellons_max=.465,relief=.029)


def _pierres(m,joint):
    chercher,creer,lien=_noeuds(m)
    # Corriger la dominante ocre et la suraccentuation des arêtes.
    chercher('Lichen ocre').inputs[4].default_value=.115
    chercher('Ocres').inputs[2].default_value=(.30,.238,.155,1.)
    chercher('Nuances de la pierre exposée').inputs[0].default_value=.79 if joint else .40
    nt=m.node_tree
    normal=next(n for n in nt.nodes if n.type=='NORMAL_MAP')
    normal.inputs['Strength'].default_value=.56
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.location.x+=510
    for n in nt.nodes:
        if n.type=='OUTPUT_MATERIAL':
            n.location.x+=650
    gris=creer('HueSaturation','Gris chaud de la terrasse',-128,-243)
    gris.inputs['Saturation'].default_value=.66
    gris.inputs['Value'].default_value=1. if joint else 1.12
    lien(bs.inputs['Base Color'].links[0].from_socket,gris.inputs['Color'])
    lien(gris.outputs[0],bs.inputs['Base Color'])


def appliquer():
    sc=bpy.context.scene
    support=sc.objects[RELEVE]
    mat=support.data.materials[MUR]
    if mat.get(VERSION):
        return {'etat':'déjà appliqué'}
    pierres=list(sc.objects[ARCS].data.materials)
    assert [a.name for a in pierres]==['Terrasse ouest • granit des claveaux','Terrasse ouest • lit des joints']
    bilan=_masque(support)
    bilan.update(_mur(mat))
    for j,pierre in enumerate(pierres):
        _pierres(pierre,j==1)
    for m in [mat,*pierres]:
        assert all(l.is_valid for l in m.node_tree.links)
    mat[VERSION]=1
    bilan['materiaux']=[m.name for m in [mat,*pierres]]
    return bilan
