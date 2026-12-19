"""Deux cours derrière l'escalier de la Poste, dans le repère du Mont.

Les murs, pentes et alignements ont été relevés dans le modèle V59.
Les dispositions domestiques sont des hypothèses (P006, P222, P516, P518,
P520 et photos de rue). Les végétaux sont construits jusqu'à la feuille.
"""
from math import sin, cos, tau, sqrt
from random import Random

import bpy
from mathutils import Vector as V

X, Y, Z = (V(v) for v in ((1,0,0),(0,1,0),(0,0,1)))


def palette():
    couleurs = {
        'Ardoise': (.083,.092,.104), 'Granit': (.294,.261,.219),
        'Grès': (.319,.283,.238), 'Gneiss': (.211,.192,.167),
        'Mortier': (.155,.145,.134), 'Fer': (.036,.030,.024),
        'Chêne': (.149,.089,.048), 'Buis': (.037,.063,.016),
        'Suie': (.059,.054,.041), 'Lierre': (.036,.091,.026),
        'Amande': (.111,.195,.060), 'Sauge': (.134,.207,.106),
        'Laurier': (.067,.146,.047), 'Écorce': (.082,.048,.025),
        'Nacre': (.869,.766,.578), 'Lin': (.691,.655,.494),
        'Rose': (.596,.146,.100), 'Carmin': (.428,.046,.045),
        'Terreau': (.044,.029,.019), 'Grès cuit': (.298,.139,.069),
        'Argile': (.409,.188,.078), 'Zinc': (.134,.144,.154),
        'Vert wagon': (.036,.082,.069),
    }
    mats = {}
    for nom,rgb in couleurs.items():
        m=bpy.data.materials.new('V60 • Cours • '+nom)
        m.diffuse_color=(*rgb,1)
        m.use_nodes=True
        t=m.node_tree
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*rgb,1)
        metal=nom in ('Fer','Zinc','Vert wagon')
        bs.inputs['Metallic'].default_value=.59 if metal else 0
        bs.inputs['Roughness'].default_value=.50 if metal else .76
        if nom in ('Amande','Buis','Lierre','Laurier','Sauge','Rose','Carmin','Lin','Nacre'):
            bs.inputs['Roughness'].default_value=.61
            # Un peu de lumière transmise par le limbe des feuilles à contre-jour.
            out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
            mix=t.nodes.new('ShaderNodeMixShader')
            mix.location=(520,270)
            out.location=(760,270)
            mix.inputs[0].default_value=.16
            feuille=t.nodes.new('ShaderNodeBsdfTranslucent')
            feuille.location=(210,380)
            feuille.inputs['Color'].default_value=(*[v*1.14 for v in rgb],1)
            t.links.new(bs.outputs[0],mix.inputs[1])
            t.links.new(feuille.outputs[0],mix.inputs[2])
            t.links.new(mix.outputs[0],out.inputs[0])
        else:
            coord=t.nodes.new('ShaderNodeTexCoord')
            coord.location=(-1190,130)
            n=t.nodes.new('ShaderNodeTexNoise')
            n.location=(-940,130)
            n.inputs['Scale'].default_value=19 if metal else 8.9
            n.inputs['Detail'].default_value=5
            n.inputs['Roughness'].default_value=.73
            t.links.new(coord.outputs['Object'],n.inputs['Vector'])
            rampe=t.nodes.new('ShaderNodeValToRGB')
            rampe.location=(-680,320)
            for e,l,f in zip(rampe.color_ramp.elements,(.24,.765),(.39,1.63)):
                e.position=l
                e.color=(*[v*f for v in rgb],1)
            bump=t.nodes.new('ShaderNodeBump')
            bump.location=(-610,-60)
            bump.inputs['Strength'].default_value=.24 if metal else .4
            bump.inputs['Distance'].default_value=.00065 if metal else .0039
            t.links.new(n.outputs[0],bump.inputs['Height'])
            t.links.new(n.outputs[0],rampe.inputs[0])
            t.links.new(rampe.outputs[0],bs.inputs['Base Color'])
            t.links.new(bump.outputs[0],bs.inputs['Normal'])
        mats[nom]=m
    return mats


