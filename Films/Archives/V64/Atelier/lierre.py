"""P042, retour de la montée de l’abbaye.

Sur F16 les triangles venaient du tilleul du jardin, derrière le mur. Conserver
la ramure et en réduire la saillie sous la couvertine. Le lierre au premier
plan est une hypothèse végétale, à l'échelle de la maçonnerie du modèle.
"""
from math import sin, cos, tau, ceil
from random import Random
import bpy
from mathutils import Vector as V
import numpy as np

TILLEUL = 'V29 • Balustrade du jardin, yuccas et pied du mur'
MUR = 'Murets, terrasses et garde-corps'
ORIGINE = V((57.5339,66.9387,40.0))
Z = V((0,0,1))


def guider(ob,normal):
    """Taille en profondeur variable, continue à la jonction du houppier."""
    me = ob.data
    assert not me.shape_keys
    xyz = np.empty(len(me.vertices)*3,'f4')
    me.vertices.foreach_get('co',xyz)
    xyz = xyz.reshape(-1,3)
    M = np.array(ob.matrix_world, dtype=float)
    p = xyz@M[:3,:3].T + M[:3,3] - np.array(ORIGINE)
    n = np.array(normal)
    d = p@n
    t = p@np.array(Z.cross(normal))
    z = p[:,2]
    sel = (abs(t)<2.55)&(d>-.935)&(d<1.45)&(z>-.78)&(z<2.45)
    # Saturation progressive derrière le dos du mur, épais de 28,5 cm.
    # La canopée retrouve son port normal au-dessus des chaperons.
    q = np.clip((z[sel]-1.785)/.66,0.,1.)
    recul = (1.-q*q*(3.-2.*q))
    u = d[sel]+.935
    recul *= u-.551*np.tanh(u/.551)
    xyz[sel] -= recul[:,None] * np.linalg.solve(M[:3,:3],n)
    me.vertices.foreach_set('co',xyz.ravel())
    me.update()
    bas = sel&(z<1.72)
    apres = (xyz[bas]@M[:3,:3].T+M[:3,3]-np.array(ORIGINE))@n
    assert apres.max()<-.36
    return dict(sommets_infléchis=int((recul>.0001).sum()),
                saillie_initiale_m=round(float(d[bas].max()),4),
                recul_final_sous_chaperon_m=round(float(-apres.max()),4))


def matiere(nom,couleur,limbe=False):
    m = bpy.data.materials.new('V64 • Lierre • '+nom)
    m.diffuse_color=(*couleur,1)
    m.use_nodes=True
    tree=m.node_tree
    nodes=tree.nodes
    lien=tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.43 if limbe else .65
    bs.inputs['Specular IOR Level'].default_value=.27
    def creer(typ,x,y=0):
        node=nodes.new('ShaderNode'+typ)
        node.location=(x,y)
        return node
    coord=creer('TexCoord',-1040)
    grain=creer('TexNoise',-825)
    lien(coord.outputs['Object'],grain.inputs['Vector'])
    grain.inputs['Scale'].default_value=106 if limbe else 228
    grain.inputs['Detail'].default_value=3.8
    grain.inputs['Roughness'].default_value=.61
    nuances=creer('ValToRGB',-555)
    for el,coef,position in zip(nuances.color_ramp.elements,(.5,1.60),(.22,.78)):
        el.position=position
        el.color=(*[c*coef for c in couleur],1)
    lien(grain.outputs['Fac'],nuances.inputs['Fac'])
    lien(nuances.outputs['Color'],bs.inputs['Base Color'])
    relief=creer('Bump',-275,-220)
    relief.inputs['Strength'].default_value=.23
    relief.inputs['Distance'].default_value=.00032
    lien(grain.outputs['Fac'],relief.inputs['Height'])
    lien(relief.outputs['Normal'],bs.inputs['Normal'])
    if limbe:
        # Diffusion par transparence, surtout en contre-jour.
        trans=creer('BsdfTranslucent',20,210)
        trans.inputs['Color'].default_value=(*[c*1.9 for c in couleur],1)
        melange=creer('MixShader',340,180)
        melange.inputs[0].default_value=.21
        lien(bs.outputs[0],melange.inputs[1])
        lien(trans.outputs[0],melange.inputs[2])
        sortie=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
        sortie.location=(550,180)
        lien(melange.outputs[0],sortie.inputs['Surface'])
    return m


