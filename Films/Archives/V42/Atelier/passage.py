"""Restitution locale de l’angle nord-est. Coordonnées du master en mètres.
Les deux plans de circulation et la pente sont observés. Les organes porteurs
et la stéréotomie constituent une hypothèse démontable sous le relevé aérien.
"""
from maille import *
import numpy as np
from math import cos,sin,pi,hypot,sqrt,acos
COL='V42 • Passage de la Merveille'
NOM='V42 • '
Z0,Z1=51.93,54.75
CX,CY=44.85,47.02
R,r=4.94,2.34
YE=CY+R
YS,YA,YB=43.245,43.62,44.76
X0=42.24
N=16
def rive(y):
    # Arête ouest du tablier existant, non parallèle à Y.
    return 45.95426+(y-41.232635)*(46.09883-45.95426)/(55.048733-41.232635)
def retours(c):
    x,y,z=c
    return (47.61<x<48.90 and 45.18<y<50.08) or (43.28<x<46.21 and 44.06<y<52.22) or (42.12<x<=43.28 and 47.15<y<50.14)
def parapets(c):
    return c.z>52 and (c.x>47 or c.x<46.28)
TESTS={'Passage haut · barbacane':parapets,'Murets, terrasses et garde-corps':retours}
def bloc(m,P,z,h,mat=M_MOELLON):
    def niv(x,y,v):return v(x,y) if callable(v) else v
    m.prisme([(x,y,niv(x,y,z))for x,y in P],[(x,y,niv(x,y,h))for x,y in P],mat)
def box(m,x0,x1,y0,y1,z,h,mat=M_MOELLON):
    bloc(m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,h,mat)
def rampe(m,a,b,ray,mat=M_FER):
    A=Vector(a);B=Vector(b);t=(B-A).normalized()
    u=t.orthogonal().normalized()*ray;v=t.cross(u)
    ring=[u*cos(q*pi/5)+v*sin(q*pi/5) for q in range(10)]
    m.prisme([A+w for w in ring],[B+w for w in ring],mat)
def balcon(t,rho):
    return CX+rho*cos(t),CY+rho*sin(t)
def contour(t):
    # Abscisse curviligne en rive extérieure
    if t<0:return CX-R,CY+t,-1,0
    if t>R*pi/2:return CX+t-R*pi/2,YE,0,1
    a=pi-t/R
    return *balcon(a,R),cos(a),sin(a)
def uv(t,f):
    x,y,nx,ny=contour(t)
    return (x+nx*f,y+ny*f)
def tranche(m,a,b,l,h,z1,z2,mat):
    k=[(a,l),(b,l),(b,h),(a,h)]
    def couche(z):return [(*uv(t,v),z(t) if callable(z) else z) for t,v in k]
    m.prisme(couche(z1),couche(z2),mat)
def porte(A,B,P,centre,demi,base,montee,haut,epais,larg,bas,gauche,droite):
    """Arc surbaissé dans le développement P(s,profondeur), parement à l'extérieur."""
    rayon=(demi**2+montee**2)/(2*montee)
    phi=math.asin(demi/rayon)
    def clef(t,dr=0):
        return centre+(rayon+dr)*sin(t),base+montee-rayon+(rayon+dr)*cos(t)
    def extr(m,pts,c,d,mt):
        m.prisme([(*P(u,c),z) for u,z in pts],[(*P(u,d),z) for u,z in pts],mt)
    for x,x2 in [(gauche,centre-demi),(centre+demi,droite)]:
        extr(A,[(x,bas(x)),(x2,bas(x2)),(x2,haut),(x,haut)],-epais,0,M_MOELLON)
    # Joints ouverts de quelques millimètres entre les claveaux.
    for j in range(17):
        a,b=[phi*(2*i/17-1) for i in (j,j+1)]
        x,z=clef(a);u,h=clef(b)
        extr(A,[(x,z),(u,h),(u,haut),(x,haut)],-epais,0,M_MOELLON)
        plus=larg+(.055 if j==8 else 0)
        q=[clef(a+.002,-.018),clef(b-.002,-.018),clef(b-.002,plus),clef(a+.002,plus)]
        extr(B,q,-.014,.055+(j==8)*.026,M_TAILLE if j%4 else M_PT)
        extr(B,q,-epais-.032,-epais+.012,M_TAILLE)
    for s in (-1,1):
        u=centre+s*demi
        extr(B,[(u,base-.12),(u+s*(larg+.065),base-.12),(u+s*(larg+.065),base),(u,base)],-.015,.068,M_COURONNE)
        j=0
        while base-.13-.31*j>bas(u)+.04:
            z=base-.13-.31*j;v=u+s*(larg+(.07 if j%2==0 else .015))
            extr(B,[(u,max(z-.302,bas(u))),(v,max(z-.302,bas(u))),(v,z),(u,z)],-.012,.041,M_PT)
            j+=1

