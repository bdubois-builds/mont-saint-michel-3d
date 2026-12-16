"""Les deux seuils du promenoir et le degré du Cellier. Repère commun des Chevaliers."""
from appareil import Corps,mur
from tailleur import *
from reperes import *
from matieres import fabriquer
M='01 • Vestibule et volées du promenoir'
T='02 • Les deux couloirs obliques'
V1='03 • Vis du massif nord-ouest'
V2='04 • Noyau et marches rayonnantes'
B='05 • Huisseries et balisage'
J='06 • Jours du massif'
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
def nord(b):
    # La première embrasure du promenoir est conservée de part en part.
    t=b.lot('Vestibule • pierres et sol',M,.0024)
    p=b.lot('Vestibule • assises biaises',M)
    f=b.lot('Passage oriental et témoin du retour',B,.002)
    sud=pm(27.665,-.216);nord=pm(27.665,3.207)
    xa,ya=-20.10,-24.99
    yb=-28.099
    q=Polygon([sud,(xa,yb),(xa,ya),(D,ya),(L,ya),nord])
    plancher(t,pl,q,-.189,0.)
    face(p,nord,(L,ya),1,-.11,3.63)
    face(p,(D,ya),(xa,ya),1,-.11,3.63)
    face(p,sud,(xa,yb),-1,-.11,3.63)
    g=murx(xa)
    ct=-26.477
    mur(p,g,rect(yb-.04,-.17,ya+.037,3.74)-cintre(ct,1.91,.557),.242,.395)
    claveaux(t,g,ct,1.91,.556,.18,-.047,.413,13,pieds=0)
    vantail(f,g,ct,.56,0.,1.91)
    # Dalles hautes et arcs formerets sur les deux joues de l'avant-salle.
    t.extrusion(q.buffer(.124),pl,3.352,3.594,'voute')
    for x in [-25.764,-21.042]:
        c=(yb+ya)/2
        rr=(ya-yb)/2+.28
        claveaux(t,murx(x),c,1.758,rr,.285,-.146,.16,19,pieds=-.023)
    # Banquette de délassement scellée. Bossage du chant et joints.
    for x in [-25.14,-23.88]:
        t.bloc(x,x+.194,-28.244,-27.768,0,.397,'granit')
    t.bloc(-25.37,-23.473,-28.266,-27.718,.383,.477,'arc')
    # Les deux montées sont séparées par un repos, dans le nu des murs.
    s=b.lot('Deux volées • 4 et 6 hauteurs',M,.003)
    plancher(s,pl,rect(L-.021,ya-.04,D+.019,GROUPES[0][0]+.04),-.267,0.)
    h=0.
    for j,(u,v,n) in enumerate(GROUPES):
        for k in range(n):
            a=u+(v-u)*k/n
            s.bloc(L-.02,D+.02,a+.004,a+.326,h-.24,h+.152,'joint')
            s.bloc(L-.02,D+.02,a-.001,a+.105,h-.057,h+.122,'granit')
            joint=AX+(.211 if k%2 else -.257)
            for l,r in [(L-.013,joint),(joint+.005,D+.016)]:
                def lit(x):
                    e=.009*max(0,1-((x-AX)/.66)**2)
                    return [(x,a+z,h+w) for z,w in [(-.016,.106),(-.022,.145),(-.018,.17-e),(.012,.186-e),(.198,.186),(.31,.185),(.31,.09)]]
                s.prisme([lit(x) for x in progression(l,r,5)],'pave')
            h+=.186
        if not j:plancher(s,pl,rect(L-.017,v,D+.017,GROUPES[1][0]+.014),h-.22,h)
    plancher(s,pl,Polygon([(L-.02,-21.47),(D+.02,-21.47),(D+.02,fond(D)+.003),(L-.02,fond(L)+.003)]),1.617,SEUIL)
    # Tableau haut de la galerie. Le mur existant est retaillé seulement au droit de l'arc.
    g=mury(fond(AX)+.16,-1)
    mur(p,g,rect(L-.11,1.842,D+.12,4.606)-cintre(AX,3.77,.59,1.7),.224,.362,'granit',.016,.27)
    claveaux(t,g,AX,3.77,.583,.135,-.038,.42,13,'arc',pieds=SEUIL)
    # Intrados rampant, départ cintré côté palier.
    g=mury(ya,-1)
    mur(p,g,rect(L-.08,-.03,D+.08,3.762)-cintre(AX,2.073,.637),.228,.37)
    claveaux(t,g,AX,2.071,.634,.138,-.032,.21,15,pieds=-.02)
    w=b.lot('Berceau rampant et voûtains',M)
    def z(y):return 2.078+1.884*fraction((y+24.99)/3.351)
    for x,sg in [(L,-1),(D,1)]:
        yy=progression(ya-.034,-20.956,53)
        poly=Polygon([(y,sol(y)-.346) for y in yy]+[(y,z(y)+.13) for y in yy[::-1]])
        mur(p,murx(x,sg),poly,.213,.415,'granit',.0,.134)
        for a in ([-24.49,-22.187] if sg>0 else [-23.497]):
            borne(f,murx(x,sg),a,sol(a)+.59)
    yy=progression(ya-.041,-21.152,35)
    for y,Y in zip(yy,yy[1:]):
        u=progression(0,pi,34)
        w.prisme([[(AX+r*cos(a),yy0,z(yy0)+r*sin(a)) for a,r in [(a,.662) for a in u]+[(a,.792) for a in u[::-1]]] for yy0 in (y,Y)],'voute')
    # Baie aveugle avant la volée, pierre de taille et linteau chargé.
    for a in [-24.004,-22.34]:
        claveaux(t,mury(a),AX,z(a),.603,.168,-.036,.114,13,'granit')
    return b