class Lierre:
    def __init__(self,mur):
        self.mur=mur
        self.rng=Random(6416)
        self.n=V((.25199,-.96773,0)).normalized()
        self.e=Z.cross(self.n)
        self.points=[]
        self.faces=[]
        self.mats=[]
        self.limbes=0
        self.contacts=[]
        self.saillies=[]
        self.longueurs=[]

    def ligne(self,x,z):
        """Position sur le nu réel du parement à l’altitude z."""
        p=ORIGINE+self.e*x+Z*(z-40.)
        inv=self.mur.matrix_world.inverted()
        ok,v,_,face=self.mur.ray_cast(inv@(p+self.n*.17),inv.to_3x3()@(-self.n),distance=.34)
        if not ok:raise ValueError(('Absence du mur de fond',x,z))
        return self.mur.matrix_world@v,face

    def face(self,ids,m):
        self.faces.append(ids)
        self.mats.append(m)

    def tube(self,pts,r0,r1,m,n=6):
        """Tube continu à section décroissante, fermé aux deux extrémités."""
        i=len(self.points)
        e=None
        for k,p in enumerate(pts):
            w=(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)]).normalized()
            if e is None:e=w.orthogonal().normalized()
            f=w.cross(e).normalized()
            e=f.cross(w)
            r=r0+(r1-r0)*k/(len(pts)-1)
            for j in range(n):
                a=tau*j/n
                self.points.append(p+(e*cos(a)+f*sin(a))*r)
                if k:
                    h=i+(k-1)*n
                    j1=(j+1)%n
                    self.face([h+j,h+j1,h+j1+n,h+j+n],m)
        self.face(list(reversed(range(i,i+n))),m)
        self.face(list(range(len(self.points)-n,len(self.points))),m)

    def feuille(self,p,cote,f):
        """Limbe palmé à cinq lobes, base cordée, pétioles et nervures en relief."""
        u=self.rng.uniform
        s=u(.052,.088)*f
        a=cote*u(.14,1.3)
        x=self.e*cos(a)+Z*sin(a)
        y=self.e*sin(a)-Z*cos(a)
        o=p+self.e*(cote*u(.018,.051))+Z*u(-.022,.018)+self.n*u(.024,.047)
        self.tube([p,p.lerp(o,.47)+Z*.006,o],.0013,.00085,1)
        contour=[(0,0),(.095,-.05),(.225,-.12),(.355,-.106),(.428,-.131),
                 (.395,-.023),(.338,.122),(.415,.176),(.516,.212),(.609,.254),
                 (.519,.357),(.415,.408),(.216,.46),(.176,.585),(.071,.786),(0,1)]
        # Les deux moitiés d'une feuille ne sont pas symétriques.
        b=u(.82,1.02)
        contour=contour+[(-t,h) for t,h in contour[-2:0:-1]]
        contour=[(t*b*u(.963,1.037),h) for t,h in contour]
        m=self.rng.choice([2,2,3,3,4] if f>.9 else [3,4,5])
        lateral=u(-.16,.16)
        torsion=u(-.2,.2)
        def point(t,h):
            r=(.12*(sin(h*3.8)-sin(.16*3.8))-.17*(h*h-.16*.16)+lateral*t+torsion*t*h+
               .18*abs(t)+.076*t*t*sin(15*h+2*a))
            return o+(x*t+y*(h-.16)+self.n*r)*s
        n=len(contour)
        base=len(self.points)
        self.points.append(point(0,.16))
        for k in range(1,6):
            l=k/5
            i=len(self.points)
            for j,(t,h) in enumerate(contour):
                self.points.append(point(l*t,.16+(h-.16)*l))
                suivant=i+(j+1)%n
                if k==1:self.face([base,suivant,i+j],m)
                else:self.face([i+j-n,suivant-n,suivant,i+j],m)
        self.saillies.extend((v-ORIGINE).dot(self.n) for v in self.points[base:])
        # Les nervures sont posées sur les mêmes points que les cinq lobes.
        for j in (4,9,15,n-9,n-4):
            ids=[base]+[base+1+j+k*n for k in range(5)]
            pp=[self.points[k] for k in ids]
            pp[-1]=pp[-2].lerp(pp[-1],.63)
            self.tube(pp,.00046 if j==15 else .00031,.00006,6,4)
        self.longueurs.append(s)
        self.limbes+=1

    def tige(self,noeuds,gros=.0038):
        u=self.rng.uniform
        chemin=[]
        for (x0,z0),(x1,z1) in zip(noeuds,noeuds[1:]):
            n=max(1,ceil(((x1-x0)**2+(z1-z0)**2)**.5/.059))
            for j in range(n):
                t=j/n
                r=.009*sin(t*3.14159265)
                chemin.append((x0+t*(x1-x0)+r*u(-1,1),z0+t*(z1-z0)+r*u(-.42,.42)))
        chemin.append(noeuds[-1])
        pts=[]
        for i,(x,z) in enumerate(chemin):
            q,face=self.ligne(x,z)
            # Contact au nu. De courts crampons irréguliers s'engagent dans la maçonnerie.
            p=q+self.n*.009
            pts.append(p)
            if i%2==0:
                self.contacts.append((q,face))
                for signe in (-1,1):
                    a=q+self.e*(signe*u(.007,.016))+Z*u(-.006,.006)
                    self.tube([p,(a+p)*.5-Z*.003,a-self.n*.004],.00175,.00071,0,5)
            if i and (gros<.004 or self.rng.random()<.66):
                facteur=.66 if i==len(chemin)-1 else u(.87,1.17)
                self.feuille(p,1 if i%2 else -1,facteur)
        self.tube(pts,gros,.0015,0,7)

    def couvrir(self):
        # Les départs des rameaux secondaires coïncident avec les nœuds des tiges.
        self.tige([(-.48,39.31),(-.41,39.77),(-.36,40.15),(-.27,40.38),(-.31,40.71),(-.22,41.04),(-.34,41.32)],.0065)
        self.tige([(-.27,40.38),(-.115,40.32),(-.024,40.405),(.127,40.407),(.235,40.485),(.394,40.47)])
        self.tige([(-.024,40.405),(.005,40.30),(.084,40.235),(.061,40.164)])
        self.tige([(-.31,40.71),(-.09,40.63),(-.024,40.51),(.114,40.52),(.19,40.61)])
        self.tige([(-.41,39.77),(-.186,39.865),(-.085,40.024),(.04,40.067)])
        self.tige([(-.22,41.04),(-.026,40.985),(.28,41.063),(.34,41.277)])
        self.tige([(1.43,41.40),(1.301,41.074),(1.207,40.594),(1.012,40.154),(1.007,39.875),(.827,39.718),(.807,39.532)],.005)
        self.tige([(1.207,40.594),(.972,40.716),(.832,40.894),(.741,40.934)])
        self.tige([(1.007,39.875),(.812,39.931),(.68,39.901),(.594,39.93)])
        self.tige([(1.012,40.154),(1.198,40.109),(1.328,40.186),(1.395,40.118)])
        self.tige([(.827,39.718),(.977,39.597),(1.088,39.436)])

    def enregistrer(self,coll):
        nom='V64 • Montée de l’abbaye • Lierre du passage'
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.points,[],self.faces)
        for i,(n,c) in enumerate([
            ('Rameau brun',(.074,.036,.014)),('Pétiole',(.070,.089,.018)),
            ('Sous-bois',(.026,.072,.014)),('Vert sombre',(.039,.115,.022)),
            ('Vert tendre',(.073,.155,.025)),('Pousse',(.109,.198,.041)),
            ('Nervure',(.168,.241,.087))]):
            me.materials.append(matiere(n,c,2<=i<=5))
        me.polygons.foreach_set('material_index',np.array(self.mats,'i4'))
        me.polygons.foreach_set('use_smooth',np.ones(len(self.mats),dtype=bool))
        me.update()
        assert not me.validate()
        objet=bpy.data.objects.new(nom,me)
        coll.objects.link(objet)
        return objet


def construire(a):
    l=Lierre(a.obj(MUR))
    r=guider(a.murs(TILLEUL),l.n)
    l.couvrir()
    objet=l.enregistrer(a.coll)
    # La caméra F16 est dans une venelle étroite. Borner la saillie des feuilles
    # au nu du mur, indépendamment de la proximité du tilleul sur son revers.
    assert min(l.saillies)>.002 and max(l.saillies)<.125, (min(l.saillies),max(l.saillies))
    return dict(tilleul=r,ancien=TILLEUL,objet=objet.name,faces=len(l.faces),limbes=l.limbes,
                points_ancrage=len(l.contacts),parement=MUR,faces_appuis=sorted({f for _,f in l.contacts}),
                saillie_limbe_m=[round(min(l.saillies),4),round(max(l.saillies),4)],
                interpretation="Ramure du tilleul V29 rabattue côté jardin. Lierre palmé proposé au premier plan.")

