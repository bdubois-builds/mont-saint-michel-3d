"""Raccord des trois baies à la façade, jours vitrés du nord et normales du cloître."""
import bpy
import bmesh
from math import atan2, sin, cos, pi
from mathutils import Vector as V

OUEST='Les trois baies • banquettes, embrasures et pierres de taille'
NORD='Contre-mur nord • banquettes, embrasures et pierres de taille'
FACADE='Merveille ouest • Chevaliers et arcades sur la mer'
TABLEAUX='Cloître • tableaux des trois baies'
PLOMBS='Cloître • châssis et plombs des jours du nord'
MARQUE='msm_cloitre_360'
Z=V((0.,0.,1.))


class Ouvrage:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.mat=[]

    def profil(self,sections,indice=0,fermer=False):
        anneaux=[]
        for section in sections:
            anneaux.append(list(range(len(self.v),len(self.v)+len(section))))
            self.v.extend(section)
        if fermer:
            anneaux.append(anneaux[0])
        else:
            self.f.extend([anneaux[0][::-1],anneaux[-1]])
        for a,b in zip(anneaux,anneaux[1:]):
            for i in range(len(a)):
                self.f.append((a[i-1],a[i],b[i],b[i-1]))
        self.mat.extend([indice]*(len(self.f)-len(self.mat)))

    def creer(self,base,nom,matieres):
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.v,[],self.f)
        for m in matieres:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mat)
        bm=bmesh.new()
        try:
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            assert min(f.calc_area() for f in bm.faces)>1.e-10
            bm.to_mesh(me)
        finally:
            bm.free()
        me.update()
        ob=bpy.data.objects.new(nom,me)
        base.users_collection[0].objects.link(ob)
        ob.parent=base
        ob[MARQUE]=True
        return len(me.polygons)


def _vitres(base):
    return [f for f in base.data.polygons
            if base.material_slots[f.material_index].name.startswith('Vitrage de protection')]


def _contour(r,h,z,b):
    """Arc à deux centres de pignons.arc et enveloppe.arch, du jambage nord au sud."""
    d=(h*h-r*r)/(2*r)
    a=atan2(h,d)/48
    demi=[((r+d)*cos(i*a)-d,z+(r+d)*sin(i*a)) for i in range(49)]
    return [(r,b),*demi,*[(-x,y) for x,y in demi[-2::-1]],(-r,b)]


def _ouest(base):
    vitres=sorted(_vitres(base),key=lambda p:p.center.y)
    if len(vitres)!=3:
        return 0
    m=Ouvrage()
    for j,f in enumerate(vitres):
        central=j==1
        t=Z.cross(f.normal).normalized()
        origine=f.center-Z*f.center.z
        # Les deux parements suivent des axes distincts. Recouvrement de 1 cm
        # aux extrémités, logé en retrait dans chaque maçonnerie.
        a=_contour(.9045,1.30,1.655,.020) if central else _contour(.710,.715,1.944,.528)
        b=_contour(.796,1.078,1.873,.010) if central else _contour(.790,.827,1.999,.528)
        sections=[]
        for (x,z),(u,v) in zip(a,b):
            pt=origine+t*x+Z*z-f.normal*.194
            q=V((-13.654,.675+2.361334*(j-1)+u,v))
            # Épaisseur des joues, du seuil et des voussures.
            da=(x*t+(z-1.43)*Z).normalized()
            db=V((0.,u,v-1.43)).normalized()
            sections.append([pt+.004*da,q+.004*db,q+.086*db,pt+.086*da])
        m.profil(sections,fermer=True)
    granit=base.material_slots['Granit roux • lumière des embrasures'].material.copy()
    granit.name='Cloître • granit des embrasures occidentales'
    return m.creer(base,TABLEAUX,[granit])


def _matiere(nom,couleur,brut,metal=0.):
    m=bpy.data.materials.new('Cloître • '+nom)
    m.use_nodes=True
    m.diffuse_color=(*couleur,1.)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=brut
    p.inputs['Metallic'].default_value=metal
    return m,p


