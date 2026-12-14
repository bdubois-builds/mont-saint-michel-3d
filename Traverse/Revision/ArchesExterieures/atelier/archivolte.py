"""Transept nord, profil de la triple archivolte vue depuis le jardin."""
from math import atan2, sin, cos, pi
from random import Random
import bmesh
import bpy
from mathutils import Vector

SOURCE = 'Transept nord • remplage, boudins et descentes'
NOM = 'Cloître • triple archivolte du bras nord'
BRAS = 'Bras nord • quatre lancettes et trois oculi'
A = atan2(.102,.994)+.162
C,S = cos(A),sin(A)
AXE = -6.549997
# Rayon en plan, surhaussement additionnel à la clef, portée en profondeur,
# nombre de claveaux, demi-largeur du profil (repère de la nef en mètres).
RANGS = ((3.802,.188,20.139,45,.072),
         (3.973,.149,20.201,48,.074),
         (4.141,.115,20.264,53,.076))


def monde(x,y,z):
    return (C*(x+13.43)-S*(y-29.4)-14, S*(x+13.43)+C*(y-29.4)+26.96,z)


def couleur(source,nom,rvb):
    mat = source.copy()
    mat.name = 'Archivolte • '+nom
    a = mat.node_tree
    bs = next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
    c = bs.inputs['Base Color']
    mult = a.nodes.new('ShaderNodeVectorMath')
    mult.label = 'Nuance du bloc'
    mult.operation = 'MULTIPLY'
    mult.location = bs.location+Vector((-320,340))
    a.links.new(c.links[0].from_socket,mult.inputs[0])
    mult.inputs[1].default_value = rvb
    a.links.new(mult.outputs[0],c)
    return mat


def retirer(source,mats):
    """Seuls les deux anciens tores et leurs fûts sont remplacés."""
    bm = bmesh.new()
    bm.from_mesh(source.data)
    vus, enlev = set(), []
    n = {44:0,22:0}
    bagues = 0
    for depart in bm.verts:
        if depart in vus:
            continue
        lot = {depart}
        pile = [depart]
        while pile:
            p = pile.pop()
            for e in p.link_edges:
                q = e.other_vert(p)
                if q not in lot:
                    lot.add(q)
                    pile.append(q)
        vus.update(lot)
        # Profils à onze points de transept.Remplage.rouleaux. Les bagues
        # des oculi, les lancettes et les conduites ont une autre section.
        if len(lot) in n:
            n[len(lot)] += 1
            enlev.extend(lot)
        elif len(lot)==30 and min(v.co.z for v in lot)>93.45:
            # Souligner la chaîne de claveaux des trois anneaux conservés.
            teinte = (0,1,0,2,1,0,1)[bagues%7]
            for f in {f for v in lot for f in v.link_faces}:
                f.material_index = len(source.data.materials)+teinte
            bagues += 1
    if n!={44:101,22:60} or bagues!=60:
        bm.free()
        raise ValueError('Le profil du bras nord a changé')
    bmesh.ops.delete(bm,geom=enlev,context='VERTS')
    for m in mats[:3]:
        source.data.materials.append(m)
    bm.to_mesh(source.data)
    bm.free()
    source.data.update()
    return sum(n.values()),bagues


