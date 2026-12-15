"""Ferrures des deux bras du transept. Toutes les distances sont en mètres."""
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import convex_hull_2d
from collections import Counter

NORD='Bras nord • quatre lancettes et trois oculi'
SUD='Bras sud • baies en plein cintre et oculus'
OUEST='Bras sud • baie occidentale'
PREFIXE='Verrières • '
MASQUE='Verrières • anciens fers'
NOMS={NORD:'nord',SUD:'sud',OUEST:'orgue'}


def contour(faces,maillage):
    points=[maillage.vertices[j].co for f in faces for j in f.vertices]
    niveau=sum(p.y for p in points)/len(points)
    assert max(abs(p.y-niveau)for p in points)<.0001
    profil=[Vector((p.x,p.z))for p in points]
    hull=[profil[j]for j in convex_hull_2d(profil)]
    return niveau,hull


def coupe(profil,a,b,d):
    """Coupe du polygone de vitrage avec la droite a x + b z = d."""
    points=[]
    for p,q in zip(profil,profil[1:]+profil[:1]):
        e=a*p.x+b*p.y-d
        f=a*q.x+b*q.y-d
        if abs(e)<1.e-6:points.append(p.copy())
        if e*f<0:points.append(p.lerp(q,e/(e-f)))
    if len(points)<2:return
    points.sort(key=lambda p:p.x*b-p.y*a)
    if (points[0]-points[-1]).length>.024:
        return points[0],points[-1]


class Reseau:
    def __init__(self):
        self.v=[];self.f=[];self.familles=Counter()

    def fer(self,p,q,y,largeur,profondeur,nom,depasse=0.):
        """Profil à pans coupés. Les deux extrémités s'engagent dans la feuillure."""
        a,b=Vector((p.x,y,p.y)),Vector((q.x,y,q.y))
        t=(b-a).normalized()
        r=Vector((t.z,0,-t.x))*largeur*.5
        s=Vector((0,profondeur*.5,0))
        i=len(self.v)
        profil=[(-.75,-1),(.75,-1),(1,-.7),(1,.7),(.75,1),(-.75,1),(-1,.7),(-1,-.7)]
        for centre in (a-depasse*t,b+depasse*t):
            for u,v in profil:self.v.append(centre+u*r+v*s)
        for j in range(8):
            k=(j+1)%8
            self.f.append((i+j,i+k,i+8+k,i+8+j))
        self.f.append(tuple(range(i+7,i-1,-1)))
        self.f.append(tuple(range(i+8,i+16)))
        self.familles[nom]+=1

    def objet(self,source,nom,mat,plomb=False):
        m=bpy.data.meshes.new(nom)
        m.from_pydata(self.v,[],self.f)
        assert not m.validate(verbose=False)
        m.update()
        bm=bmesh.new()
        bm.from_mesh(m)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(f.calc_area()>1.e-10 for f in bm.faces)
        assert bm.calc_volume(signed=True)>0
        bm.free()
        m.materials.append(mat)
        o=bpy.data.objects.new(nom,m)
        source.users_collection[0].objects.link(o)
        o.parent=source
        if plomb:
            # Le calcul des ombres de la verrière utilise déjà le masque
            # de plomb du verre. Ne pas le doubler sur les chemins diffus.
            o.visible_shadow=o.visible_diffuse=o.visible_transmission=False
        return dict(nom=nom,faces=len(m.polygons),pieces=dict(self.familles))