class Lot:
    """Petits assemblages en coordonnées monde. Un objet par matériau d'usage."""
    def __init__(self,c,mats,nom,seed):
        self.c,self.mats,self.nom=c,mats,'V60 • '+nom
        self.p,self.f,self.k,self.polis=[],[],[],[]
        self.r=Random(seed)
        self.u=self.r.uniform
        self.choix=self.r.choice

    def face(self,pts,mat):
        j=len(self.p)
        self.p.extend(map(tuple,pts))
        self.f.append(tuple(range(j,len(self.p))))
        self.k.append(mat)

    def section(self,anneaux,mat,lisse=False):
        # Les anneaux sont parcourus dans le sens trigonométrique vu du dessus.
        j=len(self.p)
        n=len(anneaux[0])
        for h,P in enumerate(anneaux):
            self.p.extend(map(tuple,P))
            if h:
                for i in range(n):
                    a,b=j+(i-1)%n,j+i
                    if lisse:
                        self.polis.append(len(self.f))
                    self.f.append((a-n,b-n,b,a))
                    self.k.append(mat)
            else:
                self.f.append(tuple(reversed(range(j,j+n))))
                self.k.append(mat)
            j+=n
        self.f.append(tuple(range(j-n,j)))
        self.k.append(mat)

    def tige(self,p,q,r,mat='Écorce',fin=None,n=6):
        v=q-p
        d=v.orthogonal().normalized()
        e=v.normalized().cross(d)
        roue=[cos(i*tau/n)*d+sin(i*tau/n)*e for i in range(n)]
        self.section([[a+b*x for x in roue] for a,b in [(p,r),(q,fin or r)]],mat,True)

    def bloc(self,p,d,e,L,l,h,mat,b=0):
        if d.cross(e).z < 0:
            e=-e
        rect=[(-1,-1),(1,-1),(1,1),(-1,1)]
        profils=[(-h/2,0),(h/2-b,0)]
        if b:
            profils.append((h/2,b))
        self.section([[p+x*(L/2-u)*d+y*(l/2-u)*e+Z*z for x,y in rect]
                      for z,u in profils],mat)

    def palisser(self,R,appuis=False):
        # Les rameaux s'aplatissent progressivement devant le parement et les
        # appuis saillants. Les scellements en fer pénètrent, eux, la façade.
        traites=set()
        for f,k in zip(self.f,self.k):
            if k=='Fer':
                continue
            for i in f:
                if i in traites:
                    continue
                traites.add(i)
                p=V(self.p[i])
                r=p-R.p
                d=r.dot(R.e)
                mini=.021
                if appuis and p.z>23.62:
                    # Allèges et barres de défense saillent de 215 mm sur 057.
                    x=abs(r.dot(R.d))
                    t=max(0,min(1,(p.z-23.62)/.27,(x-1.72)/.39))
                    mini+=.21*t
                if d<mini+.125:
                    libre=.125**2/(mini+.25-d)
                    self.p[i]=tuple(p+(mini+libre-d)*R.e)

    def former(self):
        ma=bpy.data.meshes.new(self.nom)
        ma.from_pydata(self.p,[],self.f)
        ix={k:i for i,k in enumerate(dict.fromkeys(self.k))}
        for m in ix:
            ma.materials.append(self.mats[m])
        ma.polygons.foreach_set('material_index',[ix[k] for k in self.k])
        for i in self.polis:
            ma.polygons[i].use_smooth=True
        ma.update()
        if ma.validate():
            raise ValueError(self.nom+' : maillage à revoir')
        o=bpy.data.objects.new(self.nom,ma)
        self.c.objects.link(o)
        o['V60_origine']='Disposition interprétée • gabarits sur le modèle V59'
        return o


def rayon(a):
    return cos(a)*X+sin(a)*Y


def feuille(g,p,v,k,l=.29):
    """Deux pans autour de la nervure et pointe rabattue."""
    w=Z.cross(v)
    a=p+v*.409
    haut=a+Z*(.145*v.length)
    q=p+v
    g.face([p,a-w*l, q,haut],k)
    g.face([p,haut,q,a+w*l],k)