def ecoincons(bras,fond,nuance):
    """Assises très fines entre les sept baies, en projection locale XZ."""
    me = bras.data
    ancien = me.materials.find(fond.name)
    fs = [f for f in me.polygons if f.material_index==ancien and
          f.normal.y>.995 and all(me.vertices[i].co.y<19.955 for i in f.vertices)]
    if len(fs)!=212:
        raise ValueError('Parement des oculi non reconnu')
    m = nuance.copy()
    m.name = 'Archivolte • lits autour des oculi'
    a = m.node_tree
    bs = next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind,x,y):
        n = a.nodes.new('ShaderNode'+kind)
        n.location = bs.location+Vector((x,y))
        return n
    co = node('TexCoord',-1540,-1100)
    sep = node('SeparateXYZ',-1300,-1100)
    a.links.new(co.outputs['Object'],sep.inputs[0])
    proj = node('CombineXYZ',-1080,-1100)
    for j,k in enumerate(('X','Z')):
        a.links.new(sep.outputs[k],proj.inputs[j])
    tex = node('TexBrick',-845,-1100)
    tex.label = 'Lits du remplage'
    a.links.new(proj.outputs[0],tex.inputs['Vector'])
    for nom,val in {'Scale':1.,'Mortar Size':.007,'Mortar Smooth':.72,
                    'Brick Width':.64,'Row Height':.308,
                    'Color1':(.75,.76,.79,1.),'Color2':(1.25,1.18,1.13,1.),
                    'Mortar':(.51,.52,.55,1.)}.items():
        tex.inputs[nom].default_value = val
    teinte = node('MixRGB',-315,-840)
    teinte.blend_type = 'MULTIPLY'
    teinte.inputs[0].default_value = .87
    a.links.new(bs.inputs['Base Color'].links[0].from_socket,teinte.inputs[1])
    a.links.new(tex.outputs['Color'],teinte.inputs[2])
    a.links.new(teinte.outputs[0],bs.inputs['Base Color'])
    creux = node('Bump',-315,-1110)
    creux.invert = True
    creux.inputs['Strength'].default_value = .55
    creux.inputs['Distance'].default_value = .006
    a.links.new(bs.inputs['Normal'].links[0].from_socket,creux.inputs['Normal'])
    a.links.new(tex.outputs['Fac'],creux.inputs['Height'])
    a.links.new(creux.outputs[0],bs.inputs['Normal'])
    me.materials.append(m)
    for f in fs:
        f.material_index = len(me.materials)-1
    me.update()
    return len(fs)


