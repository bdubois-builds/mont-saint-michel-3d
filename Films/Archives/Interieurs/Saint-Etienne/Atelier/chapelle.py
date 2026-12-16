"""Maçonnerie de la chapelle Saint-Étienne • restitution en mètres."""
from tailleur import *
from reperes import L,R,NIVEAU,SEUIL,PORTE,OBLIQUE,LOCAL
import ogives as og
from shapely import affinity
class Ensemble:
    def __init__(self):self.liste=[]
    def lot(self,nom,bev=0,n=2,grp='Architecture'):
        a=Pierres(nom);self.liste.append((a,bev,n,grp));return a
def ouverture(u,z,r,bas=0,f=None):
    p=cintre(u,z,r,bas)
    if f:
        return Polygon([(x,y if y<=z else z+(y-z)*f/r) for x,y in p.exterior.coords])
    return p
def arcsur(lot,mp,u,z,r,w,d,f,bas=-.06):
    def segment(v,Z,k):
        return mp(v,z+(Z-z)*f/r if Z>z else Z,k)
    claveaux(lot,segment,u,z,r,w,-.029,d,11,pieds=bas)
def bourrelet(m,mp,c,z,r,debut,fin,w=.036):
    m.prisme([[mp(c+(r+w*cos(t))*cos(a),z+(r+w*cos(t))*sin(a),debut+w*sin(t)) for t in progression(0,tau,10)[:-1]] for a in progression(0,pi,42)],'arc')
    for s in (-1,1):m.barre(mp(c+s*r,fin,debut),mp(c+s*r,z,debut),w,'arc')
def porte(b,mp,c,z,r,bas,f,d,mat='bois'):
    forme=ouverture(c,z,r,bas,f)
    b.extrusion(forme,mp,d+.018,d+.084,'brun')
    liste=pas(c-r,c+r,.147,.05)
    for x,X in zip(liste,liste[1:]):
        b.extrusion(rect(x+.002,bas,X-.002,z+f+.2).intersection(forme),mp,d+uni(-.002,.002),d+.036,mat)
    for Z in [bas+.122,z-.19]:b.extrusion(rect(c-r,Z,c+r,Z+.084),mp,d-.021,d+.014,'brun')
    a=V(mp(c+r*.745,bas+.873,d-.052))
    b.barre(a,mp(c+r*.745,bas+.873,d+.012),.019,'fer')
    b.tore(a+V((0,0,-.033)),V(mp(1,0,0))-V(mp(0,0,0)),(0,0,1),.041,.045,.008,'fer')
def moellons(lot,fond,mp,zone,h=.182,l=.302):
    """Blocs éclatés à faces bombées, plusieurs lits et éclats affleurants."""
    fond.extrusion(zone,mp,.007,.234,'joint')
    a,z,b,Z=zone.bounds
    zs=pas(z,Z,h,.19)
    for z,Z in zip(zs,zs[1:]):
        xs=pas(a-.22,b+.23,l*uni(.78,1.2),.239)
        for x,X in zip(xs,xs[1:]):
            p=rect(x+.007,z+.007,X-.007,Z-.007)
            if not zone.contains(p):
                lot.extrusion(p.intersection(zone).simplify(.001),mp,uni(-.012,.004),.071,'moellon');continue
            n=12;u=(x+X)/2;v=(z+Z)/2;w=(X-x)/2-.004;hh=(Z-z)/2-.006
            e=uni(-.009,.023)
            vol=uni(.37,.81)
            def puis(x):return math.copysign(abs(x )**vol,x)
            base=[];corniche=[];centre=[]
            for t in progression(0,tau,n)[:-1]:
                t+=uni(-.076,.076)
                i=puis(cos(t))*uni(.894,1.064)*w;j=puis(sin(t))*uni(.831,1.163)*hh
                base.append(mp(u+i,v+j,.105))
                corniche.append(mp(u+i*.95,v+j*.95,e+uni(-.011,.007)))
                centre.append(mp(u+i*uni(.34,.79),v+j*uni(.44,.79),e+uni(-.039,-.015)))
            lot.prisme([base,corniche,centre],'moellon')