def boule(g,p,r,palette):
    """Ombelle à quatre sépales par fleuron, répartis en spirale."""
    for i in range(28):
        a=i*2.4
        t=.045+.95*i/28
        n=rayon(a)*sqrt(1-t*t)+Z*t
        b=Z.cross(n).normalized()
        c=n.cross(b)
        q=p+n*r*g.u(.87,1.03)
        g.tige(p-Z*r*.53,q,.0016,'Buis',n=3)
        for j in range(4):
            e=a+j*tau/4
            f=(cos(e)*b+sin(e)*c)*r*.316
            w=n.cross(f)*.44
            g.face([q,q+f*.55-w,q+f-w*.57+n*(.086*r),
                    q+f+w*.52+n*(.102*r),q+f*.55+w],g.choix(palette))


def hortensia(g,p,h,rose):
    for i in range(17):
        a=i*2.399+g.u(-.19,.19)
        t=g.u(.13,.50)
        n=rayon(a)
        q=p+h*(t*n+Z*(1.11-.79*t)*g.u(.72,1))
        g.tige(p,q,h*.011,fin=.003)
        for j in range(5):
            v=rayon(a+j*1.55)
            l=p.lerp(q,.33+.145*j)
            for s in (-1,1):
                u=(s*v+Z*g.u(-.57,.53))*g.u(.18,.31)*h
                feuille(g,l,u,g.choix(['Lierre','Laurier','Amande']),.39)
        if i%2==0:
            boule(g,q,.143*h,('Rose','Carmin','Rose') if rose else ('Lin','Nacre'))


def pot(g,p,h,mat):
    """Profil tourné du pied jusqu'au fond intérieur de la lèvre."""
    roue=[rayon(i*tau/26) for i in range(26)]
    profil=[(.376,-.012),(.395,.052),(.399,.092),(.376,.1),(.546,.79),(.589,.802),
            (.60,.845),(.60,.97),(.594,.991),(.563,1),(.528,.988),(.50,.852)]
    g.section([[p+h*(Z*z+d*r) for d in roue] for r,z in profil],mat,True)
    g.tige(p+.844*h*Z,p+.893*h*Z,.50*h,'Terreau',n=26)
    return p+.876*h*Z


def auge(g,p,d,e,l,largeur,h):
    """Auge monolithe à lèvres épaissies et pattes en granit."""
    for s in (-1,1):
        g.bloc(p+d*l*.32*s+.031*Z,d,e,.145,largeur*.90,.084,'Gneiss',.007)
    g.bloc(p+.095*Z,d,e,l,largeur,.082,'Granit',.007)
    for s in (-1,1):
        g.bloc(p+e*(largeur/2-.032)*s+(.11+h)/2*Z,d,e,l,.064,h-.11,'Grès',.007)
        g.bloc(p+d*(l/2-.032)*s+(.11+h)/2*Z,d,e,.064,largeur-.128,h-.11,'Granit',.007)
    g.bloc(p+(.085+h-.032)/2*Z,d,e,l-.127,largeur-.127,h-.117,'Terreau')
    return p+(h-.039)*Z


def vigne(g,p,d,e,hauteur,largeur):
    """Bois tordu, tendu sur trois fils et retombées en éventail. Plan de façade y = 0."""
    for j in (.32,.58,.85):
        v=p+Z*hauteur*j
        g.tige(v-d*largeur*.5,v+d*largeur*.5,.003,'Fer')
        for s in (-1,1):
            q=v+d*s*largeur*.492
            g.tige(q-e*.103,q+e*.021,.009,'Fer')
    q=p-e*.053
    for i in range(1,9):
        r=p+hauteur*i/9*Z+.055*sin(i*2.3)*d+e*(.018*i-.086)
        g.tige(q,r,.024-i*.0015,fin=.022-i*.0016)
        q=r
        if i<2:
            continue
        for signe in (-1,1):
            t=q.copy()
            x=.43*largeur*g.u(.72,1.25)
            for k in range(1,14):
                w=k/13
                u=q+signe*x*w*d+g.u(.021,.075)*e+Z*(.109*sin(w*3.81)+g.u(-.041,.041))
                g.tige(t,u,.008-w*.005)
                a=t.lerp(u,.58)
                for m in (-1,1):
                    b=Z*m*g.u(.089,.15)+d*g.u(-.081,.081)+e*g.u(.051,.114)
                    feuille(g,a,b,g.choix(['Lierre','Laurier','Amande','Buis']),.421)
                t=u


