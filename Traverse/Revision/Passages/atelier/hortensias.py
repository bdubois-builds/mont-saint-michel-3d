"""Jardin de la montée. Touffes interprétées d’après t128f et t129f.
Tiges et pétioles en volume. Feuilles, corolles et inflorescences sans carte alpha.
"""
import bpy,math,random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,sqrt

NOM='Montée • hortensias du jardin'
SOL='Versants et grève du Mont'
Z=V((0,0,1))
X=V((1,0,0))
RIVE=V((-.78761,-.61617,0)).normalized()
O=V((80.09427,54.14782,0))
PAS=V((-.82756,1.0578,0))
COURONNE=[31.58,31.69,31.83,32.02,32.28,32.54,32.82,33.12,33.37,33.64,33.84]
# Abscisse du massif, retrait, dépassement du mur, nombre de têtes en fleur.
MASSIFS=[(.83,.93,.26,1),(1.62,.82,.41,3),(2.48,1.02,.24,1),
         (3.87,.89,.32,2),(4.61,.93,.21,1),(5.64,.96,.28,2),
         (6.31,.89,.39,3),(6.96,1.01,.22,1),(8.29,.86,.19,1)]
PALETTE=[
 ('Rameau',(.072,.067,.019)),('Pétiole',(.086,.144,.023)),
 ('Limon',(.036,.086,.018)),('Sauge',(.067,.136,.038)),
 ('Fougère',(.107,.192,.041)),('Pousse',(.154,.269,.052)),
 ('Rose',(.548,.168,.217)),('Poudré',(.628,.305,.382)),
 ('Lilas',(.395,.193,.379)),('Mauve',(.481,.273,.424)),
 ('Cœur',(.453,.391,.193)),('Bouton',(.151,.158,.067))]

def direction(a):
    return V((cos(a),sin(a),0))

def matiere(nom,c):
    ma=bpy.data.materials.new('Jardin • hortensia • '+nom)
    ma.use_nodes=True
    ma.diffuse_color=(*c,1)
    t=ma.node_tree
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=ma.diffuse_color
    b.inputs['Roughness'].default_value=.59
    b.inputs['Specular IOR Level'].default_value=.31
    if nom in ('Limon','Sauge','Fougère','Pousse'):
        g=t.nodes.new('ShaderNodeNewGeometry')
        g.location=(-880,80)
        n=t.nodes.new('ShaderNodeTexNoise')
        n.location=(-660,80)
        n.inputs['Scale'].default_value=58.
        n.inputs['Detail'].default_value=2.5
        t.links.new(g.outputs['Position'],n.inputs[0])
        ramp=t.nodes.new('ShaderNodeValToRGB')
        ramp.location=(-424,90)
        for el,k in zip(ramp.color_ramp.elements,(.52,1.55)):
            el.color=(*(v*k for v in c),1.)
        t.links.new(n.outputs['Fac'],ramp.inputs[0])
        t.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
        bump=t.nodes.new('ShaderNodeBump')
        bump.location=(-359,-227)
        bump.inputs['Distance'].default_value=.00065
        bump.inputs['Strength'].default_value=.38
        t.links.new(n.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs[0],b.inputs['Normal'])
    return ma

