"""L’Aquilon, volume intérieur. X vers l'est, Y vers le nord, Z = 0 au dallage."""
from piliers import *
E='Enveloppe'
J='Ébrasements et verrières'
F='Pavement'
B='Mobilier'
O='Escalier ouest et galerie 7'
YC=-1.678
def dallage(b):
    a=b.lot('Dalles à joints décalés',F,.004)
    fond=b.lot('Lit de pose',F)
    for x,X1,y,Y in [(-.075,X[-1]+.09,-3.36,-2.524),(-.075,X[-1]+.09,-.832,3.378),(2.363,X[-1]+.09,-2.524,-.832)]:
        fond.bloc(x,X1,y,Y,-.232,-.016,'sable')
        ys=pas(y,Y,.581,.093)
        for g,h in zip(ys,ys[1:]):
            xs=pas(x,X1,uni(.742,.958),.221)
            for i,j in zip(xs,xs[1:]):
                k=.004;a.bloc(i+k,j-k,g+k,h-k,-.095,uni(-.0032,.002),'pave')
def fenetre(b,c,h,r,bas,prof,grand=False):
    p=b.lot(('Grande baie nord' if grand else 'Jour nord')+' • %.2f'%c,J,.002)
    mp=mury(N)
    niche(p,mp,c,h,r,prof,'moellon','arc',.228,bas,False)
    mur(p,lambda u,v,d:(u,N+v,bas-d),rect(c-r,-.026,c+r,prof),.323,.45,'granit',-.025)
    # Étroite gorge, ferronnerie extérieure et verre mince sans panneau lumineux.
    R=r*(.78 if grand else .629)
    zone=cintre(c,h,r+.028,bas-.014)-cintre(c,h,R,bas-.071)
    p.extrusion(zone,mp,prof-.041,prof+.136,'granit')
    claveaux(p,mp,c,h,R,r-R+.021,prof-.059,prof+.23,13,pieds=bas)
    f=b.lot('Fers • %.2f'%c,J,.001)
    for x in progression(c-R,c+R,max(2,round(2*R/.298))):
        z=h+sqrt(max(0,R*R-(x-c)**2))
        f.barre((x,N+prof+.058,bas),(x,N+prof+.058,z+.024),.012,'fer',8)
    for z in progression(bas,h+R,round((h+R-bas)/.42))[:-1]:
        dx=sqrt(max(0,R**2-max(0,z-h)**2))+.027
        f.barre((c-dx,N+prof+.043,z),(c+dx,N+prof+.043,z),.012,'fer',8)
    v=b.lot('Verre nord • %.2f'%c,J)
    v.extrusion(cintre(c,h,R+.015,bas-.031),mp,prof+.09,prof+.095,'verre')
