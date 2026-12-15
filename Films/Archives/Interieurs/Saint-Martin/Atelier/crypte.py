"""Saint-Martin, transept sud. X vers l'abside, Y vers les Gros Piliers."""
from tailleur import *
# Les longueurs sont lues à l'échelle de la figure 16 de Corroyer, puis ajustées
# au bras sud du modèle. Les élévations sont des restitutions d'après les photos.
O,E=-4.36,3.42
R,H=4.29,3.58
C,A,F,S=-.32,1.935,5.15,4.21
XG,CG=2.802,3.065
ZS,ZV=2.172,3.659
MD=R*pi
class Ensemble:
    def __init__(self):self.liste=[]
    def lot(self,nom,bev=0,n=2,grp='Architecture'):
        a=Pierres(nom);self.liste.append((a,bev,n,grp));return a
def dresser(B):
    fond=B.lot('Joints • corps des murs')
    fac=B.lot('Granit • nez des assises',0)
    clave=B.lot('Claveaux • dos et piédroits',.0049)
    ret=B.lot('Retours et impostes',.006)
    BAD=B.lot('Petit appareil • enduit du berceau',.0011,1)
    # Intrados du berceau et arc doubleau médian sur deux dosserets.
    taillelits(BAD,fond,murx(0),R,H,O-.12,E+.07,large=.442,haut=.162)
    u=0.045
    for r,d,w in [(R-.243,.38,.332),(R-.103,.494,.212)]:
        claveaux(clave,murx(u),0,H,r,w,-d,d,53,jeu=.0032)
        tour(fond,murx(u),0,H,r+.012,w,-d+.009,d-.009,'joint',80)
    for sign in (-1,1):
        mp=mury(sign*(R-.294),sign)
        assises(ret,fond,mp,rect(u-.474,-.04,u+.474,H-.126),.296,.901,couche=.392,jeu=.005)
        for z,h,d,k in [(H-.161,.072,-.044,.528),(H-.092,.104,-.09,.57),(-.064,.19,-.03,.51)]:
            ret.extrusion(rect(u-k,z,u+k,z+h),mp,d,.389,'arc')
    # Fenêtres latérales du mur méridional, en meurtrière à fort ébrasement.
    sud=mury(-R,-1);nord=mury(R,1)
    zone=rect(O-.12,-.092,E+.04,H+.05)
    assises(fac,fond,nord,zone,.317,.555)
    trous=[(-2.614,1.624,2.698,.47), (1.619,1.69,2.73,.47)]
    for x,z,h,r in trous:
        zone=zone.difference(cintre(x,h,r,z))
        fenetre(B,sud,x,z,h,r,.283,1.052,ret,clave,fond)
    assises(fac,fond,sud,zone,.317,.563)
    # Façade intérieure, deux plans successifs devant le presbytère.
    est=murx(E)
    front=cintre(0,H,R+.075)
    seuil=cintre(CG,3.315,.646)
    front=front-cintre(C,4.022,2.364)-seuil
    assises(fac,fond,est,front,.31,.58,couche=.51)
    claveaux(clave,est,C,4.022,2.342,.338,-.111,.485,33,pieds=-.06)
    claveaux(clave,est,C,4.022,2.69,.179,-.036,.221,39)
    profond=murx(E+.456)
    front=cintre(C,4.022,2.382)-cintre(C,S,2.053)
    assises(fac,fond,profond,front,.274,.49,couche=.201)
    claveaux(clave,profond,C,S,2.045,.257,-.079,.235,31,pieds=-.08)
    claveaux(clave,est,CG,3.315,.643,.209,-.017,.407,17,pieds=.013)
    # Ébrasement de l'escalier oriental. Le coude indique le départ de la galerie.
    dem=E-.855
    for i in range(5):
        x=dem+i*.26
        ret.bloc(x,4.186,CG-.635,CG+.635,-.029,.152*(i+1),'pave')
        ret.bloc(x-.014,x+.041,CG-.641,CG+.641,.152*(i+1)-.052,.152*(i+1)+.003,'arc')
    ret.bloc(3.86,6.537,CG-.94,CG+2.234,.55,.756,'pave')
    for sign in (-1,1):
        mr=mury(CG+sign*.647,sign)
        assises(fac,fond,mr,rect(E+.235,.475,(4.795 if sign==1 else 6.59),3.34),.261,.44)
    taillelits(BAD,fond,ruban(0,0,CG),.664,3.315,E+.317,4.902,large=.324,haut=.148)
    assises(fac,fond,murx(6.42),rect(CG-.802,.56,CG+2.42,4.45)-cintre(CG+.04,2.692,.24,2.105),.259,.5)
    assises(fac,fond,mury(CG+2.169),rect(4.69,.511,6.51,4.374),.286,.452)
    fond.bloc(4.86,6.63,CG-.912,CG+2.44,3.985,4.128,'joint')
    # Le fond du départ de visite s'arrête avant le chœur.
    fond.bloc(4.681,4.8,CG+.623,CG+2.473,.512,4.16,'granit')
    vitrail(B,murx(6.42),CG+.04,2.105,2.692,.24,.296,False)
    # Revers occidental. Portail et vantail à droite visibles chez Gout fig. 54.
    ouest=murx(O,-1)
    p1=-2.233;p2=2.225
    zone=cintre(0,H,R+.061)-cintre(p1,3.02,1.18)-cintre(p2,3.067,1.471)-cintre(.023,5.801,.491,3.331)
    assises(fac,fond,ouest,zone,.29,.575,couche=.422)
    claveaux(clave,ouest,p1,3.02,1.176,.259,-.046,.508,25,pieds=-.022)
    claveaux(clave,ouest,p2,3.067,1.47,.212,-.025,.369,27,pieds=-.016)
    fenetre(B,ouest,.023,3.331,5.801,.491,.307,1.10,ret,clave,fond)
    p=murx(O-.354,-1)
    assises(fac,fond,p,cintre(p2,3.067,1.51)-cintre(p2-.294,2.065,.543,.205),.284,.558)
    claveaux(clave,p,p2-.294,2.065,.546,.148,-.055,.323,17,pieds=.208)
    ret.bloc(O-.719,O-.262,p2-.897,p2+.304,.018,.218,'arc')
    assises(fac,fond,p,cintre(p1,3.02,1.218)-cintre(p1,2.78,.928),.31,.521)
    claveaux(clave,p,p1,2.78,.928,.218,-.062,.75,23,pieds=.111)
    for sign in (-1,1):
        assises(fac,fond,mury(p1+sign*.937,sign),rect(O-1.83,.03,O-.817,2.81),.261,.437)
    taillelits(BAD,fond,ruban(0,0,p1),.943,2.78,O-1.89,O-.89,large=.381,haut=.157)
    for i in range(3):ret.bloc(O-2.216,O+.4-i*.316,p1-1.12,p1+1.12,-.021,.139*(i+1),'pave')
    ret.bloc(O-2.31,O-1.71,p1-1.138,p1+1.138,.399,.562,'arc')
    for j in range(5):
        ret.bloc(O-2.596-.28*j,O-2.285-.28*j,p1-1.33,p1+1.33,.045,.693+.133*j,'arc')
    # Dame de lumière côté cour. Réduction de la largeur derrière les piédroits.
    # Fond de la cour de sortie, derrière les marches, pour conserver le relief en contre-jour.
    assises(fac,fond,murx(O-4.31,-1),rect(p1-2.321,.058,p1+2.725,5.78),.321,.565)
    for i in range(5):
        x=O-2.46-i*.355
        ret.bloc(x-.347,x,p1-1.24,p1-1.124,.595,.956+i*.133,'arc')
    for i in (-1,1):fond.bloc(O-1.982,O-1.837,p1+.953*i-.124,p1+.953*i+.124,0,3.65,'granit')
    abside(B,fac,fond,BAD,clave,ret)
