"""Deux vantaux du parvis pour le vol. D'après Traverse/References/Portail.jpg.
Les teintes et les profondeurs des moulures sont des estimations visuelles.
La menuiserie centrale et les peintures de la maquette restent intactes.
"""
from math import atan2, pi
import bpy
from mathutils import Matrix, Vector


def peinture(modele, nom, facteur):
    # La peinture du portail emploie la position réelle de la surface.
    # Les deux échelles de bruit et le relief restent continus dans les cadres.
    m = modele.copy()
    m.name = 'Parvis • vert grisé • ' + nom
    base = (.182, .246, .212)
    m.diffuse_color = (*[x * facteur for x in base], 1.)
    nt = m.node_tree
    rampe = next(n for n in nt.nodes if n.type=='VALTORGB').color_ramp
    for stop, coefficient in zip(rampe.elements, (.61, 1., 1.26)):
        stop.color = (*[x * coefficient * facteur for x in base], 1.)
    bs = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = .58
    for n in nt.nodes:
        if n.type=='BUMP' and n.inputs['Distance'].default_value>.01:
            n.inputs['Distance'].default_value=.007
    return m


def panneaux(mats):
    pts, faces, ids = [], [], []
    def face(q, teinte):
        faces.append(q)
        ids.append(teinte)
    def rectangle(z0,z1,largeur,profondeur):
        i=len(pts)
        pts.extend([(x,profondeur,z) for x,z in
                    ((-largeur,z0),(largeur,z0),(largeur,z1),(-largeur,z1))])
        return list(range(i,i+4))
    def entre(outer, inner, teinte):
        for j in range(4):
            k=(j+1)%4
            face((outer[j],outer[k],inner[k],inner[j]),teinte)
    # Deux panneaux. La traverse est légèrement sous la mi-hauteur.
    # Dans le repère du battant, la vue depuis la terrasse arrive de -Y.
    for z0,z1 in [(0.,.944),(.947,2.265)]:
        previous=rectangle(z0,z1,.478,.031)
        face(previous[::-1],1)
        for retrait, relief, teinte in [
            (0.,.022,1),(.012,.026,1),(.019,.036,0),(.061,.036,0),
            (.072,.046,2),(.082,.046,2),(.093,.035,0),(.098,.025,1),
            (.101,.009,1),(.111,.009,1),(.134,.019,0),(.143,.022,0)
        ]:
            ring=rectangle(z0+retrait,z1-retrait,.478-retrait,-relief)
            entre(previous,ring,teinte)
            previous=ring
        face(previous,0)
    me=bpy.data.meshes.new('Parvis • deux panneaux à doucine')
    me.from_pydata(pts,[],faces)
    for m in mats:me.materials.append(m)
    for p,i in zip(me.polygons,ids):p.material_index=i
    me.update()
    return me


def corriger(s):
    source=s.objects['Portail ouest • chêne et bleu de Prusse']
    modele=source.data.materials['Bleu ardoise • peinture à l’huile']
    repere=Matrix.Translation((-28.026,-8.314,0)) @ Matrix.Rotation(atan2(.102,.994)+.162,4,'Z')
    me=None
    poses=[]
    for cote in ('nord','sud'):
        o=s.objects['Vantaux   ·   façade occidentale, porte latérale '+cote]
        if o.get('vol_panneaux'):continue
        local=repere.inverted() @ o.matrix_world
        centre=local @ (sum((Vector(b) for b in o.bound_box),Vector())/8)
        assert .15<centre.x<.34 and 6.8<abs(centre.y)<7.2
        if me is None:
            me=panneaux([peinture(modele,n,k) for n,k in
                         [('panneau',1.),('feuillure',.46),('baguette',1.13)]])
        o.data=me
        origine=Vector((centre.x-.019,centre.y,80.05))
        o.matrix_world=repere @ Matrix.Translation(origine) @ Matrix.Rotation(-pi/2,4,'Z')
        bevel=o.modifiers.new('Portes • lumière sur les moulures','BEVEL')
        bevel.width=.0015
        bevel.segments=2
        bevel.limit_method='ANGLE'
        bevel.use_clamp_overlap=True
        o['vol_panneaux']=True
        poses.append(o.name)
    return poses
