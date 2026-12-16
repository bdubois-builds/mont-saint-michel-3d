"""Raccords des cryptes. Coordonnées en mètres dans le repère de Saint-Martin."""
from appareil import Corps,mur
from tailleur import *

from matieres import fabriquer
def plancher(p,mp,poly,bas,haut,m='pave',L0=.79,larg=.51):
    p.extrusion(poly,mp,bas,haut-.012,'sable')
    u,v,U,V=poly.bounds
    if V<=v:return
    ys=pas(v,V,larg,.12)
    for y,Y in zip(ys,ys[1:]):
        xs=pas(u,U,L0*uni(.78,1.12))
        for x,X in zip(xs,xs[1:]):
            q=poly.intersection(rect(x+.0027,y+.0027,X-.0027,Y-.0027))
            if q.area>.001:p.extrusion(q,mp,haut-.087,haut+uni(-.002,.0003),m)
def pl(x,y,t):return (x,y,t)
def lin(a,b,v):return a+(b-a)*v
def ruban_mur(a,b,s=1):
    d=V(b)-V(a);n=V((-d.y,d.x)).normalized()*s
    return d.length,lambda t,z,w:(*tuple(V(a)+d.normalized()*t+n*w),z)
def face(p,a,b,s,z,Z,mat='moellon'):
    w,g=ruban_mur(a,b,s)
    mur(p,g,rect(0,z,w,Z),.24,.426,mat)
def vantail(t,g,c,r,z,h,arc=True):
    poly=cintre(c,h,r,z) if arc else rect(c-r,z,c+r,h)
    t.extrusion(poly,g,.031,.098,'brun')
    for a,b in zip(progression(c-r,c+r,9),progression(c-r,c+r,9)[1:]):
        t.extrusion(poly.intersection(rect(a+.004,z,b-.004,h+r)),g,.001,.045,'bois')
    for h0 in [z+.37,h-.21]:
        t.extrusion(rect(c-r,h0-.035,c+r*.65,h0+.035),g,-.027,.005,'fer')
        for j in range(6):
            u=c-r*.85+j*.262*r;t.barre(g(u,h0,-.043),g(u,h0,-.025),.018,'clou',8)
    t.extrusion(rect(c+.47*r,z+.872,c+.7*r,z+1.04),g,-.021,.009,'fer')
    t.tore(g(c+.58*r,z+.9,-.053),V(g(1,0,0))-V(g(0,0,0)),(0,0,1),.064,.071,.012,'clou')
    t.barre(g(c+.58*r,z+.967,-.079),g(c+.58*r,z+.967,.04),.019,'fer')
def borne(t,g,c,z):
    for w,h,d,e,m in [(.082,.084,-.027,.035,'fer'),(.056,.042,-.036,-.021,'balise'),(.088,.021,-.083,-.025,'clou')]:
        t.extrusion(rect(c-w,z-h+(.057 if m=='clou' else 0),c+w,z+h+(.057 if m=='clou' else 0)),g,d,e,m)