def panneaux_sud(B,face,fond,arc):
    m=mury(-R,-1)
    verre=B.lot('Vitrages traversants • quatre jours au midi',0,1,'Verre')
    metal=B.lot('Barlotières, vergettes et plombs',.001,1,'Métal')
    tab=B.lot('Ébrasements du midi et banquettes',.003,2)
    contour=shp.union_all([og.cote((a,-.14),(b,-.14),False) for a,b in zip(og.TR,og.TR[1:])])
    for k,c in enumerate(JOURS):
        z=3.284 if k<3 else 3.57
        h=.715 if k<3 else 1.758
        r=.568 if k<3 else .537
        # La baie s'évase vers l'intérieur, puis vers l'extérieur.
        contour-=ouverture(c,z,r,h)
        rg=.282
        def etroite(x,v,d):
            q=r-(r-rg)*min(1.,d/.483)
            return m(c+(x-c)*q/r,z+(v-z)*q/r if v>z else v,d)
        claveaux(tab,etroite,c,z,r,.25,.004,.49,11,pieds=h)
        claveaux(tab,m,c,z,rg,.245,.482,.748,9,pieds=h)
        tab.bloc(c-r-.067,c+r+.067,-R-.729,-R+.055,h-.117,h+.012,'arc')
        # Deux panneaux d'une seule épaisseur, vitres fermées de 5 mm.
        forme=ouverture(c,z,rg+.019,h-.016)
        for xx in [c-rg,c+rg]:metal.barre(m(xx,h,.573),m(xx,z,.573),.021,'plomb')
        tour(metal,m,c,z,rg-.016,.025,.558,.596,'plomb')
        hauteurs=progression(h-.017,z,3 if k==3 else 4)+[z+rg+.026]
        for j,(a,b) in enumerate(zip(hauteurs,hauteurs[1:])):
            metal.bloc(c-rg,c+rg,-R-.593,-R-.54,a-.017,a+.018,'fer')
            metal.bloc(c-rg,c+rg,-R-.612,-R-.525,a-.011,a+.012,'plomb')
            if j==1:metal.bloc(c-rg,c+rg,-R-.631,-R-.521,a-.055,a+.034,'fer')
            # Petits carreaux clairs au plomb, sans décor figuré.
            for i in range(3):
                x=c-rg+2*rg*i/3;X=x+2*rg/3
                if i==0:x-=.026
                if i==2:X+=.026
                verre.extrusion( forme.intersection(rect(x,a,X,b)),m,.576,.581,'v'+str(alea.choice([0,1,1,2,3])))
                if i:metal.extrusion(forme.intersection(rect(x-.0045,a,x+.0045,b)),m,.57,.586,'plomb')
            if j+2<len(hauteurs):
                mid=(a+b)/2
                metal.bloc(c-rg,c+rg,-R-.586,-R-.567,mid-.005,mid+.005,'plomb')
    # Deux petits retraits près de la table d'autel.
    for c,r,z,h in [(10.003,.272,1.12,.609),(10.702,.238,1.144,.67)]:
        forme=ouverture(c,z,r,h)
        contour-=forme
        assises(tab,fond,m,forme,.217,.207,'fin',dep=.334)
        claveaux(tab,m,c,z,r,.119,-.014,.361,7,pieds=h)
        tab.bloc(c-r-.031,c+r+.031,-R-.34,-R+.023,h-.064,h+.011,'arc')
        if c<10.1:
            for dx in [-.139,0,.139]:metal.barre(m(c+dx,h,.062),m(c+dx,z+.235,.062),.0125,'fer')
    assises(face,fond,m,contour,.321,.561,'fin',jeu=.006,couche=.904,pente=.0032)