def fenetre(B,mp,c,z,h,r,w,prof,ret,clave,fond):
    claveaux(clave,mp,c,h,r,.169,-.021,.145,17,pieds=z-.018)
    ret.extrusion(rect(c-r-.136,z-.121,c+r+.136,z+.006),mp,-.039,prof,'arc')
    for sign in [-1,1]:
        for i in range(5):
            ret.prisme([[mp(c+sign*(r*(1-t)+w*t+a),k,prof*t) for a,k in ((0,z+i*(h-z)/5),(.253,z+i*(h-z)/5),(.253,z+(i+1)*(h-z)/5),(0,z+(i+1)*(h-z)/5))] for t in [0,1]],'arc')
    for i in range(23):
        clave.prisme([[mp(c+R*cos(t),h+R*sin(t),d) for R,d in [(r,0),(r+.231,0),(w+.24,prof),(w,prof)]] for t in progression(pi*i/23,pi*(i+1)/23,3)],'arc')
    ret.prisme([[mp(c+sign*a,Z,d) for a,Z,d in ((r,z,0),(w,z+.296,prof),(w,z-.059,prof),(r,z-.097,0))] for sign in [-1,1]],'granit')
    vitrail(B,mp,c,z+.295,h,w,prof-.035,False)
def abside(B,fac,fond,BAD,clave,ret):
    # Travée droite, puis murs rayonnants et calotte de l'hémicycle.
    for sign in (-1,1):
        assises(fac,fond,mury(C+sign*2.052,sign),rect(E+.56,-.09,F+.173,S+.01),.274,.522)
    taillelits(BAD,fond,ruban(0,0,C),2.054,S,E+.534,F+.19,large=.326,haut=.149)
    claveaux(clave,murx(F),C,S,A-.006,.193,-.188,.127,35,pieds=-.075)
    def ronde(t,u,d):
        return (F+(A+d)*cos(t/A),C+(A+d)*sin(t/A),u)
    # Découper dans le déroulé du cylindre, puis cintrer chaque assise.
    r=.539
    trou=cintre(0,ZV,r,ZS)
    zone=rect(-A*pi/2,-.071,A*pi/2,S+.027)-trou
    lits=pas(-.071,S+.027,.271,.095)
    for z,Z in zip(lits,lits[1:]):
        for u,U in zip(progression(-A*pi/2,A*pi/2,50),progression(-A*pi/2,A*pi/2,50)[1:]):
            fond.extrusion((rect(u,z,U,Z)-trou).simplify(.0002),ronde,.005,.27,'joint')
        xs=pas(-A*pi/2,A*pi/2,.488,.25)
        for u,U in zip(xs,xs[1:]):
            q=(rect(u+.007,z+.006,U-.007,Z-.006)-trou).simplify(.001)
            for p in composants(q):
                if p.area>.001:
                    pare(fac,p,ronde,0,'granit')
    # Coupole en cul-de-four. Le dernier rang se ferme en un seul point.
    def coup(t,a,R):return (F+cos(a)*cos(t)*R,C+sin(a)*cos(t)*R,S+sin(t)*R)
    def calotte(lot,lo,hi,a,b,t,T,mat):
        lot.prisme([[coup(v,u,r) for v,r in [(t,lo),(T,lo),(T,hi),(t,hi)]]
            for u in progression(a,b,max(2,ceil((b-a)*29)))],mat)
    ls=progression(0,pi/2-.034,18)
    for t,T in zip(ls,ls[1:]):
        calotte(fond,A+.009,A+.176,-pi/2,pi/2,t,T,'joint')
        angles=pas(-pi/2,pi/2,.144/max(.2,cos(t)),.23)
        for a,b in zip(angles,angles[1:]):
            calotte(BAD,A+uni(-.004,.006),A+.035,a+.0007,b-.0007,t+.0004,T-.0004,'chaux')
    fond.bloc(F-.06,F+.099,C-.091,C+.091,S+A-.008,S+A+.115,'chaux')
    # Ébrasement de l'unique baie d'axe. Pierre en éventail et marches de l'appui.
    mp=murx(F+A)
    prof=.658;w=.391
    for s in [-1,1]:
        for j in range(6):
            z=ZS+j*(ZV-ZS)/6
            ret.prisme([[mp(C+s*(r*(1-t)+w*t+d),v,-.088+.78*t) for d,v in ((0,z),(.176,z),(.176,z+(ZV-ZS)/6),(0,z+(ZV-ZS)/6))] for t in [0.,1.]],'arc')
    for i in range(23):
        l=uni(.135,.242)
        clave.prisme([[mp(C+R*cos(t),ZV+R*sin(t),d) for R,d in ((r,-.14),(r+l,-.175),(w+l,.759),(w,.759))]
                      for t in progression(i*pi/23,(i+1)*pi/23,2)],'arc')
    for i in range(3):
        ret.bloc(F+A-.133+.206*i,F+A+.75,C-.58,C+.58,ZS-.14,ZS+.055+i*.135,'arc')
    # Reprises en blocage au-dessus de la baie, moellons aux arêtes éclatées.
    for i in range(23):
        a=pi*(i+.01)/23;b=pi*(i+.97)/23
        r0=r+uni(.074,.124)
        for j in range(3):
            r1=r0+uni(.085,.144)
            def bord(t,R,d):
                y=R*cos(t);z=ZV+R*sin(t)
                v=math.sqrt(max(.15,A*A-y*y-max(0,z-S)**2))-A
                return mp(C+y,z,v+d)
            t=uni(-.037,-.011) if j else uni(-.072,-.034)
            clave.prisme([[bord(x,u,d) for u,d in ((r0,t),(r1,t+.009),(r1,.076),(r0,.076))] for x in [a,b]],'arc')
            r0=r1
    vitrail(B,mp,C,ZS+.321,ZV,w,prof,True)
