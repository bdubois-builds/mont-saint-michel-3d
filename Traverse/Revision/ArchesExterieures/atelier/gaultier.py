"""Reprise de l'arc rampant et des arcs brisés au-dessus du plan incliné."""
from math import sin,cos,acos,pi
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh

SUPPORT='Tribunes et bâtiments monastiques'
NOM='Saut-Gaultier • arc rampant et deux arcs brisés'
MASQUE='Granit du Saut-Gaultier'
Z=Vector((0.,0.,1.))
def nu(x,d,z):
    return Vector((x,-30.045+.055*(x+15)-d,z))

def parement(ob):
    """Limiter les moellons au nu, épargner la végétation et les vides du relevé."""
    m=ob.data
    p=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',p.ravel())
    mat=np.array(ob.matrix_world)
    x,y,z=(p@mat[:3,:3].T+mat[:3,3]).T
    e=y+30.045-.055*(x+15)
    q=np.minimum.reduce([(x+24.9)*.72,(-7.46-x)*1.35,(z-68)*.32,
                         (81.24-z)*2,(e+1.12)*2.5,(1.13-e)*3])
    q=np.clip(q,0,1).astype('f4')
    # La végétation reconstruit une partie du bas du contrefort oriental.
    q*=np.clip((z-70.1-.58*(x+14.0))*.75,0,1)
    attr=m.attributes.new(MASQUE,'FLOAT','POINT')
    attr.data.foreach_set('value',q)
    r=np.empty(len(m.loops),'i4')
    m.loops.foreach_get('vertex_index',r)
    start=np.empty(len(m.polygons),'i4')
    m.polygons.foreach_get('loop_start',start)
    mask=np.maximum.reduceat(q[r],start)>0
    ids=np.empty(len(m.polygons),'i4')
    m.polygons.foreach_get('material_index',ids)
    compte={}
    for j in np.unique(ids[mask]):
        base=m.materials[j]
        if not base.name.startswith('Granite, ardoise et jardins'):continue
        filt=mask&(ids==j)
        alt=base.copy()
        alt.name='Saut-Gaultier • joints du petit appareil '+str(j)
        nt=alt.node_tree
        lien=nt.links.new
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        u,v=bs.location
        bs.location.x+=670
        def node(k,nom,a,b):
            n=nt.nodes.new('ShaderNode'+k)
            n.label=nom
            n.location=(u+a,v+b)
            return n
        pt=node('NewGeometry','Repère métrique',-950,-925)
        axe=node('VectorRotate','Alignement du parement',-755,-925)
        axe.rotation_type='Z_AXIS'
        axe.inputs['Angle'].default_value=-.05494
        lien(pt.outputs['Position'],axe.inputs[0])
        rep=node('VectorMath','Appareil de 2,30 m',-522,-925)
        rep.operation='SCALE'
        rep.inputs[3].default_value=1/2.30
        lien(axe.outputs[0],rep.inputs[0])
        im=node('TexImage','Moellons et mortier',-305,-925)
        im.image=bpy.data.images['granit_couleur.jpg']
        im.projection='BOX'
        im.projection_blend=.24
        lien(rep.outputs[0],im.inputs[0])
        att=node('Attribute','Emprise de la reprise',-298,-670)
        att.attribute_name=MASQUE
        fac=node('Math','Préserver la patine du relevé',24,-586)
        fac.operation='MULTIPLY'
        fac.inputs[1].default_value=.63
        lien(att.outputs['Fac'],fac.inputs[0])
        teinte=node('MixRGB','Granit et relevé',323,9)
        lien(fac.outputs[0],teinte.inputs[0])
        lien(bs.inputs['Base Color'].links[0].from_socket,teinte.inputs[1])
        lien(im.outputs[0],teinte.inputs[2])
        lien(teinte.outputs[0],bs.inputs['Base Color'])
        rel=node('Bump','Joints des moellons',317,-405)
        rel.inputs['Distance'].default_value=.042
        rel.invert=True
        lien(fac.outputs[0],rel.inputs['Strength'])
        lien(bs.inputs['Normal'].links[0].from_socket,rel.inputs['Normal'])
        lien(im.outputs[0],rel.inputs['Height'])
        lien(rel.outputs[0],bs.inputs['Normal'])
        assert all(l.is_valid for l in nt.links)
        ids[filt]=len(m.materials)
        m.materials.append(alt)
        compte[alt.name]=int(filt.sum())
    assert compte
    m.polygons.foreach_set('material_index',ids)
    m.update()
    return compte