# Le giron se mesure à la ligne de foulée, entre le noyau et la paroi circulaire.
ANG=.503
RACC=R*cos(ANG)
W=R*sin(ANG)
ESC=[(2.78,-6.56),(3.42,-3.713),(2.67,-1.412)]
def cyl(u,z,w):return (*pol(u/R,R+w),z)
def vis(b):
    p=b.lot('Vis • assises du massif et joints',V1)
    m=b.lot('Vis • granit taillé des marches',V2,.0033)
    k=b.lot('Vis • noyau appareillé et collerettes',V2,.0038)
    g=b.lot('Vis • ferronnerie sur scellements',B,.001)
    j=b.lot('Fentes de jour • feuillures, appuis et barlotières',J,.002)
    f=b.lot('Fentes de jour • verre et fond de baie',J)
    t=b.lot('Cintres aux deux issues',V1,.003)
    v=b.lot('Paliers de la vis',V2,.002)
    for i in range(N-1):
        a=DELTA+i*DA
        z=BAS+(i+1)*DZ
        def rang(r):
            e=.009*max(0,1-((r-.803)/.521)**2)
            return [(*pol(a+(c/r),r),z+h) for c,h in [(.003,-DZ-.013),(-.002,-.064),(-.012,-.04),(-.012,-.023),(.003,-.003-e),(.063,-e),
                (DA*r-.005,-.0018),(DA*r+.006,-.078),(DA*r+.006,-.119)]]
        # Profil en éventail, intrados taillé en partie rampante.
        m.prisme([rang(r) for r in progression(NOYAU-.02,R+.045,10)],'granit',nuances('pave'))
    for z in [BAS,0.]:
        ts=progression(-DELTA,DELTA,24)
        v.prisme([[(*pol(a,r),h) for r,h in [(.144,z-.189),(R+.028,z-.189),(R+.028,z),(.144,z)]] for a in ts],'pave')
    for i in range(N+15):
        z=BAS+(i-1)*DZ
        k.barre((CX,CY,z+.0015),(CX,CY,z+DZ-.0015),NOYAU+uni(-.003,.004),'fut',32)
    k.barre((CX,CY,BAS-.15),(CX,CY,2.751),NOYAU-.015,'joint',24)
    for z in (BAS,0.):
        for h,l,r in [(0,.121,.251),(.121,.048,.219),(.169,.021,.206)]:
            k.barre((CX,CY,z+h),(CX,CY,z+h+l),r,'granit',32)
    for h in [.0,2.69]:
        q=BAS-.232 if not h else h
        k.barre((CX,CY,q-.101),(CX,CY,q),R+.045,'voute',48)
    # Appareil courbe à lits continus. Les vides sont découpés sur le développé.
    forme=rect(-1.4*R,BAS-.311,(tau-1.4)*R,2.733)
    for z in (BAS,0.):
        # Extrados au droit des paliers, entre la cage et le retour biais.
        forme=forme-rect(-ANG*R,z-.041,ANG*R,z+2.194)
    for a,z in ESC:
        c=a*R
        forme=forme-rect(c-.164,z,c+.164,z+.947)
        f.extrusion(rect(c-.184,z-.01,c+.184,z+.96),cyl,.286,.291,'verre',div=.041)
        f.extrusion(rect(c-.21,z-.03,c+.21,z+.982),cyl,.351,.358,'jour',div=.067)
        for q in [c-.161,c+.161]:j.extrusion(rect(q-.067,z-.075,q+.067,z+1.022),cyl,-.008,.384,'arc',div=.066)
        for h in [z,z+.947]:j.extrusion(rect(c-.224,h-.065,c+.224,h+.065),cyl,-.023,.38,'arc',div=.052)
        for h in [z+.28,z+.69]:j.extrusion(rect(c-.11,h-.011,c+.11,h+.011),cyl,.248,.289,'fer',div=.051)
        j.extrusion(rect(c-.009,z+.045,c+.009,z+.906),cyl,.231,.29,'fer')
    # Les joints sont subdivisés avant cintrage pour éviter toute corde au travers de la cage.
    zs=pas(BAS-.309,2.724,.235,.188)
    for a,z in zip(zs,zs[1:]):
        us=pas(-1.4*R,(tau-1.4)*R,uni(.397,.542),.238)
        for l,r in zip(us,us[1:]):
            for q in composants(forme.intersection(rect(l-.0009,a-.001,r+.0009,z+.001))):
                p.extrusion(q,cyl,.017,.096,'joint',div=.137)
            for q in composants(forme.intersection(rect(l+.004,a+.004,r-.004,z-.004))):
                p.extrusion(q,cyl,uni(-.006,.009),.044,'moellon',div=.092)
    # Main courante continue côté mur, consoles séparées et petits feux des marches.
    def rampe(a,r=R-.084,h=.904):return (*pol(a,r),hauteur(a)+h)
    angles=progression(DELTA+.102,FIN-.102,274)
    g.prisme([[(*pol(a,R-.084+.022*cos(u)),hauteur(a)+.904+.022*sin(u)) for u in progression(0,tau,11)[:-1]] for a in angles],'fer')
    for a in angles[4:-1:18]:
        g.barre(rampe(a,R+.007,.812),rampe(a,R-.084,.812),.012,'fer',8)
        g.barre(rampe(a,R-.084,.812),rampe(a),.012,'fer',8)
        g.barre(rampe(a,R+.007,.812),rampe(a,R-.018,.812),.041,'clou',12)
    for a in progression(1.41,FIN-.981,10):
        borne(g,cyl,a*R,hauteur(a)+.42)
    # Transition biaisée dans le massif. Les centres des deux portes ne coïncident pas.
    for z,centre,w,face_x in [(0.,-4.01,.673,-28.49),(BAS,-3.654,.574,-28.459)]:
        def transition(u,l):
            x1,y1=droit(RACC,u*W)
            # Après le tableau, le sol s'évase pour reprendre la direction des deux portes.
            return lin(x1,face_x,l),lin(y1,centre+w*u,l)
        def mp(u,l,h):return (*transition(u,l),z+h)
        for u in [-1,1]:
            aa,bb=transition(u,0),transition(u,1)
            face(t,aa,bb,u,z-.073,z+1.985,'granit')
        for a in range(6):
            for l,u in [(-1,.196 if a%2 else -.245),(.196 if a%2 else -.245,1)]:
                v.prisme([[mp(c,q,h) for c,q in [(l,a/6),(u-.005,a/6),(u-.005,(a+1)/6-.002),(l,(a+1)/6-.002)]] for h in (-.175,-.001)],'pave')
        v.prisme([[mp(c,q,h) for c,q in [(-1,0),(1,0),(1,1),(-1,1)]] for h in (-.221,-.018)],'joint')
        # Petit berceau vraisemblable derrière les deux arcs. Surbaissement au contact de la vis.
        for i in range(6):
            ts=progression(0,pi,26)
            v.prisme([[mp(r*cos(a),q,1.901+r*(.242+.361*q)*sin(a)) for a,r in [(a,1.) for a in ts]+[(a,1.093) for a in ts[::-1]]] for q in (i/6,(i+1)/6)],'voute')
        g1=lambda v0,z0,d:(*droit(RACC+d,v0),z0)
        t.extrusion(rect(-W-.018,z+1.876,W+.018,z+2.229)-cintre(0,z+1.55,W,z-1.0),g1,-.034,.171,'granit')
        # Fermeture au-dessus du berceau à la rencontre de la porte haute.
        if not z:
            mur(t,murx(face_x),rect(centre-.76,-.08,centre+.76,3.02)-cintre(centre,1.897,w,-.08),.235,.381,'granit',0.,.154)
            claveaux(t,murx(face_x),centre,1.898,w-.005,.13,-.039,.182,13,pieds=.0)
    # Vantail rabattu sur le mur à l'ouest de la salle, hors du passage.
    vantail(g,murx(-27.022,-1),-5.498,.636,.028,2.097)
    # Tableau du Cellier prolongé au-dessus des cinq premières marches conservées.
    # La montée dans l'embrasure requiert un cintre en rampe, avec une flèche finale à 2,48 m.
    c=-3.654
    for k0 in [-1,1]:
        face(t,(-27.415,c+k0*.574),(-28.527,c+k0*.574),-k0,CELL-.059,CELL+2.926,'arc')
    for i in range(4):
        x=-27.414-i*.28
        q=progression(0,pi,28)
        v.prisme([[(x0,c+r*cos(a),CELL+2.106+(-x0-27.414)*.503+r*sin(a)) for a,r in [(a,.575) for a in q]+[(a,.695) for a in q[::-1]]] for x0 in [x,x-.282]],'granit')
def realiser(rac,rep):
    b=Corps();nord(b);vis(b)
    mats=fabriquer()
    m=mats['jour']=bpy.data.materials.new('MV • Lumière derrière les jours');m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(.816,.906,1.,1.)
    bs.inputs['Emission Strength'].default_value=3.76
    cols={}
    for p,nom,bev in b.liste:
        if nom not in cols:
            c=bpy.data.collections.new('MV • '+nom);rac.children.link(c);cols[nom]=c
        obj=p.finir(cols[nom],mats,rep,bev)
        print(p.nom,p.nb,len(obj.data.polygons))
    return cols