def _nord(base):
    vitres=_vitres(base)
    if len(vitres)!=8 or any(len(p.vertices)!=4 for p in vitres):
        return 0
    vitre,p=_matiere('jours du nord • verre dépoli',(.45,.54,.59),.54)
    p.inputs['Emission Color'].default_value=(.72,.83,1.,1.)
    p.inputs['Emission Strength'].default_value=1.28
    bois,_=_matiere('cadre des jours du nord',(.082,.038,.022),.54)
    plomb,_=_matiere('réseau des jours du nord',(.054,.049,.043),.57,.58)
    m=Ouvrage()
    me=base.data
    me.materials.append(vitre)
    for f in vitres:
        # Le scan de la façade traverse le plan actuel du verre. Le châssis
        # occupe les premiers centimètres du tableau, sans déplacer le mur.
        n=f.normal.copy()
        t=Z.cross(n).normalized()
        c=f.center+n*.398
        for i in f.vertices:
            me.vertices[i].co+=n*.398
        f.material_index=len(me.materials)-1
        def barre(a,b,r,d,idx):
            s,e=[c+t*x+Z*z for x,z in (a,b)]
            u=n.cross(e-s).normalized()*r
            m.profil([[pt+u*x+n*(.001+d*y) for x,y in
                       [(-1,0),(1,0),(1,1),(-1,1)]] for pt in (s,e)],idx)
        for k in (-1,1):
            barre((k*.096,-.505),(k*.096,.505),.015,.024,0)
            barre((-.081,k*.475),(.081,k*.475),.030,.024,0)
            barre((k*.070,-.446),(k*.070,.446),.0028,.005,1)
        for i in range(7):
            z=(i-3)*.126
            # Quadrillage et médaillons des verres visibles sur la vue 001.
            for h in range(16):
                def point(j):
                    return (.062*cos(j*pi/8),z+.062*sin(j*pi/8))
                barre(point(h),point(h+1),.00185,.004,1)
            barre((-.081,z),(.081,z),.0018,.005,1)
            barre((-.070,z-.063),(.070,z+.063),.0016,.003,1)
            barre((-.070,z+.063),(.070,z-.063),.0016,.003,1)
        barre((0,-.445),(0,.445),.00175,.004,1)
    me.update()
    return m.creer(base,PLOMBS,[bois,plomb])


def _normales(me):
    # Retourner seulement les îlots fermés dont le volume orienté est négatif.
    # La découpe ouverte de la porte méridionale ne fait pas partie du contrôle.
    bm=bmesh.new()
    retourner=[]
    try:
        bm.from_mesh(me)
        for f in bm.faces:
            if f.tag:
                continue
            f.tag=True
            ilot=[f]
            for p in ilot:
                for e in p.edges:
                    for q in e.link_faces:
                        if not q.tag:
                            q.tag=True
                            ilot.append(q)
            if len(ilot) not in (11,282) or any(not e.is_manifold for p in ilot for e in p.edges):
                continue
            centre=f.verts[0].co
            volume=0.
            for p in ilot:
                v=[a.co-centre for a in p.verts]
                volume+=sum(v[0].dot(v[j].cross(v[j+1])) for j in range(1,len(v)-1))
            if volume<0.:
                retourner.extend(p.index for p in ilot)
    finally:
        bm.free()
    for i in retourner:
        me.polygons[i].flip()
    if retourner:
        me.update()
    return len(retourner)


def appliquer():
    s=bpy.context.scene
    if s.get(MARQUE):
        return {}
    d=s.objects
    bilan={}
    if OUEST in d and FACADE in d and TABLEAUX not in d:
        bilan['faces tableaux']=_ouest(d[OUEST])
    if NORD in d and PLOMBS not in d:
        bilan['faces châssis']=_nord(d[NORD])
    for me in {o.data for o in d if o.type=='MESH' and
               o.name.startswith(('Frise • fleuron','Réfectoire • banquettes'))}:
        n=_normales(me)
        if n:
            bilan[me.name]=n
    if bilan:
        s[MARQUE]=True
    return bilan