from appareil import intrados
GP='01 • Sous le chevet'
SM='02 • Palier ouest et retour'
RO='03 • Vers la Roue'
ORD='04 • Serrurerie et balises'
def coude(b):
    # Rattraper les 4 mm du seuil existant par l'épaisseur des joints.
    p=b.lot('Parements • coude du déambulatoire',GP)
    t=b.lot('Dalles et claveaux • porte du bas-chœur',GP,.0028)
    v=b.lot('Berceau du passage sud',GP,.001)
    g=b.lot('Ferrures côté chevet',ORD,.001)
    z=.758;ax=5.343;r=.79
    # Le plancher de Saint-Martin s'étend déjà sous le virage.
    q=rect(4.792,ax-r,10.297,ax+r).difference(rect(4.68,4.1,6.534,5.298))
    plancher(t,pl,q,.511,z)
    mur(p,mury(ax+r),rect(4.79,.614,10.225,4.219),.217,.468)
    mur(p,mury(ax-r,-1),rect(6.423,.603,10.222,4.204),.222,.454)
    mur(p,murx(4.8,-1),rect(5.18,.607,ax+r+.03,4.231),.218,.433)
    # Voûte surbaissée au changement de direction.
    v.bloc(4.724,6.669,4.535,ax+r+.073,3.96,4.148,'voute')
    v.bloc(6.41,6.587,ax-r-.095,ax-r,.58,4.15,'granit')
    mp=murx(10.316,-1)
    p.extrusion(rect(ax-r-.034,.716,ax+r+.034,3.63)-cintre(ax,2.515,.784,.707),mp,.01,.477,'joint')
    claveaux(t,mp,ax,2.516,.749,.23,-.034,.516,15,pieds=.748)
    for s in (-1,1):
        t.bloc(9.76,10.408,ax+s*.72,ax+s*.998,2.45,2.533,'arc')
        t.bloc(10.17,10.391,ax+s*.705,ax+s*1.01,.736,1.012,'granit')
    # Voûte de pierres dans les deux mètres de massif.
    mp=murx(6.631)
    intrados(v,mp,-.049,3.223,ax,2.544,.8,'granit',.47)
    p.extrusion(rect(ax-.84,.714,ax+.84,4.118)-cintre(ax,2.54,.768,.68),mp,-.089,.13,'voute')
    claveaux(t,mp,ax,2.54,.739,.155,-.121,.094,13,pieds=.741)
    borne(g,mury(ax+r),7.72,1.201)
    borne(g,mury(ax-r,-1),9.28,1.211)
    # Les gonds et les trous de scellement restent sur le tableau.
    for h in [1.141,2.228]:
        g.barre((10.036,ax-.8,h),(10.036,ax-.692,h),.023,'fer')
        g.barre((10.036,ax-.693,h-.021),(10.036,ax-.693,h+.084),.019,'clou')