def porter(obj,mat,gris):
    mesh=obj.data
    anciens=mesh.materials.find('Fers et plombs')
    assert anciens>=0
    verre=next(i for i,m in enumerate(mesh.materials) if m and m.name.startswith('Verre soufflé • grisaille romane'))
    vitres=[f for f in mesh.polygons if f.material_index==verre]
    groupes=[vitres] if obj.name==OUEST else [[f] for f in vitres]
    assert len(vitres)=={NORD:7,SUD:3,OUEST:2}[obj.name]
    # Le maillage ouest est coupé à l'altitude de la retombée d'un arc.
    # Reprendre l'enveloppe des deux fragments avant de poser les traverses.
    barres=[f for f in mesh.polygons if f.material_index==anciens]
    assert len(barres)=={NORD:372,SUD:180,OUEST:69}[obj.name]
    ids=set(i for p in barres for i in p.vertices)
    assert not any(i in ids for f in mesh.polygons if f.material_index!=anciens for i in f.vertices)
    vg=obj.vertex_groups.new(name=MASQUE)
    vg.add(sorted(ids),1.,'REPLACE')
    mod=obj.modifiers.new(MASQUE,'MASK')
    mod.vertex_group=vg.name;mod.invert_vertex_group=True
    acier,plomb=Reseau(),Reseau()
    note=[]
    for groupe in groupes:
        y,c=contour(groupe,mesh)
        a=min(p.x for p in c);b=max(p.x for p in c)
        u=min(p.y for p in c);v=max(p.y for p in c)
        x=(a+b)/2
        if obj.name==NORD:
            if v-u>5:
                nx,nz=(1 if abs(x)>1.5 else 2),8
                z=[u+6.025*i/9.34 for i in range(1,nz+1)]
            else:
                nx=nz=2 if abs(x)<.1 else 1
                z=[u+(v-u)*i/(nz+1)for i in range(1,nz+1)]
        else:
            nx,nz=(5,3) if v-u<2.6 else (2,4)
            z=[u+(v-u)*i/(nz+1)for i in range(1,nz+1)]
        large=1. if v-u>2.6 else .81
        montants=[a+(b-a)*j/(nx+1)for j in range(1,nx+1)]
        for pos in montants:
            p,q=coupe(c,1,0,pos)
            acier.fer(p,q,y-.006,.031*large,.047,'montants',.008)
        for h in z:
            p,q=coupe(c,0,1,h)
            acier.fer(p,q,y+.005,.038*large,.049,'traverses',.007)
            # Les brides ne doivent pas dépasser sur le verre au-dessus de l'ogive.
            for m in montants:
                f,g=coupe(c,1,0,m)
                if min(f.y,g.y)+.048<h<max(f.y,g.y)-.048:
                    for sens in (-1,1):
                        acier.fer(Vector((m,h-.037)),Vector((m,h+.037)),y+.031*sens,.049,.014,'brides')
        # Le réseau existant dans le shader est en espace objet avec un
        # seuil de largeur 0,048. Le cœur du plomb tombe à mi-largeur.
        for pente in (-.84,.84):
            ds=[(p.x+pente*p.y)*7.65 for p in c]
            for k in range(math.floor(min(ds)),math.ceil(max(ds))+1):
                hit=coupe(c,1,pente,(k+.024)/7.65)
                if not hit:continue
                plomb.fer(*hit,y,.0057,.0046 if pente>0 else .004,'cames',.001)
        for p,q in zip(c,c[1:]+c[:1]):
            if (p-q).length>.001:acier.fer(p,q,y,.029,.036,'rives',.003)
        note.append(dict(centre_x=round(x,4),altitude_locale=[round(u,4),round(v,4)],
                         montants=nx,traverses=nz,polygones=[f.index for f in groupe]))
    return dict(baies=note,anciennes_faces_masquees=len(barres),
                armature=acier.objet(obj,PREFIXE+'barlotières '+NOMS[obj.name],mat),
                sertissage=plomb.objet(obj,PREFIXE+'plombs '+NOMS[obj.name],gris,True))


def metal(nom,couleur,metal,grain):
    m=bpy.data.materials.new(nom)
    m.use_nodes=True
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*couleur,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=grain
    m.diffuse_color=(*couleur,1)
    return m


def appliquer():
    if bpy.data.objects.get(PREFIXE+'barlotières nord'):return {'déjà posé':True}
    fer=metal('Transept • fer noirci',(.032,.024,.021),.67,.5)
    gris=metal('Transept • étain et plomb patinés',(.056,.052,.047),.46,.54)
    return {k:porter(bpy.data.objects[k],fer,gris)for k in NOMS}