def banc(g,p,d,e):
    """Banc à dossier, pieds en fer et lattes de chêne. L'avant regarde e."""
    for s in (-1,1):
        v=p+d*s*.572
        # Les deux traverses en X partent du sol.
        g.tige(v+e*.183-Z*.011,v-e*.19+Z*.402,.019,'Vert wagon')
        g.tige(v-e*.198-Z*.011,v+e*.183+Z*.399,.019,'Vert wagon')
        g.tige(v+e*.208+Z*.391,v-e*.196+Z*.391,.021,'Vert wagon')
        g.tige(v-e*.184+Z*.375,v-e*.236+Z*.85,.018,'Vert wagon')
        g.tige(v-d*.028-e*.004+Z*.203,v+d*.028-e*.004+Z*.203,.023,'Fer')
        for k in (-1,1):
            g.bloc(v+e*k*.187-Z*.006,d,e,.081,.052,.048,'Fer',.003)
    g.tige(p-d*.572+Z*.203,p+d*.572+Z*.203,.013,'Vert wagon')
    for j in range(5):
        q=p+e*(j-2)*.088+Z*.427
        g.bloc(q,d,e,1.48,.080,.036,'Chêne',.004)
        for s in (-1,1):
            g.tige(q+s*.572*d,q+s*.572*d+Z*.02,.006,'Fer')
    for j in range(3):
        g.bloc(p-e*(.181+j*.009)+Z*(.635+j*.085),d,e,1.48,.03,.077,'Chêne',.003)


class Repere:
    """d longe le mur, e regarde la cour. Le sol réel est restitué par son altitude."""
    def __init__(self,x,y,dx,dy):
        self.p=V((x,y,0))
        self.d=V((dx,dy,0)).normalized()
        self.e=self.d.cross(Z)

    def __call__(self,x,y,z):
        return self.p+self.d*x+self.e*y+Z*z


pierres=('Granit','Granit','Gneiss','Grès')


def paver(g,R,bornes,h,fond,pas):
    """Lit de pose et pavage à joints décalés suivant la pente h(x,y)."""
    x0,x1,y0,y1=bornes
    def tour(x,w,y,l):
        return [(x,y),(x,y+l),(x+w,y+l),(x+w,y)]
    P=tour(x0,x1-x0,y0,y1-y0)
    g.section([[R(x,y,fond) for x,y in P],[R(x,y,h(x,y)-.018) for x,y in P]],'Mortier')
    n=round((y1-y0)/pas)
    l=(y1-y0)/n
    for i in range(n):
        y=y0+i*l
        x=x0
        while x<x1-.001:
            w=min(x1-x,g.u(pas*1.16,pas*1.96))
            if x1-x-w<.118:
                w=x1-x
            a=g.u(-.003,.003)
            g.section([[R(u,v,h(u,v)+a+t)
                        for u,v in tour(x+b,w-2*b,y+b,l-2*b)]
                       for t,b in ((-.087,.003),(-.009,.004),(0,.009))],g.choix(pierres))
            x+=w


def grille(g,p,d,e):
    g.bloc(p-Z*.019,d,e,.302,.263,.036,'Suie')
    for i in range(-6,7):
        g.bloc(p+d*(.022*i),d,e,.011,.251,.017,'Fer',.0025)
    for s in (-1,1):
        g.bloc(p+e*.128*s,d,e,.302,.016,.022,'Fer',.003)
        g.bloc(p+d*.143*s,d,e,.016,.241,.022,'Fer',.003)


def rail(g,p,q,h,barreaux=False):
    """Barre forgée ronde à rosaces de pied sur rampant ou palier."""
    v=q-p
    n=max(1,round(v.length/1.12))
    for j in range(n+1):
        a=p.lerp(q,j/n)
        g.tige(a-Z*.05,a+Z*h,.018,'Fer',n=9)
        for z in (.021,h-.097,h-.04):
            g.tige(a+Z*(z-.018),a+Z*(z+.018),.025 if z>.05 else .046,'Fer',n=9)
    v.normalize()
    g.tige(p-v*.051+h*Z,q+v*.051+h*Z,.024,'Fer',n=12)
    if barreaux:
        for z in (.12,h-.112):
            g.tige(p+Z*z,q+Z*z,.010,'Fer')
        count=max(1,round((q-p).length/(n*.113)))
        for i in range(n*count):
            if not i%count:
                continue
            t=p.lerp(q,i/(n*count))
            g.tige(t+.12*Z,t+(h-.112)*Z,.006,'Vert wagon')