JOURS=[1.444,4.486,7.38,11.546]
NICHE=3.137
def mur_nord(B,face,fond,arc):
    # Le retour n'est pas rectiligne sur toute la longueur. Deux décharges
    # en anse de panier sont en retrait par rapport aux assises de la nef.
    m=mury(R);p=B.lot('Portes • chêne à lames verticales',.0023,2,'Mobilier')
    ret=B.lot('Galerie montante • accès et seuils',.004)
    contour=shp.union_all([og.cote((a,-.14),(b,-.14),False) for a,b in zip(og.TR,og.TR[1:])])
    for c,w,u,r,h,g in [(1.019,1.02,.895,.623,2.215,.302),(10.974,1.43,10.875,.574,1.806,.021)]:
        z=3.325;f=.31
        forme=ouverture(c,z,w,-.166,f)
        contour-=forme
        def seg(x,v,d):return m(x,z+(v-z)*f/w if v>z else v,d)
        # Les claveaux suivent la courbure surbaissée et une extrados plus haut.
        for j in range(11):
            arc.prisme([[m(c+(w+k*.148)*cos(t),z+(f+.271*k)*sin(t),d) for k,d in [(0,-.022),(1,-.022),(1,.409),(0,.409)]]
                     for t in progression(j*pi/11+.002,(j+1)*pi/11-.002,5)],'arc')
        for s in (-1,1):
            x=c+w*s
            assises(ret,fond,murx(x,s),rect(R-.01,-.081,R+.42,z),.264,.364,'arc')
        t=ouverture(u,h,r,-.14)
        assises(face,fond,m,forme-t,.279,.424,'fin',dep=.355,couche=.672)
        claveaux(arc,m,u,h,r,.236,.315,.997,11,pieds=g-.043)
        if c<2:
            ret.bloc(-.041,2.106,R-.051,R+.579,-.212,.005,'arc')
            for i in range(2):ret.bloc(.006,1.782,R-.428+i*.32,R+.543,-.044,g*(i+1)/2,'arc')
            ret.bloc(.037,1.803,R+.40,R+1.921,g-.161,g,'pave')
            for s in (-1,1):assises(face,fond,murx(u+s*.791,s),rect(R+.868,g,R+2.012,3.33),.214,.384)
            assises(face,fond,m,rect(-.26,g,2.31,3.414),.19,.36,dep=1.951)
            ret.bloc(.036,2.058,R+1.02,R+2.216,3.08,3.37,'arc')
            # Vantail en position ouverte.
            porte(p,murx(1.658,-1),R-.303,h,r-.042,.144,.51,-.038,'brun')
        else:
            ret.bloc(c-w-.042,c+w+.042,R-.072,R+.443,-.18,.004,"pave")
            ret.bloc(u-r,u+r,R+.306,R+1.057,-.124,g,'arc')
            porte(p,m,u,h,r+.009,g,.573,.925)
    # Niche blanchie de la Pietà, surmontée de deux baies de la galerie.
    f=ouverture(NICHE,1.736,1.049,-.1,.809)
    contour-=f
    arcsur(arc,m,NICHE,1.736,1.049,.187,.361,.809)
    fond.extrusion(f,m,.324,.501,'chaux')
    ret.bloc(NICHE-1.034,NICHE+1.034,R-.108,R+.35,-.074,.006,'arc')
    for x in [2.47,3.841,9.922]:
        z=2.533 if x<6 else 2.23
        w=.217 if x<6 else .17
        Z=3.941 if x<6 else 3.52
        q=ouverture(x,Z,w,z,.113)
        contour-=q
        arcsur(arc,m,x,Z,w,.139,.79,.113,z)
        ret.bloc(x-w,x+w,R-.023,R+.81,z-.051,z+.005,'arc')
        # Pente de la galerie derrière les jours hauts.
        assises(face,fond,m,rect(x-.961,z-.55,x+.961,Z+.556),.186,.374,dep=1.211)
        for xx in (x-.503,x+.503):ret.bloc(xx-.04,xx+.04,R+.674,R+1.272,z-.164,Z+.371,'arc')
        for h in (z-.022,Z+.178):ret.bloc(x-.581,x+.581,R+.694,R+1.234,h-.072,h,'arc')
    assises(face,fond,m,contour,.185,.315,jeu=.009,dep=0,couche=.721,pente=.011)
