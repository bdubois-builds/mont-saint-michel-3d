from metier import *
def jour(t,p,c):
    # L'ébrasement converge vers la baie prenant son second jour au nord.
    z=3.06;r=.838;bas=1.051
    def arcpoint(a):
        return 1.14*(1-((abs(a)+.20)/1.20)**2)**.5/.986013
    def P(a,k,h=0):
        return (c+a*(r-.397*k+h),YN+1.877*k,z+arcpoint(a)*(1.-k*.328)+h)
    def claveau(k,a,b,l,d,m):
        p.prisme([[P(q,v,w) for v,w in [(l,0),(d,0),(d,.167),(l,.167)]] for q in progression(a,b,5)],m)
    # Lit continu derrière les joints ouverts, y compris au départ vertical.
    for i in range(14):
        a=i/7-1
        p.prisme([[P(q,v,w) for v,w in [(-.014,.008),(1.001,.008),(1.001,.177),(-.014,.177)]] for q in progression(a,a+1/7,6)],'joint',(1.,1.,1.,1.))
        for j in range(5):claveau(0,a+.001,a+1/7-.001,j*.2-.005,(j+1)*.2-.007,'parement')
        claveau(0,a+.0007,a+1/7-.0007,-.024,.022,'arc')
    for s in [-1,1]:
        def g(u,h,d):return c+s*(r-.397*u/1.877+d),YN+u,h
        rang(p,g,rect(-.02,bas,1.882,z+.018),.262,.453,'parement')
        t.bloc(min(c+s*r,c+s*(r+.204)),max(c+s*r,c+s*(r+.204)),YN-.034,YN+.066,bas,z,'arc')
        for j in range(7):
            a=bas+(z-bas)*j/7
            t.bloc(min(c+s*r,c+s*(r+.204)),max(c+s*r,c+s*(r+.204)),YN-.054,YN+.041,a,a+(z-bas)/7-.008,'arc')
    t.prisme([[(c+f*(r-.397*k+.039),YN+k*1.877,h) for f,h in [(-1,bas-.143),(1,bas-.143),(1,bas),(-1,bas)]] for k in [-.05,1]],'base')
    # Retour d'ébrasement. Le jour reste ouvert sur une seconde maçonnerie en retrait.
    rang(p,mury(YN+2.28),rect(c-.84,bas-.09,c+.85,4.51),.27,.43,'chaux',t=.118)
    poly=Polygon([(c-r,bas),(c+r,bas)]+[(c+a*r,z+arcpoint(a)) for a in progression(1,-1,60)])
    return poly
def nef(b):
    t=b.lot('Dallage de pierre, seuils et niche ouest',C,.002)
    pave(t,rect(X,YS,J,YN),.375,.498)
    p=b.lot('Deux travées et fenêtres ébrasées',C)
    v=b.lot('Pénétrations du berceau roman',D)
    for x,x1 in [(X-.02,K),(K,J+.02)]:
        voute(v,x,x1,YS-.046,YN+.046,3.24,6.395,'croûte',.0,.018)
    q=rect(X-.061,-.06,J+.074,6.515)
    for c in (8.612,13.282):q=q-jour(t,p,c)
    rang(p,mury(YN),q,.285,.453,'parement',t=.34)
    g=mury(YS,-1)
    r=.483;z=1.686;d=14.47
    rang(p,g,rect(X-.12,-.09,J+.055,6.524)-cintre(d,z,r),.288,.466,'parement')
    tunnel(t,g,d,z,r,1.142)
    t.bloc(d-r-.048,d+r+.048,YS-1.244,YS+.019,-.15,.003,'granit')
    # Retour étroit et obturé. Aucune communication vers les Gros Piliers n'est postulée.
    t.bloc(d-.614,16.672,YS-1.515,YS-1.1,-.02,2.283,'brut')
    t.bloc(d,16.672,YS-1.48,YS-.268,2.04,2.28,'brut')
    t.bloc(d+.422,16.672,YS-1.48,YS-.1,-.181,.012,'brut')
    # Départ de l'ancienne arcade en retrait derrière la porte occidentale.
    g=murx(X,-1);c=.02
    grand=cintre(c,2.14,1.712)
    rang(p,g,rect(YS-.06,-.082,YN+.06,6.5)-grand,.295,.509,'granit',t=.162)
    claveaux(t,g,c,2.14,1.708,.227,-.018,.229,21,pieds=0)
    g=murx(X-.186,-1)
    rang(p,g,grand-cintre(.591,1.69,.688),.26,.416,'parement',t=.235)
    tunnel(t,g,.591,1.681,.677,.271)
    t.bloc(X-.415,X+.01,-1.684,1.693,-.12,.002,'granit')
    # Pignon oriental et avant-chœur
    g=murx(J);dz=3.49
    rang(p,g,rect(YS-.069,-.082,YN+.053,6.57)-cintre(AY,dz,AR),.29,.452,'parement',t=.33)
    claveaux(t,g,AY,dz,AR-.012,.205,-.055,.345,25,'arc',pieds=0)
    arc(p,g,.22,AX-J+.031,AY,dz,AR,'parement',25,.42)
    for s in [-1,1]:
        rang(p,mury(AY+s*AR,s),rect(J+.11,-.10,AX+.02,dz+.019),.301,.427,'granit')
    # Deux négatifs de croix d'implantation et banc de roche au bas du mur sud.
    for i in range(6):
        q=X+.31+i*.39
        t.prisme([[(q+x,YS+y,z) for y,z in [(.0,-.02),(.47,-.04),(.48,.29),(.331,.48),(.00,.56)]] for x in (-.192,.19)],'brut')