def vitrail(B,mp,c,bas,h,r,d,axe):
    # Chaque losange contient deux interfaces. Vergettes, barlotières et plombs sont indépendants.
    vit=B.lot('Grisaille • '+('abside' if axe else 'jour '+str(round(c,2))),0,1,'Verre')
    fer=B.lot('Plombs • '+('est' if axe else str(round(c,2))),0,1,'Verre')
    forme=cintre(c,h,r+.014,bas-.012)
    def tige(a,b,k,y=0):
        fer.barre(mp(*a,d-.018+y),mp(*b,d-.018+y),k,'plomb',8)
    if axe:
        # Photographie 027, Dennis G. Jarvis. Trois barlotières et filets noués,
        # le long de dix files de verres. La trame suit la tête cintrée.
        pasx=2*r/10
        pasz=(h-bas)/8.45
        def rognage(p,q,rayon=.0031):
            a=shp.LineString([p,q]).intersection(forme)
            if a.geom_type=='LineString' and a.length>.0008:
                tige(a.coords[0],a.coords[-1],rayon,.012)
        nrows=12
        for j in range(nrows):
            z=bas+pasz*j
            for k in range(10):
                x=c-r+pasx*k
                pp=forme.intersection(rect(x-.00002,z,x+pasx+.00002,z+pasz))
                vit.extrusion(pp,mp,d-.002,d+.0022,alea.choice(['v1','v2','v0','v0','v3']))
                if k:rognage((x,z),(x,z+pasz),.00275)
                mid=z+.47*pasz
                for side in [-1,1]:
                    poly=[]
                    for t in progression(0,pi,10):
                        poly.append((x+.5*pasx*(1-cos(t)),mid+side*.461*pasx*(sin(t)**1.48)))
                    for a,b in zip(poly,poly[1:]):rognage(a,b,.0028)
            if j:rognage((c-r,z),(c+r,z),.0034)
        for z in [bas,bas+.245*(h+r-bas),bas+.49*(h+r-bas),bas+.735*(h+r-bas)]:
            rr=r if z<=h else math.sqrt(max(.0,r*r-(z-h)**2))
            tige((c-rr-.01,z),(c+rr+.01,z),.017)
    else:
        pasx=.088;pasz=.126
        for j in range(-2,int((h+r-bas)/pasz)+4):
            zz=bas+j*pasz
            for k in range(-9,10):
                if (k+j)%2:continue
                x=c+k*pasx
                if abs(x-c)>r+pasx+.025:continue
                car=Polygon([(x-pasx,zz),(x,zz-pasz),(x+pasx,zz),(x,zz+pasz)])
                for p in composants(forme.intersection(car)):
                    vit.extrusion(p,mp,d-.002,d+.0019,alea.choice(['v1','v2','v0','v0','v3']))
                    pts=list(p.exterior.coords)
                    for a,b in zip(pts,pts[1:]):
                        if a[1]<b[1] and math.dist(a,b)>.007:tige(a,b,.0042,.012)
        for z in progression(bas,h,4):
            tige((c-r-.02,z),(c+r+.02,z),.016)
    tige((c,bas-.01),(c,h+r+.019),.018)
    for u,v in zip(progression(0,pi,32),progression(0,pi,32)[1:]):
        tige((c+r*cos(u),h+r*sin(u)),(c+r*cos(v),h+r*sin(v)),.017)
    for s in (-1,1):tige((c+r*s,bas-.024),(c+r*s,h),.02)