def ouest(b,ro):
    p=b.lot('Parements de la chambre et du retour',SM)
    t=b.lot('Seuils, dallage et piédroits',SM,.003)
    v=b.lot('Clavage des berceaux',SM,.0013)
    f=b.lot('Huisserie et témoins lumineux',ORD,.0016)
    z=1.225
    # Le vestibule se déporte au nord, suivant le tracé de la chambre 30′.
    a=-11.83;d=-9.99;centre=(a+d)/2;bas=-3.407;ha=-1.06;ys=.597;yn=2.337
    q=Polygon([(-8.063,bas),(-8.063,ha),(d,ha),(d,yn),(-11.99,yn),(-11.99,ys),(a,ys),(a,bas)])
    plancher(t,pl,q,.94,z)
    mur(p,mury(bas,-1),rect(a,.4,-6.21,4.612),.241,.507)
    mur(p,mury(ha),rect(d,.473,-6.21,4.612),.248,.496)
    mur(p,murx(d),rect(ha,.98,yn+.017,4.625),.223,.477)
    mur(p,murx(a,-1),rect(ha-.127,.964,ys,4.625),.218,.451)
    mur(p,mury(yn),rect(-12.02,.988,d+.02,4.635),.229,.463)
    g=murx(a,-1)
    c=-2.255
    # Porte fermée, seuil hors parcours. Aucun autre embranchement n'est franchi.
    mur(p,g,rect(bas-.05,.86,ha,4.547)-cintre(c,2.992,.645,1.203),.242,.497)
    claveaux(t,g,c,2.992,.64,.175,-.042,.223,13,pieds=1.211)
    vantail(f,murx(a-.193,-1),c,.651,1.22,2.992)
    # Les deux parois biaises joignent les jambages existants.
    for y,sg in [(bas,-1),(ha,1)]:
        t.bloc(-6.274,-6.159,y,y-.235*sg,.397,4.575,'granit')
    p.extrusion(rect(bas,.406,ha,4.54)-cintre(-2.233,2.78,.916,.339),murx(-6.218),-.051,.102,'granit')
    claveaux(t,murx(-6.22),-2.233,2.78,.914,.193,-.093,.123,17,pieds=.404)
    # Un premier berceau protège les marches hautes. Des dalles couvrent le repos.
    intrados(v,murx(-6.212,-1),0,3.777,-2.233,3.336,1.186,'voute',.46)
    p.extrusion(rect(bas,3.277,ha,4.649)-cintre(-2.233,3.336,1.174,.912),murx(d),-.021,.092,'granit')
    v.bloc(a-.043,d+.024,bas-.024,yn+.024,4.538,4.71,'voute')
    for y in (-1.173,.45):
        claveaux(t,mury(y),centre,3.186,.835,.214,-.116,.118,17,pieds=z)
        p.extrusion(rect(a-.047,1.196,d+.027,4.573)-cintre(centre,3.186,.852,1.08),mury(y),-.08,.095,'voute')
        for k in (-1,1):
            t.bloc(centre+k*.787,centre+k*1.001,y-.168,y+.162,3.114,3.215,'arc')
    borne(f,mury(bas,-1),-8.43,1.672)
    borne(f,murx(d),-.211,1.62)
    # Les deux niveaux imposent 2,365 m de descente. Giron et nombre de marches sont restitués.
    p=b.lot('Murs d’échiffre',RO)
    t=b.lot('Quinze marches de descente et repos bas',RO,.0036)
    v=b.lot('Berceau rampant et deux doubleaux',RO,.0016)
    h=2.365/15
    def niveau(x):return z+(x+11.84)*h/.30
    for i in range(15):
        x=-11.99-i*.30
        H=z-h*(1+i)
        t.bloc(x-.301,x+.002,ys-.039,yn+.039,H-.311,H-.032,'granit')
        # Une légère usure au centre de chaque nez de marche.
        lits=[]
        for j in range(13):
            y=ys-.02+j*1.78/12
            u=.0065*sin(j*pi/12)**2
            lits.append([(x+dx,y,H+dz) for dx,dz in [(-.31,-.094),(-.309,-.013+u),(-.297,-u),(-.018,-u),(.004-u,-.013-u),(.004-u,-.066),(-.015,-.094)]])
        t.prisme(lits,'pave')
    for y,sg in [(ys,-1),(yn,1)]:
        g=mury(y,sg)
        q=Polygon([(-11.83,.864),(-16.49,-1.538),(-16.49,1.82),(-11.83,4.43)])
        mur(p,g,q,.242,.475)
        for x in ([-12.421,-14.814] if sg<0 else [-13.587,-15.918]):
            borne(f,g,x,niveau(x)+.414)
    for x in (-11.913,-16.459):
        c=1.467;H=niveau(x)+1.86
        g=murx(x)
        p.extrusion(rect(ys-.01,H-1.957,yn+.01,H+(1.441 if x>-13 else 1.124))-cintre(c,H,.822,H-2.41),g,-.042,.042,'voute')
        claveaux(t,g,c,H,.781,.183,-.117,.116,15,pieds=H-1.982)
    # Appareil rampant. Génératrices parallèles à la ligne de foulée.
    def rampe(u,w,d):
        x=-11.868-d
        return (x,1.467+u,niveau(x)+w)
    intrados(v,rampe,0.,4.676,0.,1.882,.895,'granit',.416)
    # La galerie de la Roue est tournée d'environ treize degrés par rapport à la crypte.
    def basro(x,y):return tuple((ro@V((x,y,0)))[:2])
    A=basro(3.964,15.357);B=basro(5.708,15.357)
    P=(-18.948,yn);Q=(-17.422,ys)
    pl0=Polygon([A,B,Q,(-16.481,ys),(-16.481,yn),P])
    plancher(t,pl,pl0,-1.398,-1.14)
    for u,w in [(P,A),(B,Q),(Q,(-16.48,ys)),((-16.48,yn),P)]:
        face(p,u,w,-1,-1.359,1.957)
    v.extrusion(pl0.buffer(.116,join_style=2),pl,1.635,1.826,'voute')
    def retour(u,z,d):return tuple(ro@V((u,15.359+d,z)))
    p.extrusion(rect(3.931,-.053,5.742,2.895)-cintre(4.836,1.678,.865,-.081),retour,-.102,.223,'granit')
    claveaux(t,retour,4.836,1.678,.809,.203,-.149,.244,15,pieds=-.061)
    # Revers de la porte basse. Prolonger les joints sur le parement qui regarde la descente.
    def revers(u,z,d):return tuple(ro@V((u,15.623-d,z)))
    mur(p,revers,rect(3.912,-.061,5.804,2.873)-cintre(4.836,1.678,.852,-.13),.228,.361,'granit',0,.119)
    claveaux(t,revers,4.836,1.678,.814,.199,-.044,.113,15,pieds=-.041)
    # Les deux parties coulissantes de la grille longent le même jambage.
    def tr(x,y,z):return tuple(ro@V((x,y,z)))
    for h in (.097,.836):
        f.barre(tr(-2.712,10.09,h),tr(-2.587,10.09,h),.018,'fer')
        f.barre(tr(-2.623,9.093,h),tr(-2.623,10.187,h),.016,'clou')
    f.tore(tr(-2.568,10.009,.735),(0,1,0),(0,0,1),.06,.073,.008,'fer')
    f.barre(tr(-2.641,10.009,.804),tr(-2.561,10.009,.804),.011,'fer')
    # Élargissement local du passage au coin de la fosse. Retrait du garde-corps
    # de 41 cm vers le treuil, côté corde, à gauche de la jante.
    def bois(x,X,y,Y,z,Z,m):
        f.prisme([[tr(a,b,h) for a,b in [(x,y),(X,y),(X,Y),(x,Y)]] for h in [z,Z]],m)
    bois(-1.157,.223,10.669,10.79,-.301,-.091,'brun')
    for x in (-1.13,-.49,.15):bois(x-.041,x+.041,10.756,11.175,-.166,-.054,'brun')
    for k in range(3):
        y=10.791+k*.127
        bois(-1.152,.218,y,y+.124,-.069,-.002,'bois')
        for x in (-1.13,-.49,.15):f.barre(tr(x,y+.062,-.013),tr(x,y+.062,.0003),.009,'clou',10)
    # Retour de la protection le long du platelage.
    bois(.126,.195,10.702,11.178,.832,.912,'bois')
    bois(.126,.195,10.702,11.178,.064,.121,'bois')
    for y in (10.87,11.003,11.138):bois(.135,.185,y-.024,y+.024,.082,.869,'bois')
def decaler(o,tr):
    # Groupes de sommets connexes. Les traverses au fond de la fosse ne bougent pas.
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(tr)
    reste=set(bm.verts)
    while reste:
        a=reste.pop();tas=[a];bloc=[a]
        while tas:
            p=tas.pop()
            for e in p.link_edges:
                v=e.other_vert(p)
                if v in reste:
                    reste.remove(v);bloc.append(v);tas.append(v)
        if min(p.co.y for p in bloc)>10.8 and max(p.co.x for p in bloc)<.245:
            for p in bloc:p.co.y-=.41
    bm.transform(tr.inverted());bm.to_mesh(o.data);bm.free();o.data.update()
def realiser(rac,rep,ro):
    b=Corps();coude(b);ouest(b,ro)
    mats=fabriquer();cols={}
    for p,nom,bev in b.liste:
        if nom not in cols:
            c=bpy.data.collections.new('CR • '+nom);rac.children.link(c);cols[nom]=c
        obj=p.finir(cols[nom],mats,rep,bev)
        print(p.nom,p.nb,len(obj.data.polygons))
    return cols

