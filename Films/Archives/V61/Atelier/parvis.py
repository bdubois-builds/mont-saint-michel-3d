"""Saint-Pierre, le passage du chevet et la ruelle du Cimetière.

P320, P321, P330 (Bourg-V59/References) éclairent le porte-affiches, le
soubassement et les baies. La composition des feuilles est un dessin libre,
sans publicité ni horaire supposé. Les plantations sont des hypothèses.
"""
from math import sin, cos, pi
import bpy
from mathutils import Vector as V
from cours import Lot, Repere, X, Y, Z, rayon, feuille, pot, hortensia

U=V((.99371,-.112,0))
W=Z.cross(U)

def P(u,v,z):
    return V((95.112,-4.635,z))+U*u+W*v


def palette():
    m={k.name.split(' • ')[-1]:k for k in bpy.data.materials
       if k.name.startswith('V60 • Cours • ')}
    for cle,c in {
        'Aluminium':(.52,.547,.547),'Ciel':(.176,.395,.55),
        'Prusse':(.027,.075,.144),'Crème':(.806,.77,.659),
        'Écume':(.767,.814,.822),'Miel':(.722,.411,.071),
        'Mer':(.059,.187,.263),'Brique':(.416,.073,.036),
        'Feutre':(.12,.173,.165),'Vitre':(.64,.7,.72)
    }.items():
        a=bpy.data.materials.new('V61 • Rue • '+cle)
        a.diffuse_color=(*c,1)
        a.use_nodes=True
        m[cle]=a
        t=a.node_tree
        b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=(*c,1)
        b.inputs['Roughness'].default_value=.74
        if cle=='Aluminium':
            b.inputs['Metallic'].default_value=.77
            b.inputs['Roughness'].default_value=.36
        if cle=='Vitre':
            # Une seule lame fine, un reflet faible. Pas de réfraction épaisse.
            b.inputs['Roughness'].default_value=.145
            b.inputs['Metallic'].default_value=1
            mix=t.nodes.new('ShaderNodeMixShader')
            mix.inputs[0].default_value=.106
            mix.location=(490,280)
            tr=t.nodes.new('ShaderNodeBsdfTransparent')
            tr.location=(160,470)
            out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
            out.location=(720,280)
            t.links.new(tr.outputs[0],mix.inputs[1])
            t.links.new(b.outputs[0],mix.inputs[2])
            t.links.new(mix.outputs[0],out.inputs[0])
    return m


class Rue(Lot):
    def __init__(self,a,m,nom,seed):
        super().__init__(a.coll,m,nom,seed)
        self.nom='V61 • '+nom

    def former(self):
        o=super().former()
        if 'V60_origine' in o:
            del o['V60_origine']
        o['V61_origine']='Cotes du bâti V60 • détail interprété'
        return o