def olivier(g,p,h):
    """Port torsadé d'un petit sujet en bac, feuilles opposées."""
    q=p+X*.031+Y*.02+Z*.21*h
    w=p+Y*.016-X*.028+Z*.39*h
    g.tige(p,q,.024,fin=.019,n=9)
    g.tige(q,w,.019,fin=.014,n=8)
    for i in range(8):
        a=i*2.391
        b=w.lerp(q,g.u(0,.28))
        c=b+rayon(a)*g.u(.14,.24)*h+Z*h*g.u(.14,.34)
        g.tige(b,c,.011,fin=.005)
        for j in range(8):
            d=c.lerp(b,g.u(.018,.64))
            n=rayon(a+g.u(-1.76,1.76))
            v=d+n*g.u(.083,.184)*h+Z*h*g.u(.10,.32)
            g.tige(d,v,.0048,fin=.0017,n=4)
            for m in range(6):
                t=d.lerp(v,(m+.98)/7)
                f=rayon(a+m*1.49)
                for s in (-1,1):
                    feuille(g,t,((v-d)*.156+s*f*.053)*g.u(.82,1.28),g.choix(('Sauge','Laurier','Amande')),.165)


def haute(a,mats):
    R=Repere(69.2876,-65.845,.739476,.673183)
    d,e=R.d,R.e
    # Porte cintrée existante, maison 057. Appui réel à 22,956 sur 1,62 m.
    # Seul le terrain brut sous le lit de pose est décaissé.
    a.couper('Versants et grève du Mont',R(0,1.13,22.95),d,e,(11.84,2.34,1.16))
    def h(x,y):
        return 22.922+.019*x-.012*y
    def sol(x,y):
        return R(x,y,h(x,y))
    g=Lot(a.coll,mats,'Cour haute • pavage et évacuations',570)
    paver(g,R,(-5.94,5.94,-.055,2.346),h,22.17,.222)
    for i in range(23):
        x=(i-11)*.516
        g.bloc(sol(x,2.35)+Z*.023,d,e,.51,.24,.163,'Gneiss',.006)
    for x in (-3.55,4.04):
        grille(g,sol(x,2.072)+Z*.007,d,e)
    g.former()
    b=Lot(a.coll,mats,'Cour haute • banc, fer et poteries',571)
    t=Lot(a.coll,mats,'Cour haute • treille et bouquets',572)
    rail(b,sol(-5.63,2.354)+Z*.103,sol(5.63,2.354)+Z*.103,.895,True)
    # On laisse l'axe de la porte et la bande centrale libres.
    banc(b,sol(3.06,.514),d,e)
    p=auge(b,sol(-3.025,.314),d,e,1.49,.472,.396)
    for x in (-.45,.04,.51):
        hortensia(t,p+d*x,t.u(.47,.63),x>0)
    vigne(t,sol(-1.535,.086),d,e,2.753,.894)
    for j,(x,y,l,k) in enumerate(((-5.29,.43,.46,'Grès cuit'),(-4.76,.57,.24,'Argile'),
            (-1.34,.45,.351,'Argile'),(1.429,.427,.47,'Grès cuit'),(4.56,.49,.395,'Argile'),
            (4.99,.324,.255,'Grès cuit'))):
        q=pot(b,sol(x,y)-Z*.004,l,k)
        if j in (0,3):
            olivier(t,q,1.74 if j==0 else 1.43)
        else:
            hortensia(t,q,l*1.41,j%2)
    b.former()
    t.palisser(R,appuis=True)
    t.former()
    # L'approche s'arrête juste devant la porte close de 057.
    a.trajet('CO1',[sol(x,y) for x,y in ((-4.64,1.435),(-2.4,1.42),(-1.21,1.40),
                                      (-.68,1.294),(-.248,1.04),(-.063,.812),(0,.56),(0,.244))],.68)
    a.vue("CO1","La terrasse au-dessus de l’escalier de la Poste",
          R(-5.861,1.94,24.47),R(-.04,.69,24.094),20,.19,.015,'matin')
    a.vue("CO2","Le banc et le seuil de la maison 057",
          R(4.33,4.05,25.966),R(.84,.48,23.79),33,.11,.002,'matin')