def doubleau(b):
    p=b.lot('Piles et sommiers du grand doubleau',D)
    t=b.lot('Arc en plein cintre et parements',D,.0016)
    f=b.lot('Badigeon, joints peints et rinceaux',D)
    l=.755;R=2.817;h=3.218
    for s in [-1,1]:
        g=mury(Y+s*R,s)
        rang(p,g,rect(K-l,-.054,K+l,h),.318,.483,'granit',t=.331)
        for a in (K-l,K+l):
            rang(p,murx(a,-1 if a<K else 1),rect(min(Y+s*R,Y+s*3.14),-.017,max(Y+s*R,Y+s*3.14),h),.311,.405,'granit',t=.021)
        for xx,dep,z,u in [(.03,.036,h-.176,.092),(.06,.073,h-.086,.082),(.03,.024,.016,.119)]:
            t.extrusion(rect(K-l-xx,z,K+l+xx,z+u),g,-dep,.334,'arc')
    def mp(u,z,d):return K+d,u,z
    # La largeur des sommiers excède celle des lignes qui marquent les arêtes.
    arc(t,mp,-l,l,Y,h,R,'mur',33,.69)
    for sg in (-1,1):
        claveaux(t,murx(K+sg*l,-sg),Y,h,R-.009,.358,-.006,.122,31,'parement')
    # Deux frises inspirées de la planche VIII de Gout. La peinture est fragmentaire.
    def feuille(x,a,r):
        return (K+x,Y+r*cos(a/R),h+r*sin(a/R))
    def trait(pairs,width,m):
        if len(pairs)<2:return
        f.prisme([[feuille(x+v*width,a,R-e) for v,e in [(-1,.014),(1,.014),(1,.022),(-1,.022)]] for x,a in pairs],m)
    for sg in [-1,1]:
        for n in range(25):
            start=n*.35+.048
            if n in (6,7,14,18,19):continue
            for u in (.461,.638):trait([(sg*u,start+q*.35) for q in progression(0,1,11)],.007,'filet')
            trait([(sg*(.549+.062*sin(w*pi)),start+.35*w) for w in progression(0,1,13)],.009,'filet')
            # Volute terminale rentrée.
            for i in range(19):
                a=i*pi/11;c=(i+1)*pi/11
                def P(x):
                    u=.044-.0055*x
                    return feuille(sg*(.539+u*sin(x)),start+.173+u*cos(x),R-.023)
                f.barre(P(a),P(c),.007,'filet',5)
        for x in (.0,.233,.461):
            for j in range(19):
                if uni(0,1)<.27:continue
                y=.463*j
                trait([(sg*x,y+w*.463) for w in progression(0,1,7)],.0032,'gris')
                if x>0:f.barre(feuille(sg*(x-.232),y,R-.02),feuille(sg*x,y,R-.02),.0035,'gris',6)