class Jardin:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.i=[]
        self.r=random.Random(181327)
        self.feuilles=0
        self.tetes=0

    def face(self,f,i):
        self.f.append(tuple(f))
        self.i.append(i)

    def branche(self,pts,lo,hi,i):
        u=(pts[-1]-pts[0]).normalized()
        a=u.orthogonal().normalized()
        b=u.cross(a)
        k=len(self.v)
        self.face([k+3,k+2,k+1,k],i)
        for j,p in enumerate(pts):
            r=lo+(hi-lo)*j/(len(pts)-1)
            self.v.extend([p+r*a,p+r*b,p-r*a,p-r*b])
            if j:
                for h in range(4):
                    l,m=k+h,k+(h+1)%4
                    self.face((l,m,m+4,l+4),i)
                k+=4
        self.face(range(k,k+4),i)

    def feuille(self,p,a,t):
        r=self.r
        l=r.uniform(.109,.196)*(1-.17*t)
        w=r.uniform(.29,.385)*l
        d=direction(a)
        flanc=Z.cross(d)
        q=p+d*.026+Z*.012
        self.branche([p,q],.0021,.00142,1)
        h=r.uniform(-.26,.42)+.24*t
        vrille=r.uniform(-.38,.38)
        i=r.choice([2,2,3,3,4] if t<.72 else [2,3,3,4,4,5])
        j=len(self.v)
        # Limbe lancéolé. Une nervure centrale, deux bords ondulés et une pointe.
        self.v.append(q)
        for k in range(1,8):
            u=k/8.
            c=q+d*l*u+Z*l*(u*h+.146*sin(pi*u)-.205*u**3)
            demi=w*sin(pi*u)**.8*(1.22-.46*u)
            transversal=flanc+Z*(vrille*(2*u-1))
            self.v.extend((c-demi*transversal+Z*demi*r.uniform(.04,.27),c,
                           c+demi*transversal+Z*demi*r.uniform(.04,.27)))
            if k==1:
                self.face([j,j+1,j+2],i)
                self.face([j,j+2,j+3],i)
            else:
                b=j+1+3*(k-2)
                self.face([b,b+3,b+4,b+1],i)
                self.face([b+1,b+4,b+5,b+2],i)
        self.v.append(q+d*l+Z*l*(h-.205))
        self.face([j+19,j+22,j+20],i)
        self.face([j+20,j+22,j+21],i)
        self.feuilles+=1

    def boule(self,c,base):
        # Petites cymes en dôme. Les fleurons sont orientés radialement,
        # à quatre sépales légèrement concaves, avec un bouton central.
        r=self.r
        rayon=r.uniform(.065,.088)
        self.tetes+=1
        for k in range(48):
            a=k*2.39996+r.uniform(-.075,.075)
            z=.99-1.21*k/48
            n=direction(a)*sqrt(1-z*z)+Z*z
            p=c+rayon*r.uniform(.90,1.07)*n
            self.branche([c-Z*.015,p+n*.002],.0029,.0019,11)
            u=Z.cross(n).normalized()
            v=n.cross(u)
            color=r.choice([base,base,base+1])
            for m in range(4):
                phi=m*pi/2+a
                d=cos(phi)*u+sin(phi)*v
                b=n.cross(d)
                l=r.uniform(.014,.021)
                j=len(self.v)
                self.v.extend([p,p+l*(d*.47-b*.52+n*.12),p+l*(d*.95-b*.28+n*.30),
                               p+l*(d*1.02+b*.31+n*.24),p+l*(d*.48+b*.55+n*.12)])
                self.face([j,j+1,j+2,j+3,j+4],color)
            j=len(self.v)
            q=p+n*.0017
            self.v.extend([q-.002*u-.002*v,q+.002*u-.002*v,q+.002*u+.002*v,q-.002*u+.002*v])
            self.face(range(j,j+4),10)

    def massif(self,appui,s,retrait,h,nombre,base):
        q=O+PAS*s+RIVE*retrait
        p=appui.ray_cast(q+Z*38,-Z,13)[0]
        assert p is not None
        r=self.r
        j=int(s)
        sommet=COURONNE[j]+(COURONNE[j+1]-COURONNE[j])*(s-j)+h
        assert 1.<sommet-p.z<2.25
        # Les tiges partent du collet ancré dans le relief et se ramifient
        # en s’évasant. Les feuilles opposées alternent d’un quart de tour.
        for k in range(13):
            a=k*2.39996+r.uniform(-.19,.19)
            d=direction(a)
            racine=p-Z*.116
            ecart=.49*sqrt((k+.3)/13)
            fin=p+d*ecart+Z*(sommet-p.z+r.uniform(-.10,.08)-.25*(ecart/.49)**2)
            q=racine.lerp(fin,.51)+d*ecart*.17
            haut=q.lerp(fin,.52)+d*.053
            self.branche([racine,q,haut,fin],.0105,.003,0)
            for rang in range(6):
                t=(rang+.46)/6
                point=q.lerp(haut,2*t)if t<.5 else haut.lerp(fin,t*2-1)
                angle=a+rang*pi/2+r.uniform(-.25,.25)
                for e in [0,pi]:self.feuille(point,angle+e,t)
            if k<nombre:self.boule(fin+Z*.012,base)
        return dict(sol=list(p),haut_m=sommet,inflorescences=nombre)

def appliquer():
    sc=bpy.context.scene
    assert NOM not in sc.objects
    appui=BVHTree.FromObject(sc.objects[SOL],bpy.context.evaluated_depsgraph_get())
    g=Jardin()
    mesures=[g.massif(appui,*data,6 if j in (0,1,2,5,6,8)else 8)for j,data in enumerate(MASSIFS)]
    recul=min((p-O).dot(RIVE)for p in g.v)
    assert recul>.20 and len(g.f)<60000
    m=bpy.data.meshes.new(NOM)
    m.from_pydata(g.v,[],g.f)
    for nom,c in PALETTE:m.materials.append(matiere(nom,c))
    m.polygons.foreach_set('material_index',g.i)
    m.polygons.foreach_set('use_smooth',[True]*len(g.f))
    m.update()
    assert not m.validate()
    o=bpy.data.objects.new(NOM,m)
    sc.collection.objects.link(o)
    o['Jardins']='Tiges calées sur le terrain. Couleurs et répartition interprétées selon Panoramax t128f et t129f.'
    bpy.context.view_layer.update()
    return dict(objets=[o.name],massifs=mesures,feuilles=g.feuilles,inflorescences=g.tetes,
                retrait_min_m=recul,faces=len(m.polygons))