def huis(g,R,z):
    """Porte de service fermée du revers 041, proposée dans le trumeau libre."""
    d,e=R.d,R.e
    def P(x,y,h):
        return R(3.245+x,y,z+h)
    g.bloc(P(0,.071,.013),d,e,1.064,.172,.084,'Gneiss',.007)
    for s in (-1,1):
        for i in range(8):
            g.bloc(P(s*.476,.039,.177+i*.255),d,e,.126,.104,.249,g.choix(pierres),.006)
        g.bloc(P(.402*s,.041,1.071),d,e,.037,.078,2.051,'Chêne',.004)
    g.bloc(P(0,.047,2.178),d,e,1.098,.129,.174,'Granit',.008)
    g.bloc(P(0,.022,1.074),d,e,.788,.048,2.041,'Suie')
    for j in range(7):
        g.bloc(P((j-3)*.109,.048,1.072),d,e,.106,.029,2.027,'Vert wagon',.004)
    for h in (.35,1.795):
        g.bloc(P(-.155,.074,h),d,e,.516,.02,.044,'Fer')
        g.tige(P(-.416,.084,h-.069),P(-.416,.084,h+.069),.021,'Fer',n=10)
        for x in (-.316,-.203,-.09,.023):
            g.tige(P(x,.079,h),P(x,.094,h),.012,'Zinc')
        g.tige(P(.102,.077,h-.067),P(.102,.077,h+.067),.015,'Fer')
    g.bloc(P(.274,.071,1.022),d,e,.108,.019,.17,'Fer',.004)
    g.tige(P(.274,.078,1.07),P(.274,.138,1.07),.017,'Fer')
    for k in range(16):
        def oeil(i):
            a=tau*i/16
            return P(.274+.06*cos(a),.129,1.012+.06*sin(a))
        g.tige(oeil(k),oeil(k+1),.0085,'Fer')
    # Jour grillagé, quatre barreaux et cadre saillant.
    g.bloc(P(.022,.065,1.438),d,e,.236,.013,.234,'Suie')
    for i in (-1,1):
        g.bloc(P(.022+i*.119,.083,1.438),d,e,.019,.044,.256,'Fer')
        g.bloc(P(.022,.083,1.438+i*.119),d,e,.228,.044,.019,'Fer')
    for i in range(4):
        g.tige(P(-.05+i*.048,.09,1.327),P(-.05+i*.048,.09,1.55),.006,'Fer')


