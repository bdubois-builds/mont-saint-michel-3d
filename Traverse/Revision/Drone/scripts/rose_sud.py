"""Ouverture de l’oculus et des deux baies romanes du pignon méridional."""
from math import pi, cos, sin, atan2
import bpy
import numpy as np
from portail import Mur, ORIGINE, ROT

TOIT = 'Bras du transept • couvertures, balustrades et pignons'
BRAS = 'Bras sud • baies en plein cintre et oculus'
NOM = 'Reprise • oculus et fenêtres du transept sud'
MARQUE = 'Transept sud • réservation des trois verres'
X, Z = -6.55, 93.602


def coords(o):
    p = np.empty((len(o.data.vertices),3),np.float32)
    o.data.vertices.foreach_get('co',p.ravel())
    mat = np.asarray(o.matrix_world)
    return (p@mat[:3,:3].T + mat[:3,3]-ORIGINE)@ROT


def reserver(o, masque):
    """Retirer seulement les faces recouvertes par le nouveau parement."""
    a = o.data.attributes.new(MARQUE,'BOOLEAN','FACE')
    a.data.foreach_set('value',np.ascontiguousarray(masque))
    o.data.update()
    g = bpy.data.node_groups.new(MARQUE,'GeometryNodeTree')
    for sens in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Géométrie', in_out=sens, socket_type='NodeSocketGeometry')
    entree = g.nodes.new('NodeGroupInput')
    entree.location = (-450,100)
    sel = g.nodes.new('GeometryNodeInputNamedAttribute')
    sel.location = (-450,-120)
    sel.data_type = 'BOOLEAN'
    sel.inputs['Name'].default_value = a.name
    retrait = g.nodes.new('GeometryNodeDeleteGeometry')
    retrait.domain = 'FACE'
    retrait.location = (-180,80)
    sortie = g.nodes.new('NodeGroupOutput')
    sortie.location = (110,80)
    g.links.new(entree.outputs[0],retrait.inputs['Geometry'])
    g.links.new(sel.outputs['Attribute'],retrait.inputs['Selection'])
    g.links.new(retrait.outputs[0],sortie.inputs[0])
    o.modifiers.new(MARQUE,'NODES').node_group = g


def couronne(m):
    # Restitution des trois éléments du pignon, du sommet du tableau aux rampants.
    profil = [(-8.74,96.417),(-6.726,98.521),(-6.311,98.955),(-4.709,97.284)]
    for (a,h),(b,k) in zip(profil,profil[1:]):
        m.taille([(a,95.30),(b,95.30),(b,k),(a,h)],20.153,20.988,0)
    # Prolonger les rayons du cercle jusqu'aux quatre côtés du trumeau.
    angles = [i*pi/48 for i in range(96)]
    angles += [atan2(z-Z,x-X)%(2*pi) for x in (-8.74,-4.709) for z in (91.96,95.30)]
    angles.sort()
    def point(a,r):
        return X+r*cos(a),Z+r*sin(a)
    def bord(a):
        u,v = cos(a),sin(a)
        l = ((-4.709 if u>0 else -8.74)-X)/u if abs(u)>1e-8 else 9
        h = ((95.30 if v>0 else 91.96)-Z)/v if abs(v)>1e-8 else 9
        return point(a,min(l,h))
    for a,b in zip(angles,angles[1:]+[2*pi]):
        m.taille([point(a,1.221),point(b,1.221),bord(b),bord(a)],20.082,20.985,0)
    for i in range(32):
        a,b = i*pi/16, (i+1)*pi/16
        for r,R,d,e,k in [(1.201,1.275,20.076,21.026,3),
                           (1.248,1.495,20.71,21.137,2),
                           (1.486,1.544,20.901,21.081,1)]:
            m.taille([point(a+.001,r),point(b-.001,r),point(b-.001,R),point(a+.001,R)],d,e,k)