def chevet(b):
    t=b.lot('Abside et cul-de-four',E)
    p=b.lot('Assises courbes et archivolte de la baie',E,.0012)
    f=b.lot('Verre clair, barlotières et plomb',E,.001)
    def circ(a,z,d):return AX+(AR+d)*cos(a/AR),AY+(AR+d)*sin(a/AR),z
    q=Polygon([(J-.02,AY-AR)]+[circ(a,0,0)[:2] for a in progression(-pi*AR/2,pi*AR/2,58)]+[(J-.02,AY+AR)])
    pave(t,q,.354,.473)
    dz=3.49
    # Cul-de-four par assises sphériques.
    for i in range(19):
        a0=-pi/2+i*pi/19;a1=a0+pi/19
        t.prisme([[(AX+r*cos(v)*cos(a),AY+r*cos(v)*sin(a),dz+r*sin(v)) for a,r in [(a0,AR),(a0,AR+.18),(a1,AR+.18),(a1,AR)]] for v in progression(0,pi/2-.0001,40)],'croûte')
    z=2.98;r=.407;bas=1.846
    poly=rect(-pi*AR/2,-.12,pi*AR/2,dz+.018)-cintre(0,z,.481,bas)
    # Une seule triangulation du mortier formerait des cordes traversant le sanctuaire.
    for i in range(48):
        a=-pi*AR/2+i*pi*AR/48
        t.extrusion(poly.intersection(rect(a,-.125,a+pi*AR/48,dz+.021)),circ,.027,.225,'joint',div=.24)
    for i in range(12):
        z1=i*dz/12;z2=(i+1)*dz/12
        w=pas(-pi*AR/2,pi*AR/2,uni(.365,.51),.24)
        for x,y in zip(w,w[1:]):
            sec=shp.intersection(rect(x+.005,z1+.006,y-.005,z2-.005),poly,grid_size=.0001)
            for q in composants(sec):p.extrusion(q,circ,uni(-.011,.006),.144,'granit',div=.137)
    g=murx(AX+AR-.06)
    tunnel(p,g,AY,z,r,.565,'arc',bas)
    p.bloc(AX+AR-.109,AX+AR+.545,AY-.488,AY+.488,bas-.104,bas,'arc')
    p.bloc(AX+AR-.122,AX+AR+.538,AY-.499,AY+.499,bas-.125,bas+.012,'parement')
    for sg in [-1,1]:
        rang(p,mury(AY+sg*.432,sg),rect(AX+AR+.091,bas-.011,AX+AR+.536,z+.035),.27,.387,'granit',t=.128)
    vitre=cintre(AY,z,r-.012,bas+.012)
    g=murx(AX+AR+.401)
    # Une seule peau sous le réseau pour éviter une seconde réflexion.
    points=list(vitre.exterior.coords)[:-1]
    f.piece([g(*a,0) for a in points],[tuple(range(len(points)))],'verre')
    from shapely import LineString
    def plomb(y1,z1,y2,z2,w=.0048):
        q=vitre.intersection(LineString([(y1,z1),(y2,z2)]))
        if q.geom_type=='LineString' and q.length>.003:
            f.barre(g(*q.coords[0],-.009),g(*q.coords[-1],-.009),w,'plomb',7)
    for a in progression(-.39,.39,8):plomb(AY+a,bas-.01,AY+a,z+.53,.007)
    for i in range(16):
        v=bas+.029+i*.096
        plomb(AY-.43,v,AY+.43,v,.006)
    for i in range(4):
        v=bas+.023+i*.377
        plomb(AY-.49,v,AY+.49,v,.021)
    claveaux(p,g,AY,z,r-.029,.078,-.044,.052,15,'plomb',pieds=bas)
    # Banc maçonné concentrique, avec interruption à l'axe.
    for sg in [-1,1]:
        for j in range(6):
            a=.277+j*.45
            p.prisme([[circ(sg*u,z,d) for z,d in [(0,-.393),(.45,-.393),(.475,-.347),(.47,.003),(-.012,.002)]] for u in progression(a,a+.442,5)],'parement')