def panneau(a,m):
    # La boîte précédente descendait sous le palier. En retirer exactement
    # les quatre solides, en gardant les dalles, le mur et les deux fenêtres.
    n=a.couper('Saint-Pierre • Parvis et fenêtres jumelles',P(2.667,16.72,24.04),
               U,W,(.081,1.508,.914))
    if not n:
        raise ValueError('Porte-affiches V60 absent')
    g=Rue(a,m,'Parvis • vitrine et annonces',613)
    # x croît à droite lorsqu'on regarde le panneau. Face vers le portail.
    def q(x,y,j):
        return P(2.64+j,16.708+x,24.218+y)
    def piece(x,y,l,h,j,b,k):
        g.bloc(q(x,y,j),W,U,l,b,h,k)
    piece(0,0,1.534,.702,.008,.017,'Zinc')
    piece(0,0,1.513,.68,.019,.006,'Feutre')
    for s in (-1,1):
        piece(s*.756,0,.025,.708,.022,.044,'Aluminium')
        piece(0,s*.341,.749*2,.026,.021,.045,'Aluminium')
        piece(0,s*.326,1.48,.006,.036,.006,'Fer')
        piece(s*.741,0,.005,.659,.036,.006,'Fer')
        for h in (-.263,.263):
            g.tige(q(s*.756,h,.043),q(s*.756,h,.048),.0045,'Zinc',n=9)
        piece(-.763,s*.179,.016,.077,.022,.029,'Zinc')
    g.tige(q(.755,0,.043),q(.755,0,.052),.009,'Zinc',n=14)
    piece(.755,0,.002,.010,.052,.001,'Fer')
    g.face([q(x,y,.035) for x,y in ((-.743,-.33),(.743,-.33),(.743,.33),(-.743,.33))],'Vitre')

    # Affiches illustrées. Chaque couleur est une découpe dans le plan.
    def affiche(x,y,w,h,fond,encre,ton,accent,mont,colonnes,angle):
        d=cos(angle)*W+sin(angle)*Z
        e=cos(angle)*Z-sin(angle)*W
        p=q(x,y,.023)
        def point(u,v,j):
            return p+(u-.5)*w*d+(v-.5)*h*e+j*.00045*U
        def rect(u,v,l,b,k,j=2):
            g.face([point(u+i*l,v+c*b,j) for i,c in ((0,0),(1,0),(1,1),(0,1))],k)
        rect(0,0,1,1,fond,0)
        rect(.052,.856,.896,.011,accent)
        rect(.085,.906,.596,.037,encre)
        rect(.718,.909,.193,.028,ton)
        haut=.794
        if mont:
            rect(.049,.412,.902,.407,ton,1)
            g.face([point(.745+.068*cos(i*pi/11),.719+.068*w/h*sin(i*pi/11),2)
                    for i in range(22)],accent)
            # Silhouette du Mont dans la baie, dessinée sans image externe.
            profil=[(.05,.452),(.15,.48),(.16,.51),(.31,.547),(.31,.574),
                    (.412,.597),(.412,.65),(.502,.65),(.511,.69),(.528,.795),
                    (.545,.69),(.557,.65),(.63,.65),(.63,.63),(.661,.63),
                    (.661,.568),(.722,.521),(.86,.505),(.89,.465),(.95,.458)]
            for (l,a0),(r,a1) in zip(profil,profil[1:]):
                if r>l:
                    g.face([point(u,v,3) for u,v in ((l,.442),(r,.442),(r,a1),(l,a0))],encre)
            for i in range(6):
                rect(.43+i*.031,.602,.012,.024,ton,4)
            for i in range(4):
                rect(.073+i*.207,.431,.178,.005,accent,4)
            haut=.36
        for i in range(colonnes):
            l=.89/colonnes
            for j in range(int(haut/.032)-1):
                v=haut-j*.032
                if j%7==0:
                    rect(.054+i*l,v,l*.66,.015,accent)
                elif j%7!=6:
                    u=.054+i*l
                    for _ in range(6):
                        taille=g.u(.083,.162)*l
                        rect(u,v,taille,g.u(.004,.008),encre)
                        u+=taille+.023*l
                        if u>.054+(i+.738)*l:
                            break
        for s in (-1,1):
            b=point(.5+s*.444,.964,3)
            g.tige(b-.003*U,b+.002*U,.005,'Aluminium',n=10)
    affiche(-.535,.059,.334,.457,'Prusse','Crème','Ciel','Miel',True,1,-.012)
    affiche(-.183,.089,.30,.381,'Écume','Prusse','Ciel','Mer',True,1,.017)
    affiche(-.186,-.197,.294,.163,'Crème','Mer','Brique','Prusse',False,1,.008)
    affiche(.195,.008,.395,.56,'Crème','Prusse','Brique','Mer',False,2,.002)
    affiche(.556,.096,.27,.37,'Brique','Écume','Mer','Miel',True,1,-.019)
    affiche(.546,-.189,.238,.157,'Écume','Prusse','Mer','Brique',False,1,.012)
    # Soupirail sous la vitrine, visible au bas de P321.
    piece(.245,-.535,.373,.095,.001,.006,'Suie')
    for i in range(4):
        piece(.245,-.57+i*.023,.374,.009,.009,.016,'Zinc')
    for x in (.059,.251,.431):
        piece(x,-.535,.008,.102,.012,.018,'Fer')
    g.former()
    return n


