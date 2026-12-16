from metier import *
def corbeille(t,x,y):
    c=x,y
    t.bloc(x-.361,x+.361,y-.361,y+.361,-.04,.091,'base')
    lathe(t,c,[(.086,.355),(.141,.331),(.148,.293),(.179,.29),(.20,.262),(.209,.269),(.253,.231)],'granit')
    for a,b in [(.25,1.093),(1.097,1.91)]:
        lathe(t,c,[(a,.223),(a+.018,.23),(b-.008,.229),(b,.224)],'fut',48)
    lathe(t,c,[(1.886,.232),(1.913,.265),(1.947,.262),(1.966,.23),(2.111,.292),(2.198,.324),(2.284,.353)],'calcaire',40)
    for i in range(12):
        a=tau*i/12
        def pt(ep,width,h):
            return x+ep*cos(a)-width*sin(a),y+ep*sin(a)+width*cos(a),h
        for s in [-1,1]:
            lits=[]
            for j in range(11):
                q=j/10;r=.23+.105*q+.044*q*q
                h=1.965+.228*q+.034*sin(q*pi);w=.006+.064*sin(q*pi*.87)
                lits.append([pt(r+w*u,.039*q*s+w*v,h) for u,v in [(0,-1),(-.33,0),(0,1),(.25,.6),(.47,0),(.25,-.6)]])
            t.prisme(lits,'calcaire')
            olive(t,pt(.356,.043*s,2.188),.044,.044,.047,'calcaire')
    lathe(t,c,[(2.243,.355),(2.277,.397),(2.299,.389),(2.33,.425),(2.374,.425)],'arc',8,pi/8)
    for z,r,v in [(1.926,.257,.017),(.206,.27,.02),(2.256,.366,.021)]:t.tore((x,y,z),(1,0,0),(0,1,0),r,r,v,'granit',40,9)