def construire(col):
    sections=[]
    def part(n):
        m=Maille(NOM+n);sections.append(m);return m
    A=part('01 · Piédroits et arcades')
    B=part('02 · Claveaux et sommiers')
    D=part('03 · Sol de la cour basse')
    M=part('04 · Ronde haute et escarpe')
    H=part('05 · Parapet et couvertines')
    E=part('06 · Volée de pierre et limon')
    L=part('07 · Retour couvert')
    T=part('08 · Couverture et rives')
    F=part('09 · Ferronnerie')
    J=part('10 · Dallage de granit')
    # Ouverture orientale portée par les murs V40 M110 et M155, conservés.
    est=lambda y,d:(48.405+.019*(y-43)+d,y)
    def bas(y):return 49.068-2.13*(y-42.44) if y<43 else 49.18+1.69*(y-43.68)
    porte(A,B,est,43.065,.62,49.68,.56,51.525,.735,.202,bas,41.41,44.95)
    def parement(m,y1,y2,deb,fin,z,h,mt):
        bloc(m,[est(y1,deb),est(y1,fin),est(y2,fin),est(y2,deb)],z,h,mt)
    parement(H,41.41,44.955,-.73,0,51.525,52.724,M_MOELLON)
    for u,v in zip(np.linspace(41.41,44.95,8),np.linspace(41.41,44.95,8)[1:]):
        parement(H,u+.003,v-.003,-.752,.033,52.724,52.86,M_COURONNE)
    # Le retour est de la V41 superposait des couronnements de deux altitudes.
    # Remplacement des deux polylignes par une paroi dont le nu s'arrondit devant la cour.
    # Les joues M110 et M155 et la reprise de M70 restent en place.
    def estx(y):
        return float(np.interp(y,[44.95,45.55,46.14,46.66,47.15,47.62,48.08,48.57,49.12,49.24,50.18],
            [48.442,48.372,48.328,48.401,48.498,48.518,48.501,48.414,48.387,48.413,48.427]))
    def intr(y):return 47.687+.0102*(y-44.95)
    def AE(y,e=0):return estx(y)+e,y
    def pose(m,a,b,base,sommet,mat,deb=0,fin=0):
        bloc(m,[(intr(a)-deb,a),AE(a,fin),AE(b,fin),(intr(b)-deb,b)],base,sommet,mat)
    for a,b in zip([44.95,45.55,46.14,46.66,47.15,47.62,48.08,48.57,49.12],
                   [45.55,46.14,46.66,47.15,47.62,48.08,48.57,49.12,49.24]):
        pose(A,a,b,42.66,52.725,M_MOELLON)
    # Ressaut de l'ancienne courtine. Asseoir chaque pièce sur son nu et combler le retour.
    bloc(A,[(intr(49.24),49.24),(48.084,49.24),(48.094,50.18),(intr(50.18),50.18)],42.62,52.725,M_MOELLON)
    for i in range(5):
        a,b=[49.24+j*.188 for j in (i,i+1)]
        bloc(A,[(48.084+.01*(a-49.24),a),AE(a),AE(b),(48.084+.01*(b-49.24),b)],
             lambda x,y:51.08+1.59*(y-49.24),52.725,M_MOELLON)
    for u,v in zip(np.linspace(44.95,50.18,12),np.linspace(44.95,50.18,12)[1:]):
        pose(H,u+.003,v-.003,52.725,52.86,M_COURONNE,.029,.035)
    # Quelques assises et un léger bandeau, liés à la courbure.
    for i in range(1,10):
        z=50.49+i*.222
        for a,b in zip(np.linspace(41.41,50.18,20+i%2),np.linspace(41.41,50.18,20+i%2)[1:]):
            def xt(y):return est(y,0)[0] if y<=44.95 else estx(y)
            bloc(H,[(xt(a)-.036,a+.005),(xt(a)+.018,a+.005),(xt(b)+.018,b-.005),(xt(b)-.036,b-.005)],
                 z,z+.213,M_PT if (i+round(2*a))%6 else M_TAILLE)
    # About du garde-corps nord, vers le mur M03. Conserver le sol du pont.
    bloc(A,[(45.635,YE),(rive(YE),YE),(46.065,52.49),(45.655,52.49)],51.28,52.773,M_MOELLON)
    bloc(H,[(45.601,YE),(rive(YE)+.023,YE),(46.083,52.39),(45.636,52.39)],52.773,52.9,M_COURONNE)
    # La nouvelle joue débute là où s'arrêtait le garde-corps ouest.
    box(A,45.78,46.085,41.966,YS,51.35,52.735)
    box(H,45.75,46.11,41.966,YS,52.735,52.85,M_COURONNE)
    # Passage en biais vers le jardin. Les appuis se posent sur M46 et M136.
    t0,t1=-1.38,pi*R/2+rive(YE)-CX
    g,fin=.32,3.98
    porte(A,B,uv,2.04,1.26,49.17,1.08,51.35,.61,.29,lambda s:46.12,g,fin)
    def suite(a,b,pas):
        return zip(*[np.linspace(a,b,1+math.ceil((b-a)/pas))[i:] for i in (0,1)])
    for a,b in list(suite(t0,g,.24))+list(suite(fin,t1,.20)):
        def zbase(t):
            return float(np.interp(t,[-1.38,.32,4,5.75,6.6,7.6,9],[47.02,47.02,46.94,46.94,48.06,49.34,50.77]))
        # Le fruit du soubassement reste celui de la V40. Un seul nu de parement.
        tranche(A,a,b,-.61,0,zbase,51.35,M_MOELLON)
        if a<g:
            tranche(A,a,b,-.605,-.035,46.13,47.02,M_MOELLON)
        elif a>fin-.01:
            tranche(A,a,b,-.605,-.295,45.25,zbase,M_MOELLON)
    # Masse intérieure. Dégager l'intégralité des pavés V26.
    for a,b in suite(0,pi*R/2,.27):
        tranche(A,a,b,r-R-.315,r-R+.078,45.15,51.35,M_MOELLON)
    box(A,CX,rive(CY+r),CY+r-.315,CY+r+.078,45,51.35)
    bloc(A,[(rive(CY+r)-.39,CY+r),(rive(CY+r),CY+r),(rive(YE),YE),(rive(YE)-.39,YE)],44.7,51.35)
    # Appui de l'escalier. L'intrados au débouché du tablier reste libre.
    box(A,39.06,40.46,43.19,45.64,46.24,51.35)
    box(A,40.46,42.19,43.22,43.99,46.65,51.35)
    # Deux niveaux de chemin de ronde. Couches jointives sans dalle double.
    xt=CX-r; zlit=Z1-.0075
    box(M,39.06,41.09,43.19,45.64,51.35,zlit)
    box(M,41.09,X0,YA,45.64,51.35,zlit)
    box(M,X0,xt,YB,45.64,51.35,zlit)
    box(M,CX-R,xt,45.64,CY,51.35,zlit)
    for a,b in suite(0,pi*R/2,.227):
        tranche(M,a,b,r-R,0,51.35,zlit,M_MOELLON)
    def bord(m,x,y,h,z,k,mat):
        bloc(m,[(x,y),(rive(y),y),(rive(h),h),(x,h)],z,k,mat)
    bord(M,CX,CY+r,YE,51.35,zlit,M_MOELLON)
    # Cour inscrite entre le retour haut et le tablier conservé.
    bord(D,xt,YB,CY,51.35,Z0-.0075,M_MOELLON)
    bord(D,CX,CY,CY+r,51.35,Z0-.0075,M_MOELLON)
    for a,b in suite(0,pi*R/2,.227):
        P=[(CX,CY),uv(a,r-R),uv(b,r-R)]
        bloc(D,P,51.35,Z0-.0075,M_MOELLON)
    # Dallage taillé au contour. Chaque pierre s'appuie sur le radier.
    import shapely as sh
    outline=[(39.06,43.19),(41.09,43.19),(41.09,YA),(X0,YA),(X0,YB),(xt,YB)]
    arc=np.linspace(0,pi*R/2,1+math.ceil(pi*R/.454))
    intpts=[uv(a,r-R)for a in arc]
    P=sh.Polygon(outline+intpts+[(rive(CY+r),CY+r),(rive(YE),YE)]+[uv(a,0)for a in arc[::-1]]+[(CX-R,45.64),(39.06,45.64)])
    Q=sh.Polygon([(xt,YB),(rive(YB),YB),(rive(CY+r),CY+r)]+intpts[::-1])
    rng=np.random.default_rng(42)
    for pol,z,h in [(P,zlit,Z1),(Q,Z0-.0075,Z0)]:
        x0,y0,x1,y1=pol.bounds
        for i,y in enumerate(np.arange(y0,y1,.419)):
            x=x0-.29*(i%2)
            while x<x1:
                u=x+rng.uniform(.512,.834)
                tile=sh.intersection(pol,sh.box(x+.003,y+.003,u-.003,y+.416))
                for morceau in sh.get_parts(tile):
                    if morceau.area>.00034:
                        pts=list(morceau.exterior.coords)[:-1]
                        bloc(J,pts,z,h-rng.uniform(.0002,.0027),M_PT if rng.random()<.77 else M_TAILLE)
                x=u
    # Parement extérieur, harpe et couvertines du retour.
    for a,b in list(suite(t0,0,.24))+list(suite(0,pi*R/2,.227))+list(suite(pi*R/2,t1,.25)):
        tranche(H,a,b,-.415,0,zlit,55.765,M_MOELLON)
    for a,b in suite(t0,t1,.51):
        tranche(H,a+.003,b-.003,-.452,.035,55.765,55.9,M_COURONNE)
    for a,b in suite(t0,t1,.49):
        tranche(H,a+.003,b-.003,-.04,.038,54.53,54.646,M_TAILLE)
    # Assises de granit du parapet et de l'encadrement. Les joints ne traversent pas le mur.
    for j in range(5):
        h=54.65+j*.222
        a=t0
        while a<t1-.02:
            b=min(t1,a+rng.uniform(.39,.66))
            tranche(H,a+.004,b-.004,-.025,rng.uniform(.011,.026),h,h+.213,M_PT if rng.random()<.76 else M_TAILLE)
            a=b
    for j in range(14):
        h=51.365+j*.225
        a=t0
        while a<t1-.02:
            b=min(t1,a+rng.uniform(.33,.63))
            tranche(M,a+.005,b-.005,-.026,rng.uniform(.008,.023),h,h+.214,M_PT if rng.random()<.71 else M_MOELLON)
            a=b
    bloc(H,[(rive(CY+r)-.315,CY+r),(rive(CY+r),CY+r),(rive(YE-.415),YE-.415),(rive(YE-.415)-.315,YE-.415)],zlit,55.765,M_MOELLON)
    for a,b in suite(CY+r,YE-.415,.57):
        bloc(H,[(rive(a)-.349,a+.003),(rive(a)+.03,a+.003),(rive(b)+.03,b-.003),(rive(b)-.349,b-.003)],55.765,55.9,M_COURONNE)
    # Escalier d'accès en pierre, seize hauteurs régulières jusqu'au tablier.
    def nez(i,y):return X0+(rive(y)-X0)*i/N
    def vol(i):return Z1-(Z1-Z0)*i/N
    for i in range(N):
        P=[(nez(i,YA),YA),(nez(i+1,YA),YA),(nez(i+1,YB),YB),(nez(i,YB),YB)]
        bloc(E,P,51.35,vol(i)-.083)
        bloc(E,[(a+(.016 if j in (1,2) else 0),b)for j,(a,b)in enumerate(P)],vol(i)-.083,vol(i),M_TAILLE)
    pente=lambda x,y:53.205+.682*(rive(y)-x)
    bord(E,41.09,YS,YA,51.35,lambda x,y:pente(x,y)-.114,M_MOELLON)
    for a,b in suite(41.09,rive(YS),.43):
        box(E,a+.003,b-.003,YS-.027,YA+.026,lambda x,y:pente(x,y)-.114,pente,M_COURONNE)
    # Garde-corps fin et démontable à l'intérieur. Son détail n'est pas résolu par le vol IGN.
    ligne=[(nez(i,YB)-.04,YB-.064,vol(i)) for i in range(N-1,-1,-3)]
    ligne+= [(xt-.073,YB+.15,Z1),(xt-.073,45.96,Z1)]+[(*uv(t,r-R+.073),Z1) for t in np.linspace(0,pi*R/2,9)]+[(rive(CY+r)-.31,CY+r+.073,Z1)]
    for j,(x,y,z) in enumerate(ligne):
        rampe(F,(x,y,z-.045),(x,y,z+.98),.019)
        if j:
            u,v,h=ligne[j-1]
            for d,ray in ((.49,.011),(.98,.023)):
                rampe(F,(u,v,h+d),(x,y,z+d),ray)
    # Petit volume en appentis. Pente relevée, baie proposée ouverte côté volée.
    toit=lambda x,y:58.454-.663*(x-38.8)-.102*(y-43.4)
    for x,X,y,Y in [(39.06,39.35,43.19,45.64),(39.35,41.09,43.19,43.54),(39.35,41.09,45.34,45.64),(40.83,41.09,43.54,43.75),(40.83,41.09,44.68,45.34)]:
        box(L,x,X,y,Y,zlit,lambda x,y:toit(x,y)-.095)
    box(L,40.83,41.09,43.75,44.68,56.56,lambda x,y:toit(x,y)-.095,M_TAILLE)
    box(T,38.965,41.174,43.095,45.75,lambda x,y:toit(x,y)-.117,lambda x,y:toit(x,y)-.014,M_ARDOISE)
    for i in range(14):
        x=38.965+i*2.209/14
        for y in np.arange(43.095-(i%2)*.103,45.75,.206):
            box(T,x,x+.1572,max(43.095,y+.002),min(45.75,y+.204),lambda x,y:toit(x,y)-.014,toit,M_ARDOISE)
    objets=[]
    for m in sections:
        obj=m.objet(col)
        obj['statut']='V42 · restitution interprétée sur IGN et plans Corroyer / Gout'
        objets.append(obj)
    return {o.name:len(o.data.polygons) for o in objets}