def ouest(B,face,fond,arc):
    m=murx(0,-1)
    c=-.712;w=.85
    forme=ouverture(c,3.281,w,-.14,.198)
    moellons(face,fond,m,og.cote((-R,-.11),(R,-.11),True)-forme,.202,.331)
    arc1=B.lot('Revers ouest • porte, feuillure et degrés',.004,2)
    arcsur(arc1,m,c,3.281,w,.249,.547,.198)
    porte0=ouverture(c,2.68,.606,.645,.29)
    assises(face,fond,m,forme-porte0,.226,.395,'arc',dep=.501,couche=.359)
    arcsur(arc,m,c,2.68,.606,.177,.94,.29,.621)
    b=B.lot('Porte occidentale • ferrures et lames',.002,2,'Mobilier')
    porte(b,m,c,2.68,.623,.644,.308,.921,'brun')
    for i in range(4):
        h=(i+1)*.166
        arc1.bloc(.81-.315*(i+1),.81-i*.315,c-.633,c+.633,-.022,h,'arc')
    arc1.bloc(-.953,.025,c-w-.09,c+w+.09,-.206,.012,'arc')
    for s in (-1,1):
        for i in range(3):
            y=c+s*.741;arc1.bloc(-.528,.038,y-.109,y+.109,.222*i,.222*(i+1)-.005,'fin')
    for s in (-1,1):
        y=c+s*.81
        for i in range(9):
            arc1.bloc(-.481,-.299,y-.04,y+.04,.645+.279*i,.92+.279*i,'arc')
    arc1.bloc(-.95,-.44,c-.627,c+.627,.451,.664,'arc')
def est(B,face,fond,arc):
    m=murx(L)
    z=2.675;r=.679
    p=og.cote((-R,-.13),(R,-.13),True)-ouverture(SEUIL,z,r,-.22)
    # Rupture d'appareil au-dessus de l'autel.
    q=rect(-1.59,4.745,1.418,7.)
    moellons(face,fond,m,p-q,.174,.264)
    assises(face,fond,m,q.intersection(p),.216,.387,'moellon')
    claveaux(arc,m,SEUIL,z,r,.265,-.037,.572,13,pieds=-.03)
    degrees=B.lot('Sept marches, repos et arc biaise vers le treuil',.0041,2)
    for i in range(7):
        z0=NIVEAU*(i+1)/7
        a=L-1.213+.261*i
        t=SEUIL+uni(-.238,.238)
        for y,Y in [(SEUIL-r-.056,t-.0028),(t+.0028,SEUIL+r+.056)]:
            degrees.bloc(a,a+.269,y,Y,-.02,z0,'fin' if i%3 else 'arc')
    # Semelles en retrait des joints pour que les marches restent closes.
    for i in range(7):
        a=L-1.213+.261*i
        degrees.bloc(a+.009,a+.261,SEUIL-r-.048,SEUIL+r+.048,-.145,NIVEAU*(i+1)/7-.008,'joint')
    # Prolongement ajusté à la face intérieure du mur ouest du poulain.
    def table(u,v,d):
        return (L+d+(u-SEUIL)*math.tan(OBLIQUE)*(d-.45)/(2.068-.45),u,v)
    for a,b in zip([.506,.929,1.309,1.73],[.929,1.309,1.73,2.071]):
        claveaux(degrees,table,SEUIL,z,r,.194,a,b-.0033,11,pieds=NIVEAU-.063)
    degrees.prisme([[table(SEUIL+s*(r+.092),v,d) for s,v in [(-1,NIVEAU-.262),(1,NIVEAU-.262),(1,NIVEAU),(-1,NIVEAU)]] for d in [.61,2.091]],'fin')
    # Remplacement du pan plein côté Roue. Les deux tableaux se rejoignent
    # selon l'angle réel des repères de construction des deux modules.
    def mur(u,v,d):return LOCAL.inverted()@V((-5.096-d,u,v))
    vv=B.lot('Roue • face occidentale percée',0,2,'Raccord')
    cc=B.lot('Roue • arc de la communication',.003,2,'Raccord')
    rw=r/math.cos(OBLIQUE)
    assises(vv,vv,mur,rect(1.967,-.259,12.716,5.582)-ouverture(PORTE,z-NIVEAU,rw,-.304,r),.202,.377,'fin',couche=.307)
    arcsur(cc,mur,PORTE,z-NIVEAU,rw,.195,.296,r)