def baies(m):
    for x,u,v in ((-8.68,-10.61,X),(-4.42,X,-2.43)):
        z = 90.100
        m.bloc(u,v,85.97,87.432,20.075,21.017,0)
        m.bloc(u,v,85.924,86.443,20.071,21.19,2)
        m.bloc(u,v,86.395,86.511,20.20,21.246,2)
        for s,bord in ((-1,u),(1,v)):
            l,h = sorted((x+s*.841,bord))
            m.bloc(l,h,87.432,z,20.081,21.017,0)
            arc = [(x+s*.841*cos(i*pi/48),z+.841*sin(i*pi/48)) for i in range(25)]
            m.taille(arc+[(x,z+.927),(bord,z+.927),(bord,z)],20.081,21.017,0)
            l,h = sorted((x+s*.819,x+s*1.024))
            for i in range(9):
                a,b = 87.432+(z-87.432)*i/9,87.432+(z-87.432)*(i+1)/9
                m.bloc(l,h,a+.002,b-.002,20.079,21.131,2)
        m.bloc(u,v,z+.927,91.96,20.082,21.017,0)
        a,b = max(u,-8.74),min(v,-4.709)
        m.bloc(u if x<X else b,a if x<X else v,91.96,92.22,20.085,21.013,0)
        m.bloc(x-1.068,x+1.068,87.304,87.432,20.09,21.159,2)
        for i in range(19):
            a,b = (i+.012)*pi/19,(i+.988)*pi/19
            m.taille([(x+r*cos(t),z+r*sin(t)) for r,t in ((.819,a),(.819,b),(1.024,b),(1.024,a))],
                     20.075,21.131,2)
    # Les reprises rejoignent les contreforts latéraux sous deux glacis.
    for a,b in ((-11.296,-10.096),(-2.864,-1.701)):
        m.bloc(a,b,85.946,91.347,20.063,21.892,0)
        m.bloc(a-.022,b+.022,91.346,91.446,20.45,21.945,2)
        m.bloc(a,b,91.446,92.202,20.09,lambda z:21.912-1.18*(z-91.446),2)
    for i in range(14):
        z = 86.371+i*.338
        m.bloc(X-.632,X+.632,z,z+.338,20.731,21.732,0)
    m.bloc(X-.652,X+.652,91.102,91.93,20.774,lambda z:21.807-.891*(z-91.102),2)


def appliquer():
    scene = bpy.context.scene
    if scene.objects.get(NOM):
        return {}
    toit,bras,scan = [scene.objects[n] for n in (TOIT,BRAS,'Abbatiale')]
    # Seuls les trois blocs sous les chaperons sont concernés. Les faces
    # de chaque bloc sont contiguës dans la maçonnerie du fichier source.
    p = coords(toit)
    masque = np.zeros(len(toit.data.polygons),bool)
    for f in toit.data.polygons:
        v = p[list(f.vertices)]
        if (len(v)==4 and abs(v[:,2].min()-92.18)<.001 and v[:,2].max()>96 and
            v[:,1].max()<-20.93 and v[:,1].min()>-20.99 and
            v[:,0].min()>-8.73 and v[:,0].max()<-4.72 and np.ptp(v[:,0])>.3):
            # Dans chaque bloc, le revers précède le nu extérieur.
            arriere = p[list(toit.data.polygons[f.index-1].vertices)]
            if abs(arriere[:,1].mean()-v[:,1].mean()-.83)>.002:
                raise ValueError('Revers du pignon sud non identifié')
            masque[f.index-1:f.index+5] = True
    if masque.sum()!=18:
        raise ValueError('Profil du pignon sud différent du relevé')
    c = np.empty((len(scan.data.polygons),3),np.float32)
    scan.data.polygons.foreach_get('center',c.ravel())
    w = np.asarray(scan.matrix_world)
    x,y,z = ((c@w[:3,:3].T+w[:3,3]-ORIGINE)@ROT).T
    retrait = (x>-11.074)&(x<-2.28)&(y>-22.12)&(y<-19.76)&(z>86.20)&(z<95.2)
    if not 10<retrait.sum()<5000:
        raise ValueError('Vérifier le relevé avant de retirer les faces')
    m = Mur()
    couronne(m)
    baies(m)
    pierre = toit.data.materials[0]
    clef = scene.objects['Balustrade du chemin de ronde'].data.materials
    bilan = m.construire(NOM,bras,(pierre,clef[1],clef[0],pierre))
    reserver(toit,masque)
    reserver(scan,retrait)
    bilan.update(pignon=int(masque.sum()),relevé=int(retrait.sum()))
    return bilan