def portail(a,m):
    # Le larmier extérieur s'arrêtait en V=15,556. À la clef, le nu du
    # tympan est en V=15,470, d'où 86 mm de vide derrière le bandeau.
    # Reprendre sa face arrière. Le profil et les voussoirs restent en place.
    o=a.local('Saint-Pierre • Nef, bas-côtés et portail')
    M=o.matrix_world
    inv=M.inverted()
    origine=P(0,0,0)
    points=0
    for v in o.data.vertices:
        p=M@v.co
        x=(p-origine).dot(U)
        y=(p-origine).dot(W)
        if 3.24<x<5.46 and 26.24<p.z<27.11 and abs(y-15.556)<.0004:
            v.co=inv@(p+W*(15.464-y))
            points+=1
    if not points:
        raise ValueError('Larmier de Saint-Pierre non trouvé')
    o.data.update()
    g=Rue(a,m,'Porche • larmier et panonceau sur pied',619)
    # Deux petits tores continus, sur la tranche existante. Les deux
    # retours horizontaux se lisent sur la photographie P320.
    for decal,r,k in ((.023,.018,'Taille'),(-.016,.011,'Gneiss')):
        def tore(i):
            t=pi*i/48
            return P(4.35+(.98+decal)*cos(t),15.664,26.302+(.748+decal)*sin(t))
        for i in range(48):
            g.tige(tore(i),tore(i+1),r,k,n=10)
        for i,s in ((0,1),(48,-1)):
            g.tige(tore(i),tore(i)+s*U*(.106-decal),r,k,n=10)
    # Panonceau sur pied en retrait à l'angle du palier (P321).
    d=(.69*U-.724*W).normalized()
    e=Z.cross(d)
    b=P(2.864,15.768,23.795)
    g.bloc(b+.008*Z,d,e,.159,.144,.024,'Fer',.004)
    g.bloc(b+.195*Z,d,e,.048,.048,.356,'Zinc',.004)
    for i in (-1,1):
        for j in (-1,1):
            c=b+.059*i*d+.05*j*e+.018*Z
            g.tige(c,c+Z*.011,.009,'Zinc',n=6)
    q=b+.58*Z
    g.bloc(q,d,e,.208,.044,.477,'Fer',.003)
    g.bloc(q+.023*e,d,e,.182,.004,.451,'Crème')
    g.bloc(q+.025*e+.179*Z,d,e,.147,.002,.034,'Mer')
    for i in range(18):
        l=g.u(.103,.146)
        if i%6!=5:
            g.bloc(q+.025*e+Z*(.121-i*.017)-d*(.145-l)*.5,d,e,l,.002,.003,'Suie')
    g.former()
    return points


def socle(a,m):
    nom='Statue du parvis • socle de granit'
    m['Taille']=a.obj(nom).material_slots[0].material
    g=Rue(a,m,'Jeanne d’Arc • socle de granit à pans coupés',614)
    # Ne toucher ni à la hauteur d'assise du bronze ni à son orientation.
    def lit(l,b,pan,z):
        return [V((102.46+x,10.62+y,z)) for x,y in
                ((-l+pan,-b),(l-pan,-b),(l,-b+pan),(l,b-pan),
                 (l-pan,b),(-l+pan,b),(-l,b-pan),(-l,-b+pan))]
    g.section([lit(*c) for c in ((.423,.386,.061,23.79),(.423,.386,.061,23.828),
                                 (.411,.374,.056,23.842),(.411,.374,.056,24.302),
                                 (.383,.346,.052,24.337),(.379,.342,.052,24.34))],'Taille')
    g.section([lit(.337,.306,.05,z) for z in (24.339,24.35)],'Mortier')
    a.retirer(nom)
    g.former()


R=Repere(74.4578,-60.2224,.4477,.8942)


def doublons(a):
    """Deux anciens rubans restent sous chaque fusion de la V40.

    Limiter la coupe aux tronçons entièrement repris, entre les retours.
    Garde le parement rapporté côté rue et les maçonneries de support V40.
    Les deux murets conservés donnent en particulier le niveau des couvertines.
    """
    for nom in ('Murs • 089.0 • M14','Murs • 002.0 • Grande Rue'):
        if not a.obj(nom) or a.obj(nom).hide_render:
            raise ValueError('Vérifier le mur porteur '+nom)
    return a.decoupes('Murets, terrasses et garde-corps',[
        (V((101.241,-12.317,13.12)),X,Y,(1.515,13.49,26.7)),
        (R(9.985,2.308,13.74),R.d,R.e,(6.618,1.468,27.72))])


