"""Notre-Dame-sous-Terre. L’état visible restauré guide le dessin des deux vaisseaux."""
from appareil import *
from reperes import *
def nef(b):
    # Chacun des berceaux est porté par ses propres murs. Les hauteurs des
    # naissances diffèrent légèrement, les deux nefs n'ont pas la même largeur.
    for nom,x,y,Y,z in [('sud',T,S,-A,H),('nord',D,A,N,H+.043),('ouest',-.11,-4.438,.687,3.658),('couloir nord',-.123,2.341,4.316,3.448)]:
        p=b.lot('Berceau '+nom,'Berceaux')
        intrados(p,murx(0),x-.025,E+.166 if x>0 else T+.416 if nom=='ouest' else D+.196,(Y+y)/2,z,(Y-y)/2,'chaux',.324)
    p=b.lot('Mur médian • piles et percements','Arcades')
    f=b.lot('Deux grandes arcades de briques','Arcades')
    a=rect(D-.02,-.04,E+.062,H+.226)
    # Lier les piles au massif occidental et au pilier entre les deux absidioles.
    for u,v in OUVERTURES:
        a=a-cintre((u+v)/2,2.704,(v-u)/2)
    for s in [1,-1]:
        mp=mury(s*A,-s)
        mur(p,mp,a,.212,.364,'moellon',0,A+.013)
        for u,v in OUVERTURES:
            r=(v-u)/2;c=(v+u)/2
            voussure(f,mp,c,2.704,r,.298,.143,'terre',-.035)
            for g in [-1,1]:
                q=c+g*(r+.163)
                champ(f,mp,rect(q-.168,2.401,q+.168,2.723),.064,.298,d=-.024)
                p.extrusion(rect(q-.216,2.314,q+.216,2.419),mp,-.092,.091,'arc')
    for u,v in OUVERTURES:
        intrados(f,mury(-A),-.004,A*2+.004,(u+v)/2,2.704,(v-u)/2)
        for g in [u,v]:
            mp=murx(g,1 if g==v else -1)
            mur(p,mp,rect(-A,-.058,A,2.363),.242,.406,'granit')
            champ(f,mp,rect(-A,2.408,A,2.706),.062,.301)
            p.extrusion(rect(-A-.076,2.309,A+.074,2.419),mp,-.063,.084,'arc')
    # Diaphragme du passage vers la salle occidentale.
    y0=(S-A)/2;r=(-A-S)/2-.112
    for s in [-1,1]:
        m=murx(T+s*.17,-s)
        pl=b.lot('Grand arc transversal • '+('ouest' if s<0 else 'est'),'Arcades')
        surf=rect(S-.35,-.05,-A+.053,7.334)-cintre(y0,3.523,r)
        mur(pl,m,surf,.227,.412,'granit',0,.199)
        voussure(pl,m,y0,3.523,r,.249,.12,'arc',-.024)
    intrados(pl,murx(T),-.175,.175,y0,3.523,r,'chaux')
    for k in [-1,1]:mur(pl,mury(y0+k*r,k),rect(T-.191,0,T+.188,3.532),.278,.371,'granit')
    # Massif occidental. Un passage transversal relie les deux parties.
    p=b.lot('Revers du massif ouest','Murs')
    for g in [.687,2.341]:
        mp=mury(g,1 if g<1 else -1)
        q=rect(-.179,-.15,T+.236,5.982)-cintre(2.883,2.16,1.318)
        mur(p,mp,q,.206,.409,'granit')
        voussure(p,mp,2.883,2.16,1.318,.205,.132,'arc')
    intrados(p,mury(0),.681,2.357,2.883,2.16,1.318,'chaux')
    for k in [-1,1]:mur(p,murx(2.883+k*1.318,k),rect(.642,-.027,2.368,2.161),.249,.391,'moellon')
    mur(p,mury(-.704),rect(T-.023,-.047,D+.054,H+.15),.231,.416,'moellon')
    mur(p,mury(2.341,-1),rect(T-.019,-.046,D+.022,4.57),.218,.391,'granit')
    mur(p,murx(T),rect(-.742,-.056,2.43,5.968),.265,.418,'granit')
    # La face orientale du massif conserve une fente éclairée et une porte haute.
    mp=murx(D,-1)
    h=3.343;r=.548;u=2.977
    jour=cintre(1.489,3.62,.374,2.365)
    surf=rect(.434,-.048,4.119,7.31)-cintre(u,h,r)-jour
    mur(p,mp,surf,.205,.347,'granit')
    niche(p,mp,u,h,r,.289,'moellon','arc',.192,ferme=False)
    voussure(p,mp,1.489,3.62,.374,.192,.124)
    intrados(p,mp,0,.617,1.489,3.62,.374,'chaux')
    p.extrusion(rect(1.046,2.229,1.963,2.37),mp,-.057,.717,'granit')
    for g in [-1,1]:
        mur(p,mury(1.489+g*.374,g),rect(D-.629,2.36,D,3.631),.182,.303,'granit')
    p.extrusion(jour.buffer(.035),mp,.597,.605,'verre')
    p.extrusion(jour.buffer(.097),mp,.773,.852,'mur')
    # Jours en hauteur et embrasures latérales.
