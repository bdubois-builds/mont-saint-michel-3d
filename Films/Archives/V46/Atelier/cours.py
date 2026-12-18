"""Jardin haut et courette du degré • repère local V45, altitude IGN69.
Les maçonneries, la végétation et les couvertures sont des maillages en mètres.
Les empreintes de dépose sont des modificateurs distincts, laissés réversibles.
"""
from maille import *
from math import sin,cos,pi,sqrt,atan2,hypot
from random import Random
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely import constrained_delaunay_triangles
COL="V46 • Jardin haut et cour du degré"
SCAN="Merveille"
LOGIS="Châtelet et logis"
ABB="Tribunes et bâtiments monastiques"
OUEST="V45 • 13 · Retour de la Merveille"
CAP="V45 • 09 · Chaperon rampant"
TESTS=(SCAN,LOGIS,ABB,OUEST,CAP)
RETOUR='V44 • 10 · Raccord au logis ouest'
NOMS=("Soutènement du jardin","Chaînes, trois contreforts et glacis","Parapet et couvertines","Allées en sable stabilisé","Margelle, cuvelage et eau","Terre et bordures des carrés","Buis taillés et haie basse","Simples et fleurs","Charpente de l’arbre","Couronne et feuilles","Mur des logis et corniche","Baies et menuiseries","Toit du logis et souche","Tourelle et épi","Pignon de la Merveille","Porte et verrières du pignon","Palier tournant et emmarchement","Courette et dalles de granit","Banquettes végétales","Appentis et ardoises","Larmier, descentes et grille","Raccords du degré")
C=1/sqrt(1+.22**2)
def xy(u,d):return 44+(d-.22*u)*C,21+(u+.22*d)*C
def pt(u,d,h):return (*xy(u,d),h)
def ud(x,y):return (y-21-.22*(x-44))*C,(x-44+.22*(y-21))*C
def front(u):return -6.87-.087*u
def nord(d):return 3.42+.096*d
def sud(d):return -10.52-.336*d
def ouest(u):return -10.271+.105*u
def bord(u):return -5.151-.104*u
def toit(u,d):return 59.855+1.108*u+.113*d
def caler(scene):
    result={}
    for n in TESTS:
        o=scene.objects[n];me=o.data
        assert not me.library and not o.library and MASQUE not in o.modifiers
        v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
        m=np.array(o.matrix_world);x,y,z=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3]).T
        u,d=ud(x,y)
        if n in (CAP,OUEST):
            # Chaque prisme possède ses boucles propres. Déposer uniquement
            # le muret qui fermait le virage et les huit pans de la V45.
            k=np.zeros(len(v)//3,bool)
            for face in me.polygons:
                j=list(face.vertices)
                a=u[j];p=d[j];b=p-bord(a)
                if n==CAP:
                    ok=min(a)>2.7 and max(b)<-1.32
                else:
                    ok=(min(a)>2.65 and max(a)<4.6 and max(b)<-1.29) or (min(a)>5.57 and max(a)<8.26 and min(z[j])>65.80 and max(p)<-3.31 and min(p)>-6.26)
                if ok:k[j]=True
        else:
            # Les trois bords anciens ne suivent pas la même découpe.
            # Garder les absidioles, les toits hauts et le fût de la tour.
            k=(u>sud(d)-.42)&(u<nord(d)+.07)&(d> -17.96)&(d< -5.04)&(z>60)&(z<74.35)
            k|=(u>-8.55)&(u<-.76)&(d> -11.85)&(d< -3.08)&(z>64.5)&(z<79.56)&(u>sud(d)-.75)
            k|=(u>1.7)&(u<10.15-.101*(d+10))&(d>ouest(u)-.11)&(d< -3.24)&(z<79.05)&(z>60)
            k|=(u>2.52)&(u<9.99)&(d> -6.6)&(d< -2.43)&(z<69.98)&(z>60)
            k|=(u>2.15)&(u<10.12)&(d>ouest(u)-.12)&(d< -9.31)&(z>65)&(z<79.41)
            k|=(u> -10.53)&(u< -3.7)&(d> -7.39)&(d< -1.62)&(z>60)&(z<75.86)
            k|=(u> -9.25)&(u< -6.4)&(d> -2.2)&(d<.38)&(z>69.85)&(z<77.36)
            k|=(d> -12.85)&(d<2.04)&(u>sud(d)-.87)&(u<sud(d)+1.43)&(z>62)&(z<76.85)
            k|=(u> -6.56)&(u< -4.62)&(d> -1.78)&(d<-.44)&(z>73.371)&(z<75.89)
            k|=(u> -5.89)&(u<2.84)&(d> -17.72)&(d< -6.057)&(z>73.875)&(z<76.571)&(u>sud(d)+.36)
            k|=(u>1.46)&(u<3.375-.102*(d+10))&(d> -18.099)&(d< -9.54)&(z<78.89)&(z>65)
            k|=(d> -12.71)&(d<1.88)&(u>sud(d)-2.834)&(u<sud(d)+.06)&(z>75.121)&(z<79.29)
            k|=(d> -12.77)&(d< -1.378)&(u>sud(d)-5.349)&(u<sud(d)+.094)&(z>76.655)&(z<82.87)
            k|=((d+7.09)**2+(u+8.064)**2<.694**2)&(z>76.04)&(z<81.283)
            k|=(u> -6.62)&(u< -5.675)&(d> -15.37)&(d< -12.829)&(z>72.859)&(z<74.422)
            k|=(u>2.89)&(u<9.726)&(d>ouest(u)-.305)&(d< -5.488)&(z>62)&(z<79.229)
        ids=np.flatnonzero(k).tolist()
        assert ids,n
        g=o.vertex_groups.new(name=MASQUE);g.add(ids,1.,'REPLACE')
        mod=o.modifiers.new(MASQUE,'MASK');mod.vertex_group=MASQUE;mod.invert_vertex_group=True
        result[n]=len(ids)
    return result
TAILLE="Châtelet  •  Assises et encorbellement"
ECHELLE[TAILLE]=.541
def matiere(n,c,fine,grain=.012,rug=.84):
    # Coordonnées objet métriques, variation lente, granulométrie et relief.
    m=bpy.data.materials.new("V46 • "+n);m.diffuse_color=(*c,1);m.use_nodes=True
    g=m.node_tree;sh=g.nodes.get("Principled BSDF");sh.inputs['Roughness'].default_value=rug
    def node(t,x,y):
        p=g.nodes.new('ShaderNode'+t);p.location=(x,y);return p
    xyz=node('TexCoord',-1050,50)
    def noise(scale,y):
        p=node('TexNoise',-800,y);p.inputs['Scale'].default_value=scale;p.inputs['Detail'].default_value=4
        g.links.new(xyz.outputs['Object'],p.inputs['Vector']);return p.outputs[0]
    color=node('ValToRGB',-460,330)
    for e,v,t in zip(color.color_ramp.elements,[.22,.78],[.52,1.46]):
        e.position=v;e.color=(*[x*t for x in c],1.)
    g.links.new(noise(fine,330),color.inputs[0]);g.links.new(color.outputs[0],sh.inputs['Base Color'])
    if grain:
        b=node('Bump',-390,-50);b.inputs['Strength'].default_value=.48;b.inputs['Distance'].default_value=grain
        g.links.new(noise(65,-55),b.inputs['Height']);g.links.new(b.outputs[0],sh.inputs['Normal'])
    if n.startswith('Feuillage'):
        trans=node('BsdfTranslucent',-61,-790);g.links.new(color.outputs[0],trans.inputs['Color'])
        mix=node('MixShader',380,0);mix.inputs[0].default_value=.287
        g.links.new(sh.outputs[0],mix.inputs[1]);g.links.new(trans.outputs[0],mix.inputs[2])
        g.links.new(mix.outputs[0],g.nodes.get('Material Output').inputs[0])
    if n in ('Granit de la margelle','Grave ocre et sable'):
        g.nodes.get('Material Output').location=(615,0)
        mix=node('MixRGB',-209,436);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.76
        speck=node('ValToRGB',-480,670)
        for e,v,t in zip(speck.color_ramp.elements,[.377,.615],[.31,1.63]):
            e.position=v;e.color=(t,t,t,1)
        g.links.new(noise(82,692),speck.inputs[0]);g.links.new(speck.outputs[0],mix.inputs[2]);g.links.new(color.outputs[0],mix.inputs[1]);g.links.new(mix.outputs[0],sh.inputs['Base Color'])
    return m.name
def bloc(o,a,b,c,d,h,H,m=M_MOELLON):
    massif(o,[(a,c),(b,c),(b,d),(a,d)],h,H,m)
def massif(o,P,h,H,m):
    o.prisme([pt(u,d,h)for u,d in P],[pt(u,d,H)for u,d in P],m)
def plans(o,P,h,m):
    for q in constrained_delaunay_triangles(P).geoms:
        o.face([pt(u,d,h)for u,d in list(q.exterior.coords)[:-1]],m,vers=(0,0,1))
def bande(o,L,a,b,h,H,j,k,m=TAILLE):
    massif(o,[L(a,j),L(b,j),L(b,k),L(a,k)],h,H,m)
def tablette(o,L,a,b,h,H,j,k,m=TAILLE,biseau=.012):
    # Arêtes à chanfrein véritable. La cote H est celle du dessus fini.
    def suite(t,z):
        return [pt(*L(l,d),z) for l,d in [(a+t,j+t),(b-t,j+t),(b-t,k-t),(a+t,k-t)]]
    o.prisme(suite(0,h),suite(0,H-biseau),m,False)
    o.prisme(suite(0,H-biseau),suite(biseau,H),m,False)
    o.face(suite(0,h),m,vers=(0,0,-1));o.face(suite(biseau,H),m,vers=(0,0,1))
def anneau(o,u,d,z,Z,r,R,m,N=24,angle=0,bouchon=True):
    def tour(t,h):return [pt(u+t*cos(i*2*pi/N+angle),d+t*sin(i*2*pi/N+angle),h)for i in range(N)]
    o.prisme(tour(r,z),tour(R,Z),m,bouchon)
def tige(o,P,Q,r,R,m,n=8):
    a,b=Vector(pt(*P)),Vector(pt(*Q));axe=(b-a).normalized()
    i=axe.orthogonal().normalized();j=axe.cross(i)
    def ring(c,k):return [c+k*(i*cos(t*2*pi/n)+j*sin(t*2*pi/n))for t in range(n)]
    o.prisme(ring(a,r),ring(b,R),m,n!=3)
    if n==3:o.face(ring(b,R),m,vers=axe)
def ligne(a,b):return a,b
def construire(collection):
    rand=Random(4618);alea=rand.uniform;un=rand.choice
    objets=[Maille('V46 • %02d · %s'%(i+1,n))for i,n in enumerate(NOMS)]
    mur,chaines,couronne,sol,puits,carres,buis,fleurs,bois,feuilles,logis,baies,versant,cloche,pignon,verre,palier,cour,haies,ardoises,metal,appui=objets
    sable=matiere("Grave ocre et sable",(.228,.193,.157),3.26,.031)
    humus=matiere("Humus",(.075,.044,.021),3,.025)
    eau=matiere("Eau à l’ombre",(.024,.047,.043),3,.0004,.13)
    vert=[matiere('Feuillage '+str(i),co,6,.002) for i,co in enumerate([(.026,.084,.011),(.056,.125,.016),(.016,.059,.016),(.133,.219,.029),(.046,.159,.026),(.074,.191,.028),(.022,.087,.034),(.048,.132,.051)])]
    ardoise=[matiere('Schiste '+str(i),(.065*t,.081*t,.101*t),3.5,.0028,.57)for i,t in enumerate([.63,.79,.88,1,1.07,1.28])]
    botanique=[matiere(n,c,9,0)for n,c in [('Sauge',(.285,.18,.35)),('Achillée',(.76,.612,.29)),('Blanc cassé',(.74,.72,.588))]]
    # Le retour nord tourne de 5,5 degrés par rapport au logis.
    F=lambda u,t:(u,front(u)+t)
    N=lambda d,t:(nord(d)+t,d)
    S=lambda d,t:(sud(d)+t,d)
    O=lambda u,t:(u,ouest(u)+t)
    # Surface porteuse continue, réserve circulaire de la margelle.
    A=2.704;B=-8.528
    contour=Polygon([F(B,0),F(A,0),N(-17.99,0),(-1.895,-17.99),(-1.895,-17.22),(-4.58,-17.22),(-4.67,-15.162),(-6.55,-15.162),S(-12.55,-.18),S(-6.25,-.18)])
    wu,wd=-2.543,-11.954
    trou=Point(wu,wd).buffer(.426,quad_segs=8)
    plans(sol,contour.difference(trou),73.173,sable)
    for (u,d),(v,e) in zip(list(contour.exterior.coords),list(contour.exterior.coords)[1:]):
        mur.face([pt(u,d,60.974),pt(v,e,60.974),pt(v,e,73.173),pt(u,d,73.173)],M_MOELLON,loin=pt(-2,-11,69))
    for L,a,b in [(F,B,A),(N,-17.98,front(A)-.296)]:
        bande(mur,L,a,b,73.162,73.934,-.332,0)
        nb=round((b-a)/.664)
        for i in range(nb):
            l=a+i*(b-a)/nb;r=l+(b-a)/nb
            tablette(couronne,L,l,r-.004,73.92,74.063+alea(-.006,.006),-.377,.032)
    # Comprend les lits de pose et les dessus en glacis des trois contreforts.
    for t in [-6.094,-2.0,2.17]:
        a,b=t-.463,t+.463
        bande(chaines,F,a,b,61.014,71.645,-.124,.201,M_MOELLON)
        for j in range(25):
            z=65.357+j*.251
            for l,r in [(a-.012,a+.219+.107*(j%2)),(b-.21-.099*(j%2),b+.013)]:
                bande(chaines,F,l,r,z,z+.245,.138,.218+alea(0,.012))
        def glacis(u):return [pt(*F(u,p),z) for p,z in [(-.035,71.615),(.258,71.615),(.258,71.753),(-.035,72.038)]]
        chaines.prisme(glacis(a-.028),glacis(b+.028),TAILLE)
    for j in range(25):
        bande(chaines,F,A-.31-.19*(j%2),A+.009,67.675+j*.25,67.919+j*.25,-.217,.018)
    fer=matiere('Fer patiné',(.063,.035,.029),5,.002,.54)
    granit=matiere('Granit de la margelle',(.163,.132,.096),3.5,.014,.71)
    # La margelle repose sur un socle évasé. Les faces intérieures regardent
    # le puits. L'eau reste sous le plan du jardin.
    def tour(r,h):return [pt(wu+r*cos(t*pi/24),wd+r*sin(t*pi/24),h)for t in range(48)]
    profil=[(.686,73.136),(.676,73.269),(.60,73.315),(.592,73.727),(.612,73.748),(.619,73.793),(.668,73.835),(.699,73.912),(.746,73.929),(.748,73.993),(.717,74.022),(.445,74.022),(.426,73.993),(.419,73.754),(.42,72.122)]
    for j,((r,h),(R,H))in enumerate(zip(profil,profil[1:])):
        a=tour(r,h);b=tour(R,H)
        for i in range(48):
            k=(i+1)%48
            if j<11:puits.face([a[i],a[k],b[k],b[i]],M_TAILLE if j in (1,3,5,9,10)else granit,loin=pt(wu,wd,73.64))
            else:puits.face([a[i],a[k],b[k],b[i]],M_PAVE,vers=Vector(pt(wu,wd,h))-Vector(a[i]))
    anneau(puits,wu,wd,72.103,72.14,.445,.445,eau,32)
    # Portique à quatre montants, goussets, volutes et poulie suspendue.
    def ferR(a,b,r=.017):tige(puits,a,b,r,r,fer,8)
    for q in (-1,1):
        x=wu+q*.43
        for e in (-1,1):
            y=wd+e*.279
            for z,H,r in [(74.002,74.068,.059),(74.068,74.105,.043),(74.098,75.712,.023),(75.696,75.739,.038)]:
                anneau(puits,x,y,z,H,r,r,fer,8)
            ferR((x,y,75.208),(x-q*.268,y,75.681))
            ferR((x,y,75.423),(x,y-e*.249,75.677),.012)
            def curl(t):
                return x-q*(.183+.158*(1-.76*t)*cos(2*pi*t)),y,75.807+.123*(1-.76*t)*sin(2*pi*t)
            for j in range(18):ferR(curl(j/18),curl((j+1)/18),.011)
            ferR(curl(.5),(x,y,75.697),.011)
        ferR((x,wd-.298,75.697),(x,wd+.298,75.697),.021)
    for y in [wd-.279,wd+.279,wd]:
        ferR((wu-.461,y,75.686),(wu+.461,y,75.686),.022)
    ferR((wu,wd,75.68),(wu,wd,75.378))
    ferR((wu-.047,wd,75.417),(wu+.047,wd,75.417),.119)
    ferR((wu,wd+.112,75.417),(wu,wd+.112,73.012),.007)
    ferR((wu,wd-.112,75.417),(wu,wd-.112,75.094),.009)
    # Feuillage individualisé. Les coussins facettés servent de sous-bois.
    def feuille(o,x,y,z,taille,m):
        a=alea(0,2*pi);s,c=sin(a)*taille,cos(a)*taille;dz=taille*alea(-.49,.64)
        P=pt(x-c,y-s,z-dz);Q=pt(x+c,y+s,z+dz)
        o.face([P,pt(x+.53*s,y-.53*c,z+.36*taille),Q,pt(x-.53*s,y+.53*c,z-.36*taille)],m,vers=(0,0,1))
    def touffe(o,x,y,z,a,b,h,tons,n,taille=.041,f=2):
        if o==feuilles:
            # Ramilles légères et irrégulières, sans enveloppe opaque de houppier.
            for _ in range((n+9)//10):
                p=alea(0,2*pi);s=alea(-1.,1.);r=alea(.422,1.21)*sqrt(1-s*s)
                dx=a*cos(p)*r;dy=b*sin(p)*r;dz=h*s
                tige(o,(x,y,z),(x+dx,y+dy,z+dz),.005,.0021,M_BOIS,3)
                for j in range(10):
                    f=.207+j*.088;X=x+dx*f;Y=y+dy*f;Z=z+dz*f
                    feuille(o,X+alea(-.021,.021),Y+alea(-.021,.021),Z+alea(-.017,.017),taille*alea(.576,1.),un(tons))
            return
        m=un(tons);k=9
        last=[];scale=.67 if o==fleurs else .923
        for j in range(6):
            r=pi*(j/5-.5);g=cos(r)**(2/f);w=math.copysign(abs(sin(r))**(2/f),r)
            h0=[]
            for i in range(k):
                t=2*pi*i/k
                def L(t):return math.copysign(abs(t)**(2/f),t)*g*alea(.91,1.09)
                h0.append(pt(x+a*L(cos(t))*scale,y+b*L(sin(t))*scale,z+h*w*scale))
            if last:
                for i in range(k):
                    t=(i+1)%k
                    face=[last[i],last[t],h0[t],h0[i]]
                    if j==1:face.pop(1)
                    if j==5:face.pop()
                    o.face(face,m,loin=pt(x,y,z))
            last=h0
        for _ in range(n):
            t=alea(0,2*pi);r=alea(-.55,1.57);g=cos(r)**(2/f)
            def delta(v):return math.copysign(abs(v)**(2/f),v)*g*alea(.881,1.171)
            feuille(o,x+a*delta(cos(t)),y+b*delta(sin(t)),z+h*math.copysign(abs(sin(r))**(2/f),r),taille*alea(.67,1.36),un(tons))
    def haie(o,a,b,c,d,z,r=.163,H=.411):
        nb=math.ceil(hypot(c-a,d-b)/(.98*r))
        for j in range(nb):
            t=(j+.5)/nb
            touffe(o,a+(c-a)*t,b+(d-b)*t,z+H*.445,r,r,H*alea(.498,.588),[vert[0],vert[0],vert[1],vert[2],vert[4]],166,.04,2.533)
    # Laisser une circulation autour du puits. Les deux derniers parterres
    # sont raccourcis pour épouser le biais du mur sud.
    for u,d,l,w in [(.218,-14.72,1.59,2.465),(.42,-12.02,1.66,1.78),(.672,-9.54,1.79,2.13),(-2.266,-14.79,1.64,2.359),(-2.035,-9.488,1.71,2.02),(-4.135,-14.44,.885,1.21),(-4.851,-11.916,1.38,1.71),(-4.866,-9.505,1.86,2.009)]:
        a=u-l/2;b=u+l/2;c=d-w/2;e=d+w/2
        bloc(carres,a,b,c,e,73.14,73.214,humus)
        for x in [a,b]:haie(buis,x,c,x,e,73.18)
        for y in [c,e]:haie(buis,a+.12,y,b-.12,y,73.18)
        ton=un([vert[3:6],vert[5:],vert[:2]+vert[4:6]])
        m=un(botanique)
        for j in range(round(9*l*w)):
            x=alea(a+.19,b-.19);y=alea(c+.23,e-.23);h=alea(.14,.592)
            touffe(fleurs,x,y,73.2+h*.46,.189,.198,h*.613,ton,98,.052)
            if rand.random()<.19:
                for _ in range(4):
                    X=x+alea(-.1,.1);Y=y+alea(-.1,.1);Z=73.27+h+alea(.02,.2)
                    tige(fleurs,(x,y,73.211),(X,Y,Z),.007,.004,vert[1],4)
                    for _ in range(6):feuille(fleurs,X+alea(-.017,.017),Y+alea(-.017,.017),Z,.023,m)
    for s,e in [(-6.494,-1.744),(-1.184,2.089)]:
        haie(buis,*F(s,-.69),*F(e,-.69),73.146,.311,.574)
    haie(buis,*N(-15.99,-.61),*N(-7.77,-.61),73.155,.234,.42)
    # Arbre à port étalé du sud. Le relevé mesure le houppier, pas le
    # diamètre des branches. Garder une cime ajourée sur le puits.
    pied=(-5.366,-7.87,73.131);cime=(-5.269,-7.734,75.621)
    tige(bois,pied,cime,.134,.097,M_BOIS,12)
    ramification=[]
    for j in range(12):
        a=2*pi*(j+.047)/12;ray=alea(1.295,2.208)
        centre=(-4.951+ray*cos(a),-7.452+ray*sin(a),alea(76.102,77.412))
        ramification.append(centre)
        tige(bois,cime,centre,.061,.032,M_BOIS)
        for k in range(7):
            x,y,z=centre;t=a+k*2.38
            X=min(-1.958,x+cos(t)*alea(.39,1.036));Y=y+sin(t)*alea(.31,.954);Z=min(78.354,z+alea(.21,1.261))
            tige(bois,centre,(X,Y,Z),.027,.009,M_BOIS,5)
            touffe(feuilles,X,Y,Z,alea(.314,.558),alea(.326,.544),alea(.321,.542),[vert[0],vert[1],vert[3],vert[4],vert[5]],234,.059)
    # Les retours multiples dessinent les rameaux extérieurs et la cime.
    # Répartir les bouquets selon une grille de 62 cm, sans garder le nuage au rendu.
    from secteur import laser
    X,Y,Z,_,_,_=laser()
    U,V=ud(X,Y)
    k=(U> -7.728)&(U< -1.347)&(V> -10.64)&(V< -4.45)&(Z>76.067)&(Z<79.472)&(U>sud(V)+.462)
    P=np.stack((U[k],V[k],Z[k]),axis=1)
    _,indices=np.unique(np.floor(P/.62),axis=0,return_index=True)
    for x,y,z in P[indices]:
        cx,cy,cz=(cime[0]+(x-cime[0])*.74,cime[1]+(y-cime[1])*.74,cime[2]+(z-cime[2])*.67)
        pivot=min(ramification,key=lambda e:(e[0]-cx)**2+(e[1]-cy)**2+(e[2]-cz)**2)
        tige(bois,pivot,(cx,cy,cz),.018,.009,M_BOIS,5)
        tige(bois,(cx,cy,cz),(x,y,z),.009,.004,M_BOIS,5)
        touffe(feuilles,x,y,z,.292,.281,.26,vert[1:6],92,.048)
    # Pans de schiste à recouvrement. Les unités suivent la pente mesurée.
    def rampant(o,L,l,r,t,w,h):
        o.prisme(*[[pt(*L(x,y),h(x,y)-e)for y,e in [(0,.156),(t,.156),(t,.019),(0,.019)]]for x in [l,r]],ardoise[1])
        nb=math.ceil(t/w)
        for i in range(nb):
            a,b=i*t/nb,(i+1)*t/nb
            x=l
            while x<r-.01:
                X=min(r,x+(alea(.181,.249) if x!=l or i%2 else .096))
                if r-X<.071:X=r
                m=un(ardoise);var=alea(-.006,.006)
                def tranche(y):
                    return [pt(*L(y,k),h(y,k)+e+var)for k,e in [(a,-.027),(b+.008,-.03),(b+.008,-.006),(a,.017)]]
                o.prisme(tranche(x),tranche(X-.0025),m)
                x=X
    # Piédroits, deux lancettes et voussoirs. Les réserves sont évidées.
    def galerie(o,detail,L,l,r,bas,haut,fen):
        vide=[];plein=box(l,bas,r,haut)
        for x,h,H,w in fen:
            q=[(x-w,h),(x+w,h)]+[(x+w*cos(i*pi/16),H+w*sin(i*pi/16))for i in range(17)]
            P=Polygon(q);plein=plein.difference(P)
            for j,((a,b),(e,f))in enumerate(zip(q,q[1:]+q[:1])):
                o.face([pt(*L(t,y),z)for t,z,y in [(a,b,0),(e,f,0),(e,f,-.285),(a,b,-.285)]],M_TAILLE,vers=Vector(pt(*L(x,0),h+.5))-Vector(pt(*L(a,0),b)))
            def panneau(t):
                return [pt(*L(x+R*cos(t),y),H+R*sin(t))for R,y in [(w-.016,-.096),(w+.181,-.096),(w+.181,e),(w-.016,e)]]
            for j in range(13):
                e=.068 if j!=6 else .101
                detail.prisme(panneau(j*pi/13+.002),panneau((j+1)*pi/13-.002),TAILLE)
            for a,b in [(x-w-.184,x-w+.016),(x+w-.016,x+w+.184)]:
                J=math.ceil((H-h)/.365)
                for j in range(J):bande(detail,L,a,b,h+j*(H-h)/J,h+(j+1)*(H-h)/J-.004,-.094,.061)
            bande(detail,L,x-w-.239,x+w+.239,h-.145,h+.012,-.242,.172)
            for q1,q2 in [(x-w,x-.052),(x+.052,x+w)]:
                for a in np.arange(q1+.069,q2,.127):
                    bande(detail,L,a,a+.011,h,H+sqrt(max(0,w*w-(a-x)**2)),-.252,-.230,M_FER)
            for z in np.arange(h+.21,H,.263):
                bande(detail,L,x-w,x+w,z,z+.015,-.255,-.23,M_FER)
            bande(detail,L,x-.059,x+.059,h,H+w,-.261,-.042)
            bande(detail,L,x-w,x+w,h+.495*(H-h),h+.495*(H-h)+.111,-.26,-.059)
            vide.append(P)
        for P,m,d in [(plein,M_MOELLON,0)]+[(k,M_VITRE,-.272)for k in vide]:
            for q in constrained_delaunay_triangles(P).geoms:
                o.face([pt(*L(t,d),z)for t,z in list(q.exterior.coords)[:-1]],m,vers=Vector(pt(*L(l,1),0))-Vector(pt(*L(l,0),0)))
        bande(o,L,l,r,bas,haut,-1.14,-.296,M_PAVE)
    galerie(logis,baies,S,-12.794,2.011,61.046,75.943,[(-4.005,70.242,73.514,.826),(1.384,70.498,73.52,.514)])
    for j in range(25):
        a=-12.75+j*.587
        bande(logis,S,a,a+.572,75.192,75.429,-.123,.206)
        bande(logis,S,a+.064,a+.508,75.027,75.241,-.03,.123)
        tablette(logis,S,a,a+.582,75.391,75.602,-.138,.259)
        bande(logis,S,a,a+.58,75.833,75.971,-.136,.184)
    # Au-delà de l'égout relevé, le rampant s'infléchit jusqu'au faîte.
    rampant(versant,lambda d,t:S(d,.113-t),-12.89,2.051,1.109,.138,lambda x,y:75.982+.536*y)
    rampant(versant,lambda d,t:S(d,-.978-t),-12.89,2.051,2.48,.138,lambda x,y:76.572+1.194*y)
    rampant(versant,lambda d,t:S(d,-3.438-t),-12.89,-1.28,2.103,.138,lambda x,y:79.528+1.204*y)
    for j in range(20):
        d=-12.874+j*.58
        tige(versant,(*S(d,-5.506),82.016),(*S(d+.578,-5.506),82.016),.106,.106,M_PLOMB,12)
    anneau(versant,-8.05,-7.094,74.864,80.291,.447,.414,M_MOELLON,8,pi/8)
    for z in [76.141,77.058,77.924,78.903]:
        anneau(versant,-8.05,-7.094,z,z+.121,.488,.486,TAILLE,8,pi/8)
    for h,r in [(79.808,.49),(80.25,.553),(80.432,.512)]:
        anneau(versant,-8.05,-7.094,h,h+.158,r,r,TAILLE,8,pi/8)
    a,b=-7.952,-1.053
    anneau(cloche,a,b,61.079,73.814,1.016,.998,M_MOELLON,18)
    for z,r,R in [(72.99,1,1.07),(73.17,1.084,1.087),(73.725,1.086,1.182)]:
        anneau(cloche,a,b,z,z+.163,r,R,TAILLE,18)
    for j in range(14):
        z=73.864+.148*j;R=1.23-.082*j
        anneau(cloche,a,b,z,z+.155,R,R-.095,un(ardoise[1:4]),32,0,False)
    for t in range(16):
        q=t*pi/8
        tige(cloche,(a+1.231*cos(q),b+1.231*sin(q),73.864),(a+.079*cos(q),b+.079*sin(q),75.969),.023,.012,M_PLOMB,5)
    for h,H,r,R in [(75.82,76.07,.14,.09),(76.03,76.28,.09,.153),(76.279,76.362,.157,.05),(76.349,77.03,.036,.011)]:
        anneau(cloche,a,b,h,H,r,R,M_COURONNE,16)
    # Pignon ouest de la petite cour et retour sur le mur des Hôtes.
    galerie(pignon,verre,O,3.458,9.971,66.65,79.187,[(7.062,71.633,75.383,1.164)])
    bande(pignon,O,5.535,8.568,71.186,71.414,-.045,.255)
    bande(pignon,O,5.477,8.623,71.413,71.558,-.092,.338)
    # Huisserie au niveau du sol de la cour.
    for k in range(8):
        a=5.239+k*.14
        bande(verre,O,a,a+.138,67.683,69.859,-.031,.021,M_BOIS)
    for a in (5.101,6.341):
        bande(verre,O,a,a+.141,67.657,69.86,-.03,.143)
    bande(verre,O,5.079,6.506,69.855,70.042,-.061,.175)
    for z in [68.16,69.374]:bande(verre,O,5.22,5.933,z,z+.052,.016,.055,M_FER)
    bande(pignon,lambda d,t:(9.196-.096*(d+5.52)+t,d),-10.611,-5.681,67.581,77.868,0,.721)
    # Débouché du degré. Les marches existantes s'arrêtent à 66,971.
    # Le sol tourne vers l'ouest puis rejoint le second palier en 4 marches.
    bloc(palier,2.693,4.728,-9.437,-7.278,61.007,66.977)
    for j in range(5):
        a=2.716+.396*j
        tablette(palier,ligne,a,a+.392,66.90,66.986,-8.16,-7.382,M_TAILLE)
        massif(palier,[(a,-7.387),(a+.392,-7.387),(a+.392,bord(a+.392)-1.655),(a,bord(a)-1.655)],66.906,66.982,M_TAILLE)
    # Les retours s'élèvent en allant vers le pignon, avant le virage nord.
    for j in range(4):
        a=-8.095-j*.293
        tablette(palier,ligne,2.774,4.265,66.812,67.16+j*.178,a-.314,a)
    # Petite terrasse en équerre, au-delà du dernier nez de marche.
    bloc(cour,2.763,5.409,-10.051,-9.274,60.93,67.689)
    for j in range(6):
        a=2.793+j*.436
        tablette(cour,ligne,a,a+.431,67.676,67.701,-10.034,-9.276,M_TAILLE)
    bloc(cour,4.242,5.408,-9.302,-6.161,60.966,67.692)
    bloc(cour,5.393,9.805,-10.057,-6.161,60.921,67.693)
    for j in range(9):
        a=5.392+j*.469
        for k in range(7):
            x=-9.931+k*.446
            tablette(cour,ligne,a,a+.465,67.641,67.704+alea(-.004,.005),x,x+.441,un([M_TAILLE,M_PT,TAILLE]))
    for a,b,x,y in [(4.983,8.437,-6.887,-6.26),(4.182,4.992,-8.883,-6.26)]:
        bloc(cour,a,b,x,y,66.62,67.881)
        bloc(haies,a+.043,b-.043,x+.042,y-.042,67.872,67.913,humus)
    haie(haies,4.546,-8.561,4.695,-6.568,67.89,.341,.529)
    # Relevé en pente au débouché nord, du sol de la cour à l'appui.
    for j in range(7):
        l=-9.497+j*.37
        def glacis(x):
            u=8.254-.102*(x+8)
            return [pt(u, x, 67.635),pt(u+1.291,x,67.635),pt(u+1.291,x,69.422),pt(u,x,67.848)]
        cour.prisme(glacis(l),glacis(l+.37),M_MOELLON)
    bande(cour,O,6.438,7.463,67.62,68.662,-.031,.759)
    for j in range(3):
        a=6.423+.366*j
        tablette(cour,O,a,a+.362,68.64,68.815,-.038,.83)
    haie(haies,4.974,-6.569,8.207,-6.569,67.894,.34,.639)
    for a in [4.322,5.096,6.274,7.452,8.262]:
        for _ in range(20):
            u=a+alea(-.19,.19);d=-6.28+alea(-.085,.085)
            for j in range(rand.randint(2,9)):feuille(haies,u+.062*sin(j),d,67.998-.052*j,.064,un(vert[:4]))
    bloc(appui,2.608,2.818,-9.894,-7.203,62.06,67.875)
    for j in range(5):
        tablette(appui,ligne,2.569,2.848,67.848,67.998,-9.929+.529*j,-9.404+.529*j)
    # Retour de garde au départ des marches et fermeture du joint sous le palier.
    B=lambda u,t:(u,bord(u)+t)
    for j in range(4):
        a=-4.303+.529*j;H=lambda u:66.423+.493*u
        def ext(u):return [pt(*B(u,p),z) for p,z in [(-1.826,60.896),(-1.392,60.896),(-1.392,H(u)),(-1.826,H(u))]]
        appui.prisme(ext(a),ext(a+.529),M_MOELLON)
    # L'appentis suit le léger dévers de sa ligne d'égout.
    A=lambda d,t:(5.582-.078*(d+5.)+t,d)
    def Z(d,t):return toit(*A(d,t))
    rampant(ardoises,A,-6.342,-3.188,4.168,.144,Z)
    def pignon_toit(d):
        return [pt(*A(d,t),h)for t,h in [(0,65.615),(4.178,65.615),(4.178,Z(d,4.178)-.086),(0,Z(d,0)-.086)]]
    ardoises.prisme(pignon_toit(-6.29),pignon_toit(-3.259),M_MOELLON)
    bloc(appui,8.196,9.68,-6.269,-3.344,61.035,65.627)
    bloc(appui,5.526,8.243,-6.298,-6.155,61.042,65.788)
    for j in range(13):
        d=-6.344+.243*j
        bande(metal,A,d,d+.242,Z(d,0)-.27,Z(d,0)-.074,-.038,.103,M_BOIS)
    tige(metal,(*A(-6.35,-.055),Z(-6.35,0)-.096),(*A(-3.182,-.055),Z(-3.182,0)-.096),.061,.061,M_PLOMB)
    a,b=A(-6.13,-.074)
    tige(metal,(a,b,Z(b,0)-.096),(a,b,61.24),.049,.049,M_PLOMB)
    for i in range(5):anneau(metal,a,b,61.51+i*.951,61.557+i*.951,.06,.06,M_FER,12)
    for j in range(5):bloc(metal,8.04,8.34,-8.418+j*.055,-8.398+j*.055,67.695,67.716,M_FER)
    # Contre le long pan opposé, le couloir redescend de 73,02 à 70,91.
    # Les marches et le raccord décalé du pignon sont interprétés.
    NN=lambda d,t:(2.598-.106*(d+10)+t,d)
    bande(pignon,NN,-18.32,-9.658,67.028,79.046,0,1.095)
    bande(pignon,O,2.627,3.476,66.704,79.16,-.587,.006)
    bande(pignon,O,2.468,2.677,66.718,73.04,-.489,.013)
    for j in range(12):
        a=-13.168-.214*j
        H=73.021-(j+1)*.176
        bloc(palier,nord(a)-.026,NN(a,0)[0]+.077,a-.219,a+.001,65.041,H,M_TAILLE)
    for a,b,H in [(-18.241,-15.736,70.909),(-13.18,-9.694,73.021)]:
        massif(palier,[N(a,-.094),N(b,-.08),NN(b,.116),NN(a,.119)],64.104,H,M_PAVE)
    # Fermeture du retour à hauteur du palier et de la naissance du pignon.
    bande(pignon,O,2.48,3.636,64.14,68.054,-.47,.016)
    for j in range(5):bande(chaines,O,2.522+j*.223,2.739+j*.223,67.891,68.146,-.349,.071)
    # Reprise des trois décrochements du fond, suivant l'arase relevée.
    for a,b,c,d in [( -1.993,1.902,-18.284,-17.823),(-4.612,-1.888,-17.519,-17.133),(-6.611,-4.517,-15.423,-15.022)]:
        bloc(mur,a,b,c,d,66.915,74.137)
        tablette(couronne,ligne,a-.003,b+.017,74.102,74.287,c-.036,d+.023)
    for a,b,c,d in [(-2.082,-1.816,-18.133,-17.146),(-4.75,-4.452,-17.267,-15.152),(-6.686,-6.442,-15.204,-12.398)]:
        bloc(mur,a,b,c,d,66.86,74.106)
        tablette(couronne,ligne,a-.036,b+.018,74.09,74.236,c-.019,d+.021)
    # La maçonnerie revient sous la croupe, au droit du pan de la tour.
    bande(pignon,lambda d,t:(9.166-.10*(d+5.439)+t,d),-5.703,-3.539,69.344,77.839,0,.781)
    # Le joint d'appui vient mourir sous le zinc de la toiture.
    bloc(appui,4.612,5.752,-6.413,-5.741,61.059,67.641)
    tablette(appui,ligne,4.626,5.709,67.639,67.824,-6.337,-5.786)
    bande(appui,B,2.487,4.725,61.067,66.912,-1.98,-1.634,M_MOELLON)
    # Grain des allées et des joints en pied de muret.
    for j in range(2386):
        x=alea(-6.14,2.02);y=alea(-17.07,-7.121)
        if not contour.contains(Point(x,y)) or (x-wu)**2+(y-wd)**2<.455:continue
        r=alea(.009,.029)
        sol.face([pt(x-r,y,73.172),pt(x,y+r,73.175),pt(x+r,y+.003,73.177),pt(x,y-r,73.174)],un([M_TAILLE,TAILLE,M_PAVE]),vers=(0,0,1))
    # Palissade de châtaignier et rives basses, visibles sur la vue de l'allée.
    for j in range(47):
        d=-11.706+j*.106;u=sud(d)+.411
        tige(carres,(u,d,73.131),(u+alea(-.03,.03),d+.015,74.11+alea(-.048,.1)),.034,.024,M_BOIS,6)
    for z in [73.44,73.916]:tige(carres,(*S(-11.752,.394),z),(*S(-6.791,.394),z),.014,.014,fer,6)
    for a,b in [(-1.07,-16.884),(-.994,-13.666),(-3.757,-13.182),(-3.849,-10.793)]:
        for _ in range(220):
            x=a+alea(-.245,.245);y=b+alea(-.816,.816)
            if not contour.contains(Point(x,y)):continue
            r=alea(.012,.034)
            sol.face([pt(x-r,y,73.172),pt(x,y+r,73.179),pt(x+r,y,73.181),pt(x,y-r,73.175)],un([TAILLE,M_TAILLE,M_TAILLE]),vers=(0,0,1))
    # Pas de faces internes identiques sur les fermetures de solides conjoints.
    vus={};sup=[set()for _ in objets]
    for k,ma in enumerate(objets):
        for i,f in enumerate(ma.f):
            cle=tuple(sorted(ma.v[j]for j in f))
            if cle in vus:
                g,h=vus.pop(cle);sup[g].add(h);sup[k].add(i)
            else:vus[cle]=(k,i)
    result=[]
    for ma,ignores in zip(objets,sup):
        if ignores:
            out=Maille(ma.nom)
            for i,f in enumerate(ma.f):
                if i not in ignores:out.face([ma.v[j]for j in f],ma.mats[ma.m[i]],[ma.uv[j]for j in f])
            ma=out
        ob=ma.objet(collection)
        if TAILLE in ma.mats:
            a=ob.data.attributes.new('MSM • assise','FLOAT','FACE')
            a.data.foreach_set('value',np.array([.987+.091*sin(53.3*f.center.z+3.1*f.center.x+f.center.y*2.3)for f in ob.data.polygons],'f'))
        ob['releve']='IGN LiDAR HD 0367-6847 • bandes 21 et 22'
        ob['interpretation']='Calepinage, profils fins et végétation interprétés. Voir Mont-V46.pdf.'
        result.append(dict(nom=ob.name,sommets=len(ma.v),faces=len(ma.f)))
    return result