def fougere(g,p,h):
    """Frondes arquées. Pennes alternes, plus courtes à l'extrémité."""
    for i in range(8):
        a=i*2.4+g.u(-.37,.37)
        d=rayon(a)
        e=Z.cross(d)
        l=h*g.u(.42,.94)
        v=h*g.u(.63,1.32)
        mat=g.choix(('Amande','Laurier','Laurier','Sauge','Lierre'))
        def fronde(t):
            return p+d*l*t**1.47+Z*(v*t-.842*l*t*t)
        for j in range(9):
            g.tige(fronde(j/9),fronde((j+1)/9),h*.0066,'Buis',fin=h*.0042,n=4)
            if not j:
                continue
            for s in (-1,1):
                t=(j+(.47 if s>0 else .13))/9
                b=fronde(t)
                f=(e*s+d*.43+Z*(.27-.66*t))*h*(.027+.139*sin(pi*t))
                feuille(g,b,f,mat,.184)


def sente(a,m):
    # Relever sur le versant réel V60 un pied de fougère entre les deux
    # niveaux, sans franchir le bord intérieur du muret (X >= 100,62).
    g=Rue(a,m,'Chevet • fougères et vivaces du talus',615)
    o=a.obj('Versants et grève du Mont')
    inv=o.matrix_world.inverted()
    def sol(x,y):
        hit,q,_,_=o.ray_cast(inv@V((x,y,27)),inv.to_3x3()@(-Z))
        if not hit:
            raise ValueError('Talus du chevet introuvable')
        p=o.matrix_world@q
        if not 22.5<p.z<25.5:
            raise ValueError('Altitude du talus '+str(p))
        return p-.014*Z
    # Les fougères suivent les irrégularités du talus et laissent apparaître
    # des portions de roche nue sous les murs du cimetière.
    for i in range(65):
        y=-18.45+i*.136+g.u(-.05,.055)
        x=100.438+.046*sin(i*.82)+g.u(-.047,.045)
        p=sol(x,y)
        if i%4==0:
            fougere(g,p,g.u(.221,.36))
        for j in range(19):
            d=rayon(j*2.398)
            feuille(g,p,d*g.u(.059,.169)+Z*g.u(.075,.248),
                    g.choix(('Sauge','Buis','Amande','Laurier')),.161)
        if i%5==2:
            # Fines hampes à petites fleurs blanc crème.
            for k in range(4):
                q=p+Z*g.u(.186,.37)+rayon(k*2.38)*g.u(.02,.08)
                g.tige(p,q,.0019,'Buis',n=4)
                for j in range(6):
                    t=rayon(j*pi/3)
                    b=q+t*.021+Z*g.u(.004,.015)
                    g.tige(q,b,.0014,'Sauge',n=3)
                    for f in range(4):
                        feuille(g,b,rayon(f*pi/2)*.009+.005*Z,'Nacre',.46)
    g.former()


def bandeau(g,p,d,e,l):
    # Petit profil à ressauts et larmier, adossé sous un appui existant.
    # p est le milieu de la baie sur le nu du mur, à la sous-face de l'appui.
    for bas,haut,saillie,retrait,k in [
        (-.084,-.061,.044,.055,'Gneiss'),(-.061,-.024,.065,.039,'Granit'),
        (-.024,.002,.09,.021,'Grès')]:
        g.bloc(p+.5*(bas+haut)*Z+(.5*saillie-.003)*e,d,e,
               l-2*retrait,saillie+.009,haut-bas,k,.004)


