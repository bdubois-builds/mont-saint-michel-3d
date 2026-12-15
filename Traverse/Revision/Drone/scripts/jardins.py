"""Jardin du versant est. Raccord de l’allée avec les deux murs rampants de la villa."""
import math
import bpy
import numpy as np
from mathutils import Vector
from socle import _Appareil, PIGNON

VILLA='032   Villa Saint-Michel'
SENTIER='Jardins • dalles et emmarchement est'
MASSIF='Jardins • massifs du versant est'


def _sol():
    o=bpy.context.scene.objects['Versants et grève du Mont']
    mat=o.matrix_world
    inv=mat.inverted()
    direction=inv.to_3x3()@Vector((0,0,-1))
    def hauteur(x,y):
        trouve,pt,_,_=o.ray_cast(inv@Vector((x,y,48.)),direction)
        z=(mat@pt).z
        if not trouve or not 33.<z<45.:
            raise ValueError(f'Relief du jardin à vérifier en {x}, {y}')
        return z
    return hauteur


def _allee(b,sol):
    def chemin(coords,largeur,offset):
        # Les joints suivent la pente. Deux files de dalles et une bordure latérale.
        for (x,y),(xx,yy) in zip(coords,coords[1:]):
            n=max(1,round(math.hypot(xx-x,yy-y)/.48))
            for i in range(n):
                for a,c in ((-largeur,-.067),(-.06,largeur-.157),(largeur-.15,largeur)):
                    dessus=[]
                    for u,v in ((a,.005),(c,.005),(c,.995),(a,.995)):
                        t=(i+v)/n
                        X=x+(xx-x)*t+u
                        Y=y+(yy-y)*t
                        dessus.append((X,Y,sol(X,Y)+offset))
                    b.anneaux([(X,Y,Z-.245)for X,Y,Z in dessus],dessus,0)
    chemin([(59.00,-39.94),(60.70,-33.55),(61.85,-29.2),(62.48,-26.55),
            (63.5,-23.0),(64.57,-20),(65.65,-17.6),(66.,-15.96),(66.,-14.63)],.795,.069)
    chemin([(59.36,-39.94),(60.73,-39.5),(61.64,-38.7),(62.25,-37.4),(63.6,-34.7),(64.78,-32.06),(66.85,-28.7),
            (66.98,-27.5),(68.94,-21.40),(68.62,-18.3),(67.98,-16.97),
            (67.3,-16.37),(66.59,-16.)],.685,.096)


def _perron(b):
    # Axe des murs rampants mesuré entre les deux parapets existants.
    b.base(65.965,-14.66,.161,1.)
    for i in range(12):
        x=i*.31
        z=39.093+i*.169
        b.bloc(x,x+.31,-.745,.745,38.69,z-.06,1)
        b.bloc(x-.027,x+.31,-.749,.749,z-.06,z,0)
    niveau=39.093+11*.169
    b.bloc(3.72,5.12,-.75,.75,38.63,niveau,0)
    for a in [-1.085,.72]:
        for i in range(4):
            x=i*.93
            e=39.775+i*.507
            def lit(t,z):
                return [b.p(u,v,h)for u,v,h in ((x,a,t),(x+.93,a,z),(x+.93,a+.37,z),(x,a+.37,t))]
            b.anneaux(lit(38.59,38.59),lit(e,e+.507),1)
            b.anneaux(lit(e,e+.507),lit(e+.087,e+.594),0)
        b.bloc(3.72,5.12,a,a+.37,38.55,41.803,1)
        b.bloc(3.72,5.12,a-.015,a+.385,41.803,41.89,0)
        b.bloc(-.085,.185,a-.03,a+.40,38.61,39.97,0)
    # Reprendre l’arc et le vantail sombre observés à l’arrivée de l’escalier.
    b.base(66.754,-9.625,-1.,.161)
    b.mur(-1.20,1.20,-.21,.225,niveau-.12,43.37,[(0.,.619,niveau,42.39)],1)
    for i in range(10):
        u=-.6+i*.12
        top=42.39+math.sqrt(.619**2-max(abs(u),abs(u+.12))**2)
        b.bloc(u,u+.114,.053,.068,niveau,top,2)
    for z in [41.34,42.20]:
        b.bloc(-.54,.54,.061,.087,z,z+.046,3)