def murs(b):
    p=b.lot('Parement nord • reprises sur les deux baies de la salle 13',E)
    mp=mury(N)
    q=rect(-.13,-.083,X[-1]+.13,5.849)
    for c,h,r,z,t,gd in [(2.91,1.932,.371,.958,1.19,False),(5.408,2.21,.406,1.235,1.284,False),(9.459,2.968,1.137,1.759,.995,True)]:
        q-=cintre(c,h,r,z)
        fenetre(b,c,h,r,z,t,gd)
    # La deuxième arcade a été murée. Trace de l'arc et retour dans l'épaisseur du mur.
    for u,v in [(7.15,11.7),(11.7,16.35)]:
        cent=(u+v)*.5
        r=1.749;h=(2.639 if u<11 else 1.995)
        k=cintre(cent,h,r,-.019)
        if u>11:
            q-=k
            m=b.lot('Arcade obturée • côté de l’ancienne annexe',E)
            mur(m,mp,k.buffer(.017),.208,.339,'moellon',.334)
            intrados(m,mp,-.009,.338,cent,h,r,'granit',.319)
            for s in (-1,1):mur(m,murx(cent+s*r,s),rect(N,-.05,N+.34,h),.245,.394,'granit')
        voussure(p,mp,cent,h,r,.224,.154,'granit',-.039)
    mur(p,mp,q,.231,.417,'moellon',0,.74)
    # L'allège sous le grand jour porte des traces irrégulières d'humidité.
    a=b.lot('Allège nord • mousses et remontées',J)
    for i in range(7):
        for j in range(7):
            x=8.006+j*.405+(i%2)*.11;z=i*.221
            q=rect(x+.006,z+.004,x+.397,z+.217)
            pierre(a,q,mp,-.031,'algue' if (i<4 and uni(0,1)>.35+.105*i) or (i<6 and j in (0,6)) else 'moellon',.022)

    for i,(u,v) in enumerate(zip(X,X[1:])):
        p=b.lot('Parement sud • travée %d'%(i+1),E)
        mp=mury(-N,-1)
        q=rect(u-.014,-.101,v+.014,5.865)
        if i==1:
            # w, ancienne communication de lumière, sans issue vers Notre-Dame.
            c=4.246;h=3.919;r=.244
            q-=cintre(c,h,r,3.482)
            niche(p,mp,c,h,r,1.406,'moellon','granit',.158,3.482)
            p.bloc(c-r,c+r,-N-1.51,-N-.004,3.395,3.482,'granit')
        if i in (1,2,3):
            c=(u+v)/2
            l=c-1.518;t=c+1.518
            z=1.687 if i==1 else 2.149
            k=cintre(c,z,1.518,-.132)
            q-=k
            mur(p,mp,k.buffer(.022),.225,.361,'moellon',.347,.404)
            intrados(p,mp,-.025,.371,c,z,1.518,'granit',.46)
            voussure(p,mp,c,z,1.518,.223,.133,'granit',-.018)
            for s in (-1,1):mur(p,murx(c+s*1.518,s),rect(-N-.36,-.1,-N+.008,z),.272,.394,'granit')
            p.bloc(l,t,-N-.38,-N+.02,-.12,.063,'granit')
        mur(p,mp,q,.249,.427,'granit',0,.622)
    p=b.lot('Mur est et retour de la cage d’escalier',E)
    mur(p,murx(X[-1]),rect(-.927,-.12,N+.106,5.894),.227,.392,'moellon',0,.62)
    p.bloc(14.154,16.69,-3.49,-.47,-.22,2.238,'joint')
    mur(p,mury(-.714),rect(14.156,.004,17.93,5.88),.257,.481,'granit',0,.423)
    # Du côté nord de la cage il faut une seconde face dirigée vers le nord.
    mur(p,mury(-.252,-1),rect(14.152,-.038,16.377,5.85),.223,.422,'granit',0,.305)
    mur(p,murx(14.171,-1),rect(-.719,-.008,-.245,5.892),.247,.428,'granit',0,.072)
    p=b.lot('Pignon ouest et porte basse',E)
    ouverture=cintre(YC,.423,.727,-1.793)
    mur(p,murx(0,-1),rect(-N-.24,-1.78,N+.132,5.916)-ouverture,.223,.406,'moellon',0,1.893)
    f=b.lot('Plein cintre occidental • piédroits et embrasure',O,.0037)
    claveaux(f,murx(0,-1),YC,.423,.727,.256,-.076,.297,13,pieds=-1.53)
    intrados(f,murx(0,-1),.18,1.99,YC,.423,.727,'granit',.39)
    for s in (-1,1):
        mur(f,mury(YC+s*.727,s),rect(-2.006,-1.556,-.247,.423),.295,.432,'granit')
        mur(f,mury(YC+s*.846,s),rect(-.065,-1.565,2.459,.008),.262,.406,'granit')
    claveaux(f,murx(-1.972,1),YC,.423,.727,.254,-.022,.263,13,pieds=-1.59)
    q=b.lot('Retrait sur la galerie occidentale',O)
    mur(q,murx(-1.952),rect(-4.278,-1.58,3.4,2.446)-ouverture,.257,.421,'moellon',0,.124)
    mur(q,murx(-4.764,-1),rect(-4.278,-1.582,3.4,2.446),.231,.469,'moellon',0,.282)
    for s,y in [(-1,-4.26),(1,3.381)]:
        mur(q,mury(y,s),rect(-4.78,-1.58,-1.874,2.446),.229,.411,'granit')
    q.bloc(-4.82,-1.89,-4.42,3.42,1.771,1.987,'brut')
    # Les deux retours marquent les limites de la restitution du couloir.
    for y in (-3.35,.887):
        arc(q,mury(y),-4.78,-1.949,.17,z=.45,cle=1.744,ep=.274,ret=.16)
        for x in (-4.74,-2.035):q.bloc(x-.154,x+.154,y-.204,y+.204,-1.61,.48,'granit')
    d=b.lot('Sol du seuil bas',O,.004)
    d.bloc(-4.863,.449,-4.41,3.466,-1.803,-1.547,'sable')
    for k in range(6):
        for j in range(14):
            x=-4.807+k*.85;y=-4.32+j*.559
            d.bloc(x,x+.845,y,y+.552,-1.627,-1.53,'pave')
    # Deux strates de terre au-dessus et sous les voûtes, extérieures au volume utile.
    t=b.lot('Blocage au-dessus des reins',E)
    t.bloc(-.21,14.547,-3.31,3.32,5.759,5.977,'brut')
    t.bloc(14.49,16.53,-.262,3.36,5.759,5.977,'brut')
def mobilier(b):
    p=b.lot('Bancs mobiles du bas-côté nord',B,.0035)
    f=b.lot('Fers et chevilles des bancs',B,.0014)
    for x,y,L in [(3.96,2.49,1.946),(6.018,2.49,1.924),(9.21,2.26,2.796),(5.348,.61,2.823),(8.963,.616,2.419)]:
        for v in [y-.157,y+.004]:
            p.bloc(x-L/2,x+L/2,v,v+.152,.415,.464,'bois')
        for s in (-1,1):
            u=x+s*(L/2-.191)
            p.bloc(u-.052,u+.052,y-.181,y+.181,.361,.416,'brun')
            for j in (-1,1):
                yy=y+j*.123
                p.bloc(u-.038,u+.038,yy-.03,yy+.03,.015,.409,'brun')
                f.barre((u-.048,yy,.156),(u+.047,yy,.156),.013,'fer')
        p.bloc(x-L/2+.172,x+L/2-.17,y-.024,y+.024,.128,.192,'bois')
    # Deux torchères de guidage au sol près des embrasures.
    for x,y in ((3.92,3.11),(14.001,2.937)):
        f.bloc(x-.148,x+.148,y-.073,y+.073,.01,.119,'fer')
        f.bloc(x-.096,x+.096,y-.055,y+.061,.121,.124,'balise')