def murs(b):
    for face,y,d in [('N',N,1),('S',S,-1)]:
        mp=mury(y,d)
        p=b.lot('Long pan '+face)
        x0=D if face=='N' else T
        surf=rect(x0-.035,-.051,E+.245,H+.262)
        if face=='S':
            surf=surf-cintre(13.719,1.773,.836)
            niche(p,mp,13.719,1.773,.836,.813,'granit','arc',.156)
        for name,c,z,r in JOURS:
            if name!=face or c<D:continue
            surf=surf-cintre(c,z+.697,r,z)
        mur(p,mp,surf,.178,.354,'moellon',0,.27,.012,.018)
    p=b.lot('Murs de l’avant-nef')
    mur(p,mury(-4.438,-1),rect(-.119,-.041,T+.17,4.238),.23,.451,'granit')
    mur(p,mury(4.316),rect(-.133,-.057,D+.137,4.706)-cintre(3.327,3.276,.572,2.579),.202,.361,'moellon')
    # Épaulements de la partie occidentale.
    mur(p,murx(T),rect(-4.532,-.076,S+.019,5.327),.285,.392,'granit')
    mur(p,murx(D),rect(N-.017,-.05,4.4,5.21),.223,.379,'granit')
    mur(p,murx(O,-1),rect(-4.56,-.045,4.48,6.431)-cintre(-1.874,2.215,1.182),.246,.474,'granit')
    niche(p,murx(O,-1),-1.874,2.215,1.182,.763,'granit','arc',.247,ferme=False)
    # Les ébrasements sont fermés au-delà du verre, comme des puits de lumière.
    for face,c,z,r in JOURS:
        y,d=(S,-1) if face=='S' else (N if c>D else 4.316,1)
        mp=mury(y,d);h=z+.697
        f=b.lot('Jour '+face+' %.1f'%c,'Jours')
        voussure(f,mp,c,h,r,.152,.084,'terre')
        intrados(f,mp,0.,1.27,c,h,r,'chaux')
        for s in [-1,1]:
            mur(f,murx(c+s*r,s),rect(min(y,y+d*1.34),z,max(y,y+d*1.34),h+.03),.184,.271,'mur')
        f.extrusion(rect(c-r-.025,z-.079,c+r+.026,z+.007),mp,-.029,1.332,'granit')
        f.extrusion(cintre(c,h,r+.026,z-.03),mp,1.17,1.18,'verre')
        f.extrusion(cintre(c,h,r+.13,z-.061),mp,1.33,1.41,'chaux')
def choeurs(b):
    for j,(nom,c,X) in enumerate([('nord',CN,18.191),('sud',CS,18.536)]):
        side=1 if j==0 else -1
        r=1.085 if not j else 1.114
        h=2.565
        mp=murx(E)
        p=b.lot('Chœur '+nom+' • façade','Sanctuaires')
        q=rect(min(0,side*4.115),-.072,max(0,side*4.115),4.065)-cintre(c,h,r)
        mur(p,mp,q,.192,.331,'moellon')
        voussure(p,mp,c,h,r,.298,.154,'terre',-.037)
        for g in [-1,1]:champ(p,mp,rect(c+g*r-.021 if g>0 else c-r-.317,2.212,c+r+.317 if g>0 else c-r+.021,h),.059,.292,d=-.03)
        # Petite voûte en berceau et deux niches basses, ménagées dans les flancs.
        a=b.lot('Chœur '+nom+' • tribune et voûte','Berceaux')
        intrados(a,murx(0),E-.006,X+.12,c,h,r,'chaux',.243)
        a.bloc(E-.017,X+.041,c-1.952,c+1.953,3.85,4.069,'granit')
        intrados(a,murx(0),E-.015,X+.124,c-side*.166,H,1.64,'chaux')
        u=(X+E)/2+.092
        for s in [1,-1]:
            y=c+s*r;plan=mury(y,s)
            w=.615
            q=rect(E-.014,.008,X+.031,h+.024)-cintre(u,.956,w,.318)
            mur(p,plan,q,.172,.29,'moellon')
            niche(p,plan,u,.956,w,.39,'moellon','terre',.174,.311)
            p.extrusion(rect(u-w-.066,.075,u+w+.061,.338),plan,-.044,.532,'granit')
            mur(a,mury(c-side*.166+s*1.64,s),rect(E,.0+4,X+.12,H+.182),.221,.397,'mur')
        mur(a,murx(X),rect(c-2.02,3.869,c+2.02,7.207),.223,.348,'granit')
        # Seuil surélevé et tablette des deux autels.
        p.extrusion(rect(c-r-.166,-.125,c+r+.166,.131),mp,-.176,X-E+.138,'base')
        p.bloc(E-.26,E-.02,c-r-.135,c+r+.135,.014,.136,'granit')
        back=b.lot('Chevet '+nom+' • maçonnerie','Sanctuaires')
        if j:
            F=murx(X);sur=rect(c-1.296,.094,c+1.293,3.911)
            par=Polygon([(c-.846,.477),(c+.846,.477)]+[(c+i*.846,2.262+.24*(1-i*i)) for i in progression(1,-1,30)])
            mur(back,F,sur-par,.213,.373,'moellon')
            back.extrusion(par.buffer(.092),F,.224,.387,'brut')
            from rocher import roche
            roche(b,F,c,par)
            for k in range(23):
                i=(k-11)*.074
                z=2.262+.24*(1-(i/.846)**2)
                back.extrusion(rect(c+i-.032,z,c+i+.032,z+.166),F,-.054,.079,'arc')
        else:
            mur(back,murx(X),rect(c-1.352,.074,c+1.35,3.917),.183,.317,'moellon')