def _borne(b,sol):
    # La pierre est visible depuis les deux allées. Restituer le socle à
    # retraits et sa barre de maintien, sans inventer le décor sculpté.
    x,y=64.20,-30.82
    z=sol(x,y)-.17
    b.base(x,y,.93,-.367)
    rng=np.random.default_rng(134)
    for i,(w,h) in enumerate([(.394,.39),(.325,.66),(.307,.91),(.287,1.16),(.348,1.28),
                              (.219,1.44),(.181,1.79),(.206,1.96),(.163,2.29),(.142,2.55),(.188,2.645)]):
        def contour(t):
            return [b.p(u*w*rng.uniform(.86,1.04),v*w*rng.uniform(.85,1.05),z+t)
                    for u,v in ((-1.,-.65),(-.66,-.94),(.76,-.94),(1.,-.65),(1.,.8),(.67,.94),(-.77,.94),(-1.,.70))]
        b.anneaux(contour(0 if i==0 else ant),contour(h),1 if i!=4 else 0)
        ant=h
    for u in (.163,):
        def barre(v,t):
            return [b.p(a,c,z+t) for a,c in ((u,v),(u+.022,v),(u+.022,v+.022),(u,v+.022))]
        b.anneaux(barre(-.43,.12),barre(-.128,2.10),3)
    for h in (1.46,1.93):
        b.bloc(.05,.188,-.255,-.08,z+h,z+h+.034,3)


def _teinte(nom,rgb):
    m=bpy.data.materials.new('Jardins • '+nom)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.81
    p=t.nodes.new('ShaderNodeNewGeometry')
    p.location=(-820,360)
    n=t.nodes.new('ShaderNodeTexNoise')
    n.location=(-612,360)
    n.inputs['Scale'].default_value=20.
    n.inputs['Detail'].default_value=4.
    t.links.new(p.outputs['Position'],n.inputs['Vector'])
    rampe=t.nodes.new('ShaderNodeValToRGB')
    rampe.location=(-390,361)
    for e,w,v in zip(rampe.color_ramp.elements,[.33,.67],[.24,1.55]):
        e.color=(*(min(1.,k*v)for k in rgb),1.)
        e.position=w
    t.links.new(n.outputs['Fac'],rampe.inputs[0])
    t.links.new(rampe.outputs[0],bs.inputs['Base Color'])
    relief=t.nodes.new('ShaderNodeBump')
    relief.inputs['Distance'].default_value=.025
    relief.inputs['Strength'].default_value=.74
    relief.location=(-367,68)
    t.links.new(n.outputs['Fac'],relief.inputs['Height'])
    t.links.new(relief.outputs['Normal'],bs.inputs['Normal'])
    return m