def pavement(B):
    pave=B.lot('Tomettes • losanges et doubles filets',.0014,1,'Sol')
    fond=B.lot('Lit de pose et cage du petit escalier',0,1,'Sol')
    rec=rect(-.106,-R-.033,L+.082,R+.023)-rect(-.2,-R+.001,2.948,-1.624)
    fond.extrusion(rec,sol,-.181,-.004,'sable')
    # Alternance de carrés sur pointe, de champs droits et de filets diagonaux.
    pas=.1454
    def losange(x,y):
        return abs(x-.147)+abs(y+.042)
    from shapely import Polygon
    # Calepinage géométrique, six carreaux sur la diagonale de chaque médaillon.
    taille=pas*5*sqrt(2)
    champs=[]
    for i in range(-1,16):
        for j in range(-4,5):
            if (i+j)%2:continue
            u=i*taille+.333;v=j*taille
            champs.append(Polygon([(u+taille,v),(u,v+taille),(u-taille,v),(u,v-taille)]).buffer(-.074))
    centres=shp.union_all(champs)
    def carreler(src,pas,angle):
        rp=affinity.rotate(src,-angle,origin=(0,0))
        a,b,A,B=rp.bounds
        for i in range(math.floor(a/pas),math.ceil(A/pas)):
            for j in range(math.floor(b/pas),math.ceil(B/pas)):
                q=rect(pas*i+.0034,pas*j+.0034,pas*(i+1)-.0034,pas*(j+1)-.0034)
                if not rp.intersects(q):continue
                p=q if rp.contains(q) else q.intersection(rp)
                for k in composants(p):
                    if k.area>.00024:pave.extrusion(affinity.rotate(k,angle,origin=(0,0)),sol,-.045,uni(-.0017,.0013),'terre')
    carreler(rec-centres,pas,45)
    for i,pol in enumerate([shp.union_all(champs[::2]),shp.union_all(champs[1::2])]):
        carreler(pol.intersection(rec),pas,[0,45][i])
    # Trémie de la descente, comme sur la fig. 284.
    petit=B.lot('Escalier sud-ouest • descente',.004,2,'Sol')
    for i in range(11):
        petit.bloc(2.95-.306*(i+1),2.954-.306*i,-R,-1.607,-2.37,-.164*(i+1),'pave')
    fond.bloc(2.927,2.984,-R-.161,-1.57,-2.353,-.002,"fin")
    fond.bloc(-.47,-.211,-R-.13,-1.618,-2.44,.001,"fin")
    fond.bloc(-.24,3.,-R-.13,-1.618,-2.484,-2.317,"noir")
    for x in (-R-.019,-1.623):fond.bloc(-.29,2.968,x-.066,x+.036,-2.261,-.002,'fin')
def dresser(B):
    face=B.lot('Parement • murs longitudinaux')
    moellon=B.lot('Pierre éclatée • revers et chevet')
    fond=B.lot('Joints à la chaux • enveloppe')
    arc=B.lot('Piédroits, voussoirs et niches',.0038)
    # Contre-joints noyés derrière les quatre chaînes d'angle des murs.
    for x in (-.132,L+.132):
        for y in (-R-.132,R+.132):
            fond.bloc(x-.139,x+.139,y-.139,y+.139,-.204,3.323,'joint')
    # Fermer également la semelle au dos des deux décharges.
    fond.bloc(-.23,L+.237,R+.029,R+.687,-.249,-.052,'joint')
    og.batir(B)
    panneaux_sud(B,face,fond,arc)
    mur_nord(B,face,fond,arc)
    ouest(B,moellon,fond,arc)
    est(B,moellon,fond,arc)
    pavement(B)