def jardiniere(g,t,p,d,e):
    """Console de fer, bac en terre cuite et courtes retombées de lierre."""
    def q(x,y,z):
        return p+x*d+y*e+z*Z
    for s in (-1,1):
        x=.297*s
        g.bloc(q(x,.051,-.109),d,e,.034,.138,.037,'Fer',.004)
        g.bloc(q(x,.182,-.088),d,e,.027,.201,.024,'Fer',.003)
        g.bloc(q(x,.284,-.016),d,e,.024,.019,.164,'Fer',.003)
        g.tige(q(x,.073,-.116),q(x,.254,-.092),.009,'Fer')
        g.tige(q(x,.286,.041),q(x,.303,.041),.008,'Zinc',n=10)
    g.bloc(q(0,.294,.041),d,e,.786,.016,.022,'Fer',.003)
    for z,h,l,w,k in [(-.02,.112,.713,.154,'Grès cuit'),
                                     (.056,.041,.747,.185,'Argile'),
                                     (.079,.01,.699,.148,'Terreau')]:
        g.bloc(q(0,.188,z),d,e,l,w,h,k,.004)
    for i in range(7):
        b=q(.097*(i-3),.19,.08)
        if i in (1,3,5):
            hortensia(t,b,t.u(.126,.168),False)
        else:
            for j in range(6):
                h=t.u(.111,.285)
                v=b
                for k in range(1,10):
                    u=k/9
                    w=b+e*(.152*min(u*2.98,1)+.021*sin(3*u))+Z*(.113*sin(4*u)-h*u*u)
                    w+=d*(j-3)*.033*u
                    t.tige(v,w,.0028,'Buis',n=4)
                    for r in (-1,1):
                        feuille(t,w,r*d*t.u(.023,.051)+e*.019+Z*t.u(-.029,.034),
                                t.choix(('Lierre','Buis','Laurier')),.53)
                    v=w


def logis(a,m):
    g=Rue(a,m,'Maisons 017 et 058 • appuis et ferrures',616)
    t=Rue(a,m,'Maison 017 • lierre et fleurs blanches',617)
    # 017, deux pans de la maison formant un léger angle devant le chevet.
    for x,y,dx,h in [(102.9098,-16.307,-.02078,24.7915),(102.855,-13.665,-.02078,24.7915),
                     (102.955,-11.115,.10386,24.7953),(103.210,-8.658,.10386,24.7953)]:
        d=V((dx,1,0)).normalized()
        e=Z.cross(d)
        b=V((x,y,h))
        bandeau(g,b,d,e,1.526)
        if y==-13.665:
            # Le fer s'ancre dans la tranche de l'appui, hors du gabarit piéton.
            jardiniere(g,t,b+.157*Z,d,e)
        else:
            # Goujons de maintien de la grille aux deux jambages de granit.
            for s in (-1,1):
                for dz in (.222,1.483):
                    q=b+s*.586*d+dz*Z
                    g.tige(q+.055*e,q+.134*e,.028,'Fer',n=12)
                    g.tige(q+.133*e,q+.144*e,.015,'Zinc',n=6)
    # 058. Cinq baies en gradin au-dessus de l'escalier et de la rampe.
    for i in range(5):
        x=1.914+i*2.6846
        bandeau(g,R(x,.00040*x,25.9883),R.d,R.e,1.724)
    # Deux tirants traversant la maçonnerie entre les baies.
    for x in (3.254,8.624):
        p=R(x,.004,26.382)
        b=p+R.e*.047
        g.tige(p-R.e*.055,b,.045,'Fer',n=14)
        g.tige(b,b+R.e*.031,.03,'Zinc',n=6)
        d=R.d*.059+Z*.221
        g.tige(b-d,b+d,.017,'Fer',n=7)
        for s in (-1,1):
            g.tige(b+s*d-Z*.011,b+s*d+Z*.011,.024,'Fer',n=9)
    g.former()
    t.former()