def _jardin(villa,sol,pierre):
    b=_Appareil()
    rng=np.random.default_rng(132134)
    rnd=rng.uniform
    def motte(x,y,z,rx,ry,rz,mat,n=7):
        # Volumes de feuillage superposés. Les extrémités restent fermées.
        p=rnd(0.,6.28)
        def couronne(h,r):
            pts=[]
            for i in range(n):
                a=i*math.tau/n+p
                k=r*rnd(.81,1.16)
                if 3<=mat<=6 and i%2:k*=.46
                pts.append((x+rx*k*math.cos(a),y+ry*k*math.sin(a),z+rz*(h+rnd(-.085,.085))))
            return pts
        bas=couronne(-.89,.45)
        # Trois anneaux reliés par des quadrilatères.
        start=len(b.pts)
        b.pts.extend(bas+couronne(0.,1.)+couronne(.86,.55))
        b.faces.append(tuple(range(start+n-1,start-1,-1)))
        for j in range(2):
            for i in range(n):
                a=start+j*n+i
                c=start+j*n+(i+1)%n
                b.faces.append((a,c,c+n,a+n))
        b.faces.append(tuple(range(start+2*n,start+3*n)))
        b.mat.extend([mat]*(2*n+2))

    def feuilles(x,y,z,r,col):
        for j in range(5):
            a=math.tau*(j+rnd(-.27,.27))/5
            c,s=math.cos(a),math.sin(a)
            l=rnd(1.04,1.69)*r
            f=rnd(.085,.195)*r
            v=[(x+r*.42*c,y+r*.42*s,z-r*.08),
               (x+r*c+f*s,y+r*s-f*c,z+r*.43),
               (x+l*c,y+l*s,z+r*rnd(.35,1.36)),
               (x+r*c-f*s,y+r*s+f*c,z+r*.43)]
            b.anneaux([(X,Y,Z-.003)for X,Y,Z in v],v,col)

    def arbuste(x,y,r,h,col):
        z=sol(x,y)
        motte(x,y,z+h*.436,r,r,h*.68,col,12)
        for i in range(43):
            a=i*2.399
            t=(i+.2)/43
            k=r*.83*math.sin(t*math.pi)
            u,v=x+k*math.cos(a),y+k*math.sin(a)
            motte(u,v,z+t*h,r*.37,r*.39,h*.19,col)
            feuilles(u,v,z+t*h,.28*r,col)
    for p in [(59.5,-31.,.61,.8,1),(60.12,-27.3,.77,1.5,0),
              (61.52,-23.74,.92,2.3,0),(61.78,-22.4,.83,1.96,0),
              (63.09,-17.,1.14,4.75,0),(63.57,-14.6,1.15,5.89,0),
              (63.65,-31.8,.46,.60,1),(64.86,-28.1,.68,1.37,2),
              (65.61,-25.3,.69,1.44,1),(66.6,-23,.78,1.51,2),
              (67.,-21,.44,.84,0)]:
        arbuste(*p)
    for j in range(160):
        y=rnd(-32.4,-20.0)
        x=61.66+(y+30.)*.295
        x+=rnd(1.34,2.78) if j<110 else rnd(-2.92,-1.42)
        z=sol(x,y)
        r=rnd(.105,.308)
        mat=int(rnd(0,2.75))
        motte(x,y,z+r*.43,r,r,r,mat)
        feuilles(x,y,z+r*.72,r,mat)
        if j%3:
            col=int(rng.choice([3,4,4,5,6]))
            for i in range(4):
                a=i*math.tau/4
                k=rnd(.03,.073)
                motte(x+r*.48*math.cos(a),y+r*.48*math.sin(a),z+r*rnd(1.16,1.35),k,k,k*.45,col,10)
    # Bordure basse du côté du visiteur, dominée par les fleurs jaunes.
    for i in range(76):
        y=rnd(-34.45,-31.74)
        x=60.69+.30*(y+33.55)+rnd(1.02,1.76)
        z=sol(x,y)
        r=rnd(.092,.212)
        motte(x,y,z+r*.42,r,r,r,1)
        feuilles(x,y,z+r*.54,r,1)
        for p in (-.055,.052):
            motte(x+p,y+p,z+r*1.32,.039,.039,.021,4 if i%3 else 5,10)
    # Pierre dressée entre les deux allées.
    x,y=66.84,-19.32
    motte(x,y,sol(x,y)+.59,.59,.43,.91,7)
    couleurs=[('if',(.031,.064,.017)),('troène',(.078,.122,.021)),
              ('feuillage panaché',(.206,.252,.119)),('fleurs carmin',(.45,.024,.011)),
              ('corolles dorées',(.84,.49,.025)),('corolles blanches',(.73,.68,.484)),
              ('fleurs mauves',(.236,.072,.311))]
    total=b.sceller(villa,MASSIF,[_teinte(n,c)for n,c in couleurs]+[pierre])
    for f in bpy.data.objects[MASSIF].data.polygons:
        if f.material_index!=7:
            f.use_smooth=True
    return total


def appliquer():
    d=bpy.context.scene.objects
    if SENTIER in d:
        return {'état':'déjà appliqué'}
    villa=d[VILLA]
    sol=_sol()
    b=_Appareil()
    _allee(b,sol)
    _perron(b)
    _borne(b,sol)
    m=d[PIGNON].data.materials
    return {'faces_marches_et_allees':b.sceller(villa,SENTIER,[m[0],m[1],m[5],m[6]]),
            'faces_massifs':_jardin(villa,sol,m[0])}