def basse(a,mats):
    # Trois fronts bâtis et un mur de soutènement déjà en place.
    # Le versant brut montait au-dessus de l'appui de 008 (12,117 m).
    R=Repere(76.4281,-73.3616,.622696,-.782464)
    d,e=R.d,R.e
    a.prisme('Versants et grève du Mont',
             [R(x,y,0) for x,y in ((-1.15,-.05),(3.93,-.05),(3.412,4.60),(-1.15,3.804))],
             9.6,18.28)
    z0=11.581
    z1=13.541
    def haut(x,y):
        return z1+.012*(1.014-y)
    def bas(x,y):
        return z0-.009*(y-1.014)
    g=Lot(a.coll,mats,'Cour en contrebas • deux niveaux et onze marches',701)
    paver(g,R,(-1.174,3.949,-.07,1.014),haut,9.42,.212)
    paver(g,R,(-1.174,3.844,1.014,4.638),bas,9.42,.196)
    # Parement sur la tranche du palier. Le revers est l'ancien mur de la voie.
    L=2.01
    for j in range(11):
        u=-.97
        while u<L-.002:
            v=min(u+g.u(.29,.61),L)
            if L-v<.153:
                v=L
            g.bloc(R((u+v)/2,1.046,z0+.167*(j+.5)),d,e,v-u-.007,.092,.159,g.choix(pierres),.005)
            u=v
    for i in range(6):
        g.bloc(R(-.717+i*.498,1.059,z1-.062),d,e,.492,.135,.112,'Granit',.005)
    huis(g,R,haut(3.245,.043))
    vol=1.96/11
    y=1.014
    giron=.247
    for j in range(10):
        h=z1-vol*(j+1)
        g.bloc(R(2.955,y+(j+.5)*giron,.5*(z0-.20+h-.081)),d,e,1.94,giron,h-(z0-.20)-.081,'Gneiss')
        g.bloc(R(2.929,y+(j+.5)*giron+.01,h-.048),d,e,1.987,giron+.026,.096,g.choix(pierres),.008)
    rail(g,R(-.736,1.008,z1),R(1.887,1.008,z1),.925,True)
    rail(g,R(2.019,y+.032,z1-vol),R(2.019,y+.032+9*giron,z1-10*vol),.905)
    for i in (-.19,2.86):
        grille(g,R(i,3.83,bas(i,3.83)+.008),d,e)
    g.former()
    b=Lot(a.coll,mats,'Cour en contrebas • corbeilles de grès',702)
    t=Lot(a.coll,mats,'Cour en contrebas • hortensias et retombées',703)
    for x,y,l,k in ((-.221,.40,.362,'Grès cuit'),(.131,.32,.206,'Argile'),(1.69,.347,.266,'Argile'),
                    (.84,1.541,.365,'Grès cuit'),(1.224,1.359,.247,'Argile'),
                    (1.681,3.799,.386,'Grès cuit')):
        h=haut(x,y) if y<1.014 else bas(x,y)
        p=pot(b,R(x,y,h-.005),l,k)
        hortensia(t,p,l*1.40,x<1.3)
    p=auge(b,R(-.481,2.334,bas(0,2.334)),e,d,1.78,.479,.46)
    for dx in (-.54,0,.565):
        hortensia(t,p+e*dx,t.u(.59,.81),False)
    vigne(t,p-.255*d,e,d,3.12,1.89)
    b.former()
    t.former()
    a.trajet('CO3',[R(2.69,y,z) for y,z in (
        (3.874,bas(2.69,3.874)),(3.64,bas(2.69,3.64)),(.908,z1),(.465,haut(2.69,.465)))],.746)
    a.vue('CO3','Les deux paliers entre les maisons 008 et 070',
          R(.509,3.651,15.366),R(1.084,.92,12.957),18,1.06,.014,'nacre')