def pavement(B):
    pave=B.lot('Dallage • pavés anciens',.0045,2,'Sol')
    f=B.lot('Lit de sable',0,1,'Sol')
    empreinte=rect(O-.32,-R-.09,E+.32,R+.09).union(rect(E-.25,C-2.23,F+.22,C+2.23)).union(shp.Point(F,C).buffer(A+.075,quad_segs=40))
    f.extrusion(empreinte,sol,-.235,-.014,'sable')
    graines=[]
    for j in range(69):
        y=-4.62+j*.14
        for i in range(67):
            x=O-.66+i*.193
            if alea.random()>.11:graines.append((x+uni(-.085,.085),y+uni(-.061,.061)))
    for face in shp.voronoi_polygons(shp.MultiPoint(graines)).geoms:
        if not face.intersects(empreinte):continue
        for q in composants(face.intersection(empreinte).buffer(-uni(.004,.008),join_style=2).simplify(.005)):
            if q.area<.002:continue
            points=list(q.exterior.coords)[:-1];cl=q.centroid
            u=uni(.001,.005)
            border=q.buffer(-.009,join_style=3)
            if border.is_empty:continue
            pave.prisme([[(x,y,-.042) for x,y in points],[(x,y,u-.012) for x,y in points],
                [(cl.x+(x-cl.x)*.941,cl.y+(y-cl.y)*.941,u+uni(-.002,.002)) for x,y in points]],'pave')