def petite_salle(b):
    p=b.lot('Parements et ébrasements',A)
    t=b.lot('Dallage de l’avant-salle',A,.0022)
    v=b.lot('Quatre quartiers par travée',V1)
    r=b.lot('Rouleaux, ogives et tores',V1,.002)
    f=b.lot('Colonne et corbeille à crochets',V1,.0012)
    pave(t,rect(O-.004,S-.004,EST+.004,N+.004),.604,.825)
    corbeille(f,CX,CY)
    for x,X1 in [(O,CX),(CX,EST)]:
        for y,Y1 in [(S,CY),(CY,N)]:
            voute(v,x,X1,y,Y1,2.34,4.05,'croûte',.337,.011)
            for c,d in [((x,y),(X1,Y1)),((x,Y1),(X1,y))]:
                ogive(r,c,d,2.32,4.035,.098,.337,'rose')
            x1=(x+X1)/2;y1=(y+Y1)/2
            lathe(f,(x1,y1),[(3.83,.060),(3.874,.128),(3.913,.151),(4.104,.142)],'calcaire',10)
            for j in range(7):olive(f,(x1+.083*cos(j*tau/7),y1+.083*sin(j*tau/7),3.864),.046,.047,.039,'arc')
    for x in [O,CX,EST]:
        for y,end in [(S,CY),(CY,N)]:ogive(r,(x,y),(x,end),2.318,4.038,.122,.337)
    for y in [S,CY,N]:
        for x,end in [(O,CX),(CX,EST)]:ogive(r,(x,y),(end,y),2.318,4.038,.119,.337)
    for x in [O,CX,EST]:
        for y in [S,CY,N]:
            if x==CX and y==CY:continue
            lathe(f,(x,y),[(1.846,.057),(1.959,.139),(2.179,.218),(2.207,.24),(2.23,.25),(2.276,.287),(2.35,.29)],'calcaire',12)
    # Le soupirail monte dans l'épaisseur du mur vers le flanc du cloître.
    g=mury(N)
    forme=rect(.71,2.365,1.58,3.189)
    rang(p,g,rect(O-.08,-.1,EST+.05,4.26)-forme,.208,.363,'moellon',t=.44)
    t.extrusion(rect(.65,2.315,1.64,2.384),g,-.12,.52,'granit')
    for j in range(3):t.barre((.913+j*.226,N+.358,2.367),(.913+j*.226,N+.358,3.19),.013,'fer')
    for x in (.704,1.582):t.bloc(x-.07,x+.014,N+.375,N+1.10,2.316,4.02,'granit')
    t.bloc(.679,1.628,N+.4,N+1.08,2.335,2.38,'granit')
    t.bloc(.67,1.61,N+1.06,N+1.15,2.25,4.085,'chaux')
    rang(p,mury(S,-1),rect(O-.04,-.05,EST+.05,4.28),.221,.443,'moellon')
    # La porte occidentale rejoint l'arc du vestibule déjà en place dans la scène 23.
    c=1.756
    g=murx(O,-1)
    rang(p,g,rect(S,-.09,N,4.2)-cintre(c,1.944,.612),.245,.405,'moellon',t=.179)
    # Le dos du mur suit le parement MV, oblique de 9,2° dans le repère TC.
    # On prolonge son fruit en plan jusqu'au retour sud, sans déplacer le vestibule.
    def jointure(y,h,d):return (O-.092+d*(-2.43+.162*(y-1.764)-O+.092),y,h)
    t.extrusion(rect(S-.016,-.154,N+.035,4.21)-cintre(c,1.932,.592,-.023),jointure,0,1,'moellon')
    tunnel(t,g,c,1.934,.606,.285)
    t.bloc(-2.53,O+.014,c-.595,c+.595,-.153,-.002,'pave')
    # La reprise de l'arc rampant est dissymétrique.
    g=murx(EST)
    def biais(a,z,d):return g(a,z-.18*(a-1.27),d)
    decoupe=cintre(1.27,1.997,.89,-.43)
    from shapely.affinity import affine_transform
    rang(p,g,rect(S,-.13,N,4.285)-affine_transform(decoupe,[1,0,-.18,1,0,.18*1.27]),.262,.437,'granit',t=.335)
    claveaux(t,biais,1.27,1.992,.882,.214,-.045,.353,15,pieds=-.20)
    # Quelques fragments de roche au pied du bouchage.
    for j in range(7):
        x=uni(.8,1.78);y=uni(-3.07,-2.86);taille=uni(.159,.325)
        t.prisme([[(x+cos(a)*k*taille,y+sin(a)*k*taille,z*taille) for a in progression(0,2*pi,6)[:-1]] for k,z in [(1,-.06),(.91,.38),(.33,uni(.8,1.73))]],'brut')
def passage(b):
    p=b.lot('Parois du passage et reprise arrondie',B)
    t=b.lot('Seuils du passage',B,.002)
    l=EST+.26;L=X-.16
    g=lambda x,z,d:(x,1.27-.14*(x-l)+d,z)
    pave(t,Polygon([(x,g(x,0,r)[1]) for x,r in [(EST,-.954),(X,-.954),(X,.954),(EST,.954)]]),.476,.636)
    # Lit entre le portail biais et le départ des dalles.
    t.bloc(EST-.02,EST+.354,.341,2.209,-.186,-.003,'pave')
    for s in (-1,1):
        w=lambda x,z,d:g(x,z,s*(.932+d))
        rang(p,w,rect(l-.06,-.09,L+.066,2.07),.256,.395,'moellon')
    def mp(y,z,x):return g(x,z,y)
    arc(p,mp,l-.105,L+.12,0,1.963,.941,'parement',15,.371)
    for x in [3.04,5.76]:
        claveaux(t,lambda y,z,d:mp(y,z,x+d),0,1.957,.855,.139,-.106,.106,15,pieds=0.)
    # Reprise en quart de cercle contre le côté méridional de la travée de transition.
    def courbe(u,z,d):return (EST+1.018-(1.-d)*cos(u),.425-(1.-d)*sin(u),z)
    for i in range(10):
        a,b0=.245*i,.245*(i+1)
        for j in range(5):
            u=j*pi/10
            p.prisme([[courbe(v,z,d) for z,d in [(a,0),(a,.24),(b0-.006,.24),(b0-.006,0)]] for v in progression(u+.004,u+pi/10-.004,5)],'granit')