def ruelle(a,mats):
    # R21. Entre le soubassement de 058 et les dalles de la ruelle du
    # Cimetière le terrain brut affleurait sur 0,20 à 0,60 m de large.
    R=Repere(74.4578,-60.2224,.4477,.8942)
    d,e=R.d,R.e
    def z(x):
        return 23.264+.076*x if x<6.25 else 23.966+.0949*x
    g=Lot(a.coll,mats,'Ruelle du Cimetière • revers et main courante',581)
    t=Lot(a.coll,mats,'Ruelle du Cimetière • feuillages au pied du mur',582)
    # Rives ajustées aux deux pentes. Un filet en retrait sépare les deux rangs.
    for deb,fin,n in ((.289,6.112,19),(7.557,13.774,20)):
        def bord(x):
            return .646-.026*x if x<6.25 else .719-.044*x
        for j in range(n):
            dx=(fin-deb)/n
            x=deb+j*dx
            for lo,hi,mat in [(-.009,.421,g.choix(pierres)),(.421,.554,'Gneiss'),(.554,1.028,g.choix(pierres))]:
                p=[]
                for dz,b in ((-.51,.002),(-.004,.003),(.001,.007)):
                    L=[]
                    for u,w,s in ((x+b,lo,1),(x+b,hi,-1),(x+dx-b,hi,-1),(x+dx-b,lo,1)):
                        y=w*bord(u)+b*s
                        L.append(R(u,y,z(u)+dz+(.019 if mat!='Gneiss' or hi!=.554 else .007)))
                    p.append(L)
                g.section(p,mat)
    # Barres, coudes et rosaces de la rampe reposent sur le parement.
    hauts=[(5.72,24.65),(6.03,24.66),(7.563,25.61),(7.92,25.63)]
    ligne=[R(x,.14,h) for x,h in hauts]
    for p,q in zip(ligne,ligne[1:]):
        g.tige(p,q,.025,'Fer',n=12)
    for p in ligne:
        g.tige(p-.142*e-.112*Z,p-.101*e-.112*Z,.053,'Fer',n=12)
        g.tige(p-.120*e-.112*Z,p-.112*Z,.012,'Fer')
        g.tige(p-.112*Z,p+.001*Z,.012,'Fer')
    # Quelques potées à l'écart du chemin et un pied de lierre palissé.
    for x,l in ((1.25,.399),(1.674,.268),(4.658,.35),(5.03,.211),(8.92,.262)):
        p=R(x,.32 if l>.31 else .215,z(x)-.009)
        q=pot(g,p,l,'Grès cuit' if x<4 else 'Argile')
        if x==1.25:
            olivier(t,q,1.478)
        else:
            hortensia(t,q,l*1.36,x<5.)
    # Bande de terre et de vivaces à la lisière des dalles, hors axe de marche.
    for deb,fin in ((1.44,5.898),(7.87,10.77)):
        n=round((fin-deb)/.24)
        for j in range(n):
            x=deb+(fin-deb)*j/n
            def bordure(u):
                return 2.136-.029*u if u<6.25 else 2.28-.046*u
            def appui(u):
                return 2.646-.070*u
            v=(fin-deb)/n
            P=[(x,bordure(x)),(x,appui(x)),(x+v,appui(x+v)),(x+v,bordure(x+v))]
            g.section([[R(u,y,z(u)+h) for u,y in P] for h in (-.47,-.049)],'Terreau')
            for i in range(6):
                u=x+v*g.u(.01,.99)
                y=g.u(bordure(u)+.02,appui(u)-.01)
                p=R(u,y,z(u)-.06)
                for k in range(11):
                    f=rayon(k*2.391)*g.u(.036,.129)+Z*g.u(.045,.246)
                    feuille(t,p,f,t.choix(('Buis','Amande','Laurier','Sauge')),.198)
            if j%4==2:
                p=R(x,(appui(x)+bordure(x))*.5,z(x)-.059)
                hortensia(t,p,t.u(.281,.404),j%3==1)
    g.former()
    t.palisser(R)
    t.former()
    # Trois tronçons V59 de la ruelle du Cimetière, d'un seul tenant.
    # Les deux derniers mètres au nord restent hors de ce cadre de vérification.
    a.trajet('CO4',[R(*p) for p in ((.812,1.329,23.324),(2.801,1.283,23.487),
        (4.842,1.235,23.640),(6.119,1.206,23.733),(7.524,1.148,24.692),
        (9.792,1.045,24.896),(11.777,.955,25.085),(12.344,.929,25.14))],.74)
    a.vue('CO4','La ruelle du Cimetière au pied de la maison 058',
          R(.441,1.872,24.927),R(6.222,.961,25.228),19,.48,.012,'nacre')


def dessoucher(a):
    """Retirer les seules implantations GN du versant qui a été décaissé."""
    import bmesh
    haute=Repere(69.2876,-65.845,.739476,.673183)
    basse=Repere(76.4281,-73.3616,.622696,-.782464)
    def dans(p):
        if 10 < p.z < 18.4:
            q=p-basse.p
            x,y=q.dot(basse.d),q.dot(basse.e)
            return -.91<x<3.86-.109*y and -.03<y<3.95+.174*x
        if 22.18 < p.z < 23.6:
            q=p-haute.p
            return -5.94<q.dot(haute.d)<5.94 and -.04<q.dot(haute.e)<2.35
        return False
    return retirer_plantations(a,dans)

def retirer_plantations(a,dans):
    import bmesh
    retrait={}
    # Repartir du nom d'origine si Tiphaine a déjà localisé le nuage.
    for nom in a.anciens:
        ob=a.obj(nom)
        if ob is None or ob.type!='MESH' or len(ob.data.polygons) or len(ob.data.edges):
            continue
        if not nom.startswith(('Estran • Jardins','Estran • Prairies','Broussailles',
                                  'Graminées','Fougères','Bas-côtés • brins')):
            continue
        mat=ob.matrix_world.copy()
        if not any(dans(mat@v.co) for v in ob.data.vertices):
            continue
        ma=a.local(nom).data
        bm=bmesh.new()
        bm.from_mesh(ma)
        pts=[v for v in bm.verts if dans(mat@v.co)]
        retrait[nom]=len(pts)
        bmesh.ops.delete(bm,geom=pts,context='VERTS')
        bm.to_mesh(ma)
        bm.free()
        ma.update()
    return retrait


def construire(a):
    mats=palette()
    haute(a,mats)
    basse(a,mats)
    ruelle(a,mats)

    return dict(implantations_retirees=dessoucher(a))