class Ordres:
    def __init__(self):
        self.verts,self.faces,self.indices = [],[],[]
        self.rng = Random(33030)
        self.pierres = 0

    def bloc(self,sections,mat):
        # Les extrémités fermées de chaque solide sont perpendiculaires
        # au tracé de pose. L'ordre des sections change sur la jambe ouest.
        p,q,r = [Vector(v) for v in sections[0][:3]]
        inv = (q-p).cross(r-p).dot(Vector(sections[1][0])-p)<0.
        n = len(sections[0])
        def face(ids):
            self.faces.append(ids[::-1] if inv else ids)
            self.indices.append(mat)
        for i,sect in enumerate(sections):
            a = len(self.verts)
            self.verts.extend(monde(*v) for v in sect)
            if i==0:
                face(list(range(a,a+n))[::-1])
            else:
                for k in range(n):
                    b,c = a+k,a+(k+1)%n
                    face([b-n,c-n,c,b])
        face(list(range(a,a+n)))
        if mat!=3:
            self.pierres += 1

    def ton(self):
        return self.rng.choice([0,0,0,1,1,2])

    @staticmethod
    def profil(w,y,plat=False):
        # Dos engagé, filet latéral et boudin dégagé sur sa gorge.
        if plat:
            return [(-w,19.84),(w,19.84),(w,y),(-w,y)]
        p = [(-w,19.84),(w,19.84),(w,y-.023),(.86*w,y-.013)]
        p += [(.86*w*cos(i*pi/10),y+.925*w*sin(i*pi/10)) for i in range(11)]
        p += [(-.86*w,y-.013),(-w,y-.023)]
        return p

    def arc(self,r,h,y,n,w):
        # Le sommet reste tangent au contour supérieur du grand oculus,
        # sans modifier les naissances ou les rampants du comble.
        def section(a,Y):
            s,c = sin(a),cos(a)
            z = 92+(r+.233)*s+h*s**6
            return [(AXE+(r+u)*c,v,z+u*s) for u,v in self.profil(w,Y)]

        for i in range(n):
            a,b = pi*i/n,pi*(i+1)/n
            # Le lit sombre reste en retrait sous les deux extrémités
            # chanfreinées. Sa saillie suit le profil du tore.
            self.bloc([section(a-.0003,y-.028),section((a+b)/2,y-.028),
                       section(b+.0003,y-.028)],3)
            retrait = self.rng.uniform(-.0025,.003)
            coupes = [(a+.0013,-.006),(a+.0029,0.),((a+b)*.5,0.),
                      (b-.0029,0.),(b-.0013,-.006)]
            self.bloc([section(t,y+retrait+dy) for t,dy in coupes],self.ton())

    def support(self,r,h,y,n,w):
        for sens in (-1,1):
            def section(z,ratio=1.,dy=0.,plat=False):
                return [(AXE+sens*r+x,v,z) for x,v in self.profil(ratio*w,y+dy,plat)]
            def pierre(profil,mat=0,plat=False):
                self.bloc([section(z,k,d,plat) for z,k,d in profil],mat)
            # Plinthe, tore de pied, fût et astragale.
            pierre([(87.108,1.09,.071),(87.314,1.09,.071)],2,True)
            pierre([(87.31,1.08,.046),(87.347,1.1,.046),(87.395,1.,.0)],0)
            z0,z1 = 87.391,91.728
            self.bloc([section(z0,1.,-.025),section(z1,1.,-.025)],3)
            for i in range(12):
                a = z0+i*(z1-z0)/12
                b = z0+(i+1)*(z1-z0)/12
                pierre([(a+.005,1.,-.005),(a+.012,1.,0.),
                        (b-.012,1.,0.),(b-.005,1.,-.005)],self.ton())
            pierre([(91.724,1.,0.),(91.747,1.1,.019),(91.771,1.1,.019),
                    (91.783,.93,.003)],1)
            # La corbeille s'évase sous le tailloir et reçoit le sommier.
            pierre([(91.779,.93,.002),(91.838,.98,.015),
                    (91.908,1.11,.056),(91.931,1.11,.056)],0)
            pierre([(91.926,1.04,.094),(91.953,1.12,.137),
                    (91.995,1.12,.137),(92.009,1.06,.115)],1,True)


def appliquer():
    sc = bpy.context.scene
    if sc.objects.get(NOM):
        return {}
    source = sc.objects[SOURCE]
    fond = source.data.materials[1]
    mats = [couleur(fond,nom,rvb) for nom,rvb in [
        ('granit blond',(1.37,1.41,1.5)),('granit clair',(1.72,1.77,1.89)),
        ('granit patiné',(.91,.94,1.08)),('lit de pose',(.40,.42,.48))]]
    g = Ordres()
    for rang in RANGS:
        g.arc(*rang)
        g.support(*rang)
    me = bpy.data.meshes.new(NOM)
    me.from_pydata(g.verts,[],g.faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index',g.indices)
    if me.validate():
        raise ValueError('Maille invalide')
    me.update()
    uv = me.uv_layers.new(name='Taille en mètres')
    for f in me.polygons:
        u = f.normal.cross(Vector((0,0,1)))
        u = u.normalized() if u.length>.001 else Vector((C,S,0))
        v = u.cross(f.normal)
        for i in f.loop_indices:
            p = me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv = p.dot(u),p.dot(v)
    me.update()
    anciens,anneaux = retirer(source,mats)
    app = ecoincons(sc.objects[BRAS],fond,mats[0])
    ob = bpy.data.objects.new(NOM,me)
    source.users_collection[0].objects.link(ob)
    return dict(objet=NOM,anciens_composants=anciens,claveaux=sum(k[3] for k in RANGS),
                pierres=g.pierres,chapiteaux=6,claveaux_oculi_repatines=anneaux,
                faces_entre_baies=app,
                sommets=len(me.vertices),faces=len(me.polygons))