class Front:
    def __init__(self):
        self.v,self.f,self.indices=[],[],[]
        self.r=Random(75188)
        self.nb=0

    def bloc(self,coupes):
        a=len(self.v)
        n=len(coupes[0])
        self.nb+=1
        k=self.r.choices([0,1,2],weights=[7,3,1])[0]
        for coupe in coupes:self.v.extend(coupe)
        self.f.append(list(range(a,a+n))[::-1])
        for _ in coupes[1:]:
            for j in range(n):
                l=a+j
                h=a+(j+1)%n
                self.f.append((l,h,h+n,l+n))
            a+=n
        self.f.append(list(range(a,a+n)))
        self.indices.extend([k]*(2+n*(len(coupes)-1)))

    def branche(self,xc,zc,r,sens,limite,n,depart=0,clef=False):
        # Coupe verticale commune au sommet, joint radial sur les reins.
        def fin(a):return acos(sens*(limite-xc)/a)
        b=fin(r)
        for j in range(n):
            d=self.r.uniform(.092,.123)
            rangs=[]
            for u,retrait in ((0,.016),(.046,0),(.5,0),(.954,0),(1,.016)):
                t=depart+(b-depart)*(j+u)/n+(.00125 if u==0 else -.00125 if u==1 else 0)
                profil=[]
                for dr,prof in ((-.060,-.23),(-.066,d-.067),(-.025,d-.012),
                                (-.003,d),(.267,d),(.293,d-.024),(.301,-.23)):
                    angle=t
                    if clef:angle+=(fin(r+dr)-b)*max(0,(j+u-n+3)/3)
                    profil.append(nu(xc+sens*(r+dr)*cos(angle),prof-retrait,zc+(r+dr)*sin(angle)))
                rangs.append(profil)
            self.bloc(rangs)

    def pile(self,x,d):
        def assise(z0,z1,w,top=0):
            coupes=[]
            jeu=self.r.uniform(-.006,.006)
            for h,c in ((z0+.004,.014),(z0+.022,0),(z1-.025,0),(z1-.004,.015)):
                a=w-c
                v=d+(74.5-min(h,74.5))*.079+jeu-c+top
                if h>74.82:v-=.29*(h-74.82)/.38
                profil=[(-a,.002),(-a,v-.059),(-a+.048,v),(a-.048,v),(a,v-.059),(a,.002)]
                coupes.append([nu(x+t,u,h)for t,u in profil])
            self.bloc(coupes)
        for l,h in ((69.5,71.49),(71.73,74.53)):
            n=round((h-l)/.336)
            for i in range(n):assise(l+i*(h-l)/n,l+(i+1)*(h-l)/n,.447)
        assise(71.49,71.73,.472,.065)
        assise(74.53,74.66,.464,.025)
        assise(74.66,74.82,.50,.069)
        assise(74.82,75.20,.445)
        return assise

    def construire(self):
        # Centre et rayon obtenus sur la rupture de profondeur du modèle tous les 5 cm.
        self.branche(-21.671,75.031,3.764,1,-22.653,22,.039)
        for axe,r,h,w in ((-14.746,3.592,75.22,2.333),(-9.226,3.65,75.23,2.316)):
            for sens in (-1,1):
                xc=axe-sens*(r-w)
                debut=acos((-7.765-xc)/r) if axe>-10 and sens==1 else 0
                self.branche(xc,h,r,sens,axe,14 if not debut else 5,debut,True)
        ouest=self.pile(-17.503,.448)
        est=self.pile(-11.976,.372)
        # L'angle bas de D027 révèle le dessous du parement à +69,5.
        # Prolonger les assises dans la pente, à fruit constant. Leur face
        # est absorbée par le relevé entre 66,3 et 67,1 m.
        for assise,nb in ((ouest,11),(est,9)):
            for j in range(nb):
                assise(69.5-.332*(j+1),69.5-.332*j,.447)


def appliquer():
    s=bpy.context.scene
    if NOM in s.objects:return dict(deja_applique=True)
    source=s.objects[SUPPORT]
    front=Front()
    front.construire()
    me=bpy.data.meshes.new(NOM)
    me.from_pydata(front.v,[],front.f)
    for nom in ('Volées • appuis patinés','Volées • granite appareillé des baies','Chevet • oxydes et lichen doré'):
        me.materials.append(bpy.data.materials[nom])
    me.polygons.foreach_set('material_index',front.indices)
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_contiguous for e in bm.edges)
    assert min(f.calc_area()for f in bm.faces)>1e-7
    bm.to_mesh(me)
    bm.free()
    me.update()
    uv=me.uv_layers.new(name='Gaultier • pierre de taille')
    for f in me.polygons:
        u=f.normal.cross(Z)
        u=u.normalized() if u.length>.0001 else Vector((1.,0.,0.))
        v=f.normal.cross(u)
        for j,i in zip(f.loop_indices,f.vertices):
            p=me.vertices[i].co
            uv.data[j].uv=(p.dot(u),p.dot(v))
    me.update()
    obj=bpy.data.objects.new(NOM,me)
    source.users_collection[0].objects.link(obj)
    bvh=BVHTree.FromPolygons(front.v,front.f)
    controle={}
    for label,x1,x2,z1,z2 in [('plan incliné',-19.62,-18.11,71.8,74.80),('jour étroit',-13.765,-13.50,74.28,75.1)]:
        points=[(x,z)for x in np.arange(x1,x2,.02)for z in np.arange(z1,z2,.02)]
        assert not any(bvh.ray_cast((x,-34,z),(0,1,0),6)[0]is not None for x,z in points)
        controle[label]=len(points)
    return dict(objet=NOM,blocs=front.nb,claveaux=[22,28,19],faces=len(me.polygons),
                sondes_libres=controle,texture=parement(source))