def solin(a,m):
    # Derrière le parapet bas de la ruelle, raccord au plomb existant sur 015.
    # La largeur entre le nu et la rive croît de 6 à 11 cm en montant.
    g=Rue(a,m,'Ruelle du Cimetière • chéneau et relevé de rive',618)
    def profil(x):
        y=2.954-.07233*x
        v=3.005-.06034*x
        z=23.979+.0315*x
        return [R(x,j,z+k) for j,k in ((y-.012,.116),(y+.007,.116),
                (y+.007,.046),(y+.019,.022),(v-.012,.022),(v,.042),(v+.005,.095))]
    for i in range(7):
        l=2.347+i*.585
        h=l+.585
        A,B=profil(l),profil(h)
        for k in range(len(A)-1):
            g.face([A[k],A[k+1],B[k+1],B[k]],'Zinc')
            if i>0:
                g.tige(A[k],A[k+1],.004,'Zinc',n=6)
        g.tige(A[1],B[1],.005,'Zinc',n=7)
    g.former()


def abside(a,m):
    # P316. Le vitrail et le granite alentour sont déjà en place.
    # Au-dessous de l'appui, la saillie porte les deux lancettes. Les
    # pierres du bandeau sont plus sombres que celles des jambages.
    g=Rue(a,m,'Saint-Pierre • glacis des lancettes et descente',620)
    pierre=m['Gneiss'].copy()
    pierre.name='V61 • Saint-Pierre • gneiss exposé au ruissellement'
    m['Humide']=pierre
    t=pierre.node_tree
    rampe=next(n for n in t.nodes if n.type=='VALTORGB')
    r=rampe.color_ramp
    r.elements[0].color=(.045,.043,.031,1)
    r.elements[1].color=(.427,.409,.37,1)
    r.elements.new(.461).color=(.114,.101,.077,1)
    r.elements.new(.625).color=(.196,.175,.134,1)
    # Assises décalées. Retrait progressif derrière la pente du glacis.
    lits=[(24.998,25.087,1.486,1.45,3.237,5.534,5),
          (25.087,25.318,1.467,1.45,3.26,5.51,6),
          (25.318,25.551,1.452,1.495,3.263,5.506,5),
          (25.551,25.808,1.484,1.531,3.297,5.473,6),
          (25.01,25.126,1.601,1.643,5.51,6.19,2),
          (25.01,25.126,1.714,1.746,6.19,6.586,1),
          (25.01,25.126,1.714,1.746,7.654,7.97,1)]
    for z0,z1,v,w,x0,x1,n in lits:
        x=x0
        for i in range(n):
            y=x1 if i==n-1 else x0+(i+1)*(x1-x0)/n+g.u(-.069,.063)
            retrait=g.u(-.009,.009)
            def lit(z,u,b):
                return [P(j,k,z) for j,k in ((x+b,u+retrait),(y-b,u+retrait),
                        (y-b,1.94),(x+b,1.94))]
            g.section([lit(z0,v+.005,.009),lit(z0+.008,v,.003),
                       lit(z1-.009,w,.003),lit(z1,w+.007,.009)],'Humide')
            x=y
    # Coude qui dégage le glacis et rejoint la retombée du contrefort.
    chemin=[(3.136,1.73,28.659),(3.136,1.707,28.41),(3.136,1.707,25.168),
            (3.142,1.673,25.052),(3.29,1.553,24.898),(3.306,1.55,24.79),
            (3.306,1.55,23.498)]
    L=[P(*p) for p in chemin]
    for p,q in zip(L,L[1:]):
        u=(q-p).normalized()
        g.tige(p-.014*u,q-.014*u,.051,'Zinc',n=16)
        g.tige(q-.085*u,q+.009*u,.055,'Zinc',n=16)
    for x,y,w,hs in [(3.136,1.707,1.81,(28.227,26.968,25.324)),
                     (3.306,1.55,1.655,(24.55,23.732))]:
        for h in hs:
            q=P(x,y,h)
            g.tige(q,P(x,w+.038,h),.015,'Fer',n=8)
            g.tige(q-.019*Z,q+.019*Z,.057,'Fer',n=16)
    g.former()


def construire(a):
    m=palette()
    nb=panneau(a,m)
    socle(a,m)
    scellements=portail(a,m)
    doubles=doublons(a)
    sente(a,m)
    logis(a,m)
    solin(a,m)
    abside(a,m)
    return dict(points_larmier=scellements,faces_ancienne_vitrine=nb,affiches=6,faces_anciens_murets=doubles,
                appuis=9,tirants=2,fougeres=17,pierres_glacis=26)
