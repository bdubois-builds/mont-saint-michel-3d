"""Niveaux observés en coupe dans ign.npz. La forme des parements et des fers est interprétée."""
from pierre import *
S=Repere((41.20,-5.1),(48.5,-6.46))
def face_est(u):return 1.145-.131*(u-4) if u>4 else 1.145
def ouest(base,pare,sol,haut,goutte):
    # L'extrémité des raidisseurs conservés du talus se noie dans le fruit du mur.
    O.volume(base,[(-.78,-2.68),(22.97,-2.68),(22.97,2.39),(-.78,2.39)],45.55,59.803,M_MOELLON)
    O.bloc(base,-.78,22.97,-2.65,2.39,59.803,60.005,M_TAILLE)
    # La courtine est plus épaisse à l'ouest. Chaînes verticales et corbeaux sous larmier.
    O.parement(pare,-.77,22.96,2.385,49.2,59.80,.273,.543)
    for x in [-.765,1.71,7.58,14.75,21.64]:
        for j in range(22):
            z=54.88+j*.224
            if z>59.60:break
            O.bloc(pare,x,x+(.45 if j%2 else .56),2.36,2.483,z,z+.213,un(PIERRES))
    O.chaperon(sol,-.803,23.,2.019,2.537,60.103,.736,.234)
    # Glacis de pierre incliné vers la baie. Le sommet du glacis reprend le mur en élévation.
    def cote(x,d):return 60.51-.205*d+.011*math.sin(.47*x)
    O.bloc(base,-.735,22.916,-.40,2.185,59.97,lambda x,d:cote(x,d)-.038,M_MUR)
    for j in range(6):
        y=.016+j*.337;x=-.728
        while x<22.875:
            X=min(x+alea(.43,.85),22.912)
            if 22.912-X<.2:X=22.912
            O.dalle(sol,x+.002,X-.002,y,y+.331,lambda x,d:cote(x,d)-.062,cote,un(PIERRES),.008)
            x=X
    # Un seul massif continu entre les deux niveaux. Retours sur les murs transversaux.
    O.bloc(haut,-.72,22.94,-2.01,.088,59.971,63.619,M_MOELLON)
    O.parement(pare,-.69,22.915,.083,60.49,63.59,.197,.438)
    O.chaperon(haut,-.79,23.01,-2.037,.196,63.791,.862,.192)
    for a,b in [(-.73,.01),(5.73,6.79),(12.71,13.30),(21.91,22.93)]:
        d=1.05 if a==5.73 else .452
        O.bloc(haut,a,b,.06,d,60.275,63.618,M_MOELLON)
        O.chaperon(haut,a-.02,b+.02,.188,d+.065,63.79,.81,.18)
        for j in range(14):
            z=60.51+j*.221
            O.bloc(pare,a+.004,b-.005,d-.035,d+.045,z,z+.213,un(PIERRES))
    for x in (3.33,9.55,16.86,20.13):
        O.bloc(goutte,x-.138,x+.138,.075,.415,61.98,62.087,TAILLE)
        for i in [-1,1]:O.bloc(goutte,x+i*.101-.037,x+i*.101+.037,.08,.415,62.084,62.16,TAILLE)
        O.bloc(goutte,x-.058,x+.058,.112,.152,62.091,62.168,M_NOIR)
    # Rive de la cour haute. La pente suit les deux extrémités du nivellement.
    Z=lambda u,v:63.321-.0295*u-.015*v
    O.bloc(base,-.72,22.9,-6.94,-1.98,61.79,Z,M_PAVE)
    O.bloc(haut,22.06,22.956,-6.78,-1.964,48.71,63.607,M_MOELLON)
    O.chaperon(haut,22.044,22.97,-6.76,-2.047,63.767,.78,.18)
    O.bloc(haut,-.709,.415,-5.82,-1.966,53.27,63.655,M_MOELLON)
    O.chaperon(haut,-.743,.427,-5.805,-2.049,63.791,.66,.156)
    for j in range(3):
        for i in range(30):
            x=.428+i*.72;d=-2.093-j*.406
            O.dalle(sol,x+.003,x+.717,d-.397,d,lambda u,v:Z(u,v)-.057,lambda u,v:Z(u,v)+.039,un(PIERRES),.007)
# Départ, fin horizontale, cote de départ, nombre de hauteurs et hauteur.
VOLEES=[(.174,3.183,64.422,18,.172),(3.925,7.095,61.326,19,.166),(7.565,8.066,58.172,3,.147)]
def escalier(mur,deg,fer):
    # Deux volées séparées par un palier d'accès au jardin. Trois marches au pied du mur.
    for a,b,z in [(-.53,.174,64.422),(3.183,3.925,61.326),(7.095,7.565,58.172),(8.066,9.293,57.731)]:
        S.bloc(mur,a,b,-.165,1.28,47.3,z-.119)
        S.dalle(deg,a,b,-.122,1.277,z-.125,z,M_TAILLE)
    for a,b,h,hauteurs,drop in VOLEES:
        n=hauteurs-1;step=(b-a)/n
        for j in range(n):
            x=a+j*step;z=h-(j+1)*drop
            S.bloc(mur,x,x+step,-.115,1.266,47.282,z-.105)
            S.dalle(deg,x-.001,x+step+.014,-.109,1.30,z-.112,z,un(PIERRES),.009)
        if n==2:continue
        pente=lambda u,d:h-(u-a+.5*step)*drop/step
        S.bloc(mur,a,b,1.165,1.424,47.21,lambda u,d:pente(u,d)+.076)
        S.bloc(deg,a,b,1.141,1.46,lambda u,d:pente(u,d)+.072,lambda u,d:pente(u,d)+.181,TAILLE)
        for j in range(6):
            t=a+.079+j*(b-a-.158)/5.
            S.baguette(fer,(t,1.315,pente(t,0)+.096),(t,1.315,pente(t,0)+.963),.021,.02)
        for H in [.53,.961]:
            S.baguette(fer,(a-.025,1.315,pente(a-.025,0)+H),(b+.024,1.315,pente(b+.024,0)+H),.022,.022)
    S.bloc(mur,-.78,8.31,-1.08,-.112,46.86,66.55)
    S.bloc(mur,8.21,9.912,-1.84,-.115,46.897,61.65)
    S.bloc(mur,7.075,9.296,1.253,1.64,47.08,58.864)
    S.chaperon(deg,7.075,9.32,1.203,1.7,59.036,.565,.184)
def est(base,face,couv,lit,dalle,deg,fer):
    # Pli d'angle conservé à l'axe u=4. Le jardin et les deux marches du virage
    # se rejoignent sur le plan à 61,326 m. Les longrines des logis portent sur le socle.
    def D(u):return face_est(u)
    def ret(v):
        xx,yy,_=S(3.184,v,0);return E.uv(xx,yy)
    s0=ret(1.249);s1=E.uv(*S(3.921,1.249,0)[:2])
    P=[(.046,-.31),(1.26,1.145),(4,1.145),(16.155,D(16.155)),s1,s0,(14.74,-6.719),(3.1,-6.78),(.16,-1.75)]
    # Tablier en triangles d'un seul tenant, sans capot en porte-à-faux.
    plat(base,E,P,45.209,61.238,M_MOELLON,GRAVE)
    plat(dalle,E,P,61.224,61.322,GRAVE,GRAVE)
    # Le mur du fond se plie au droit de la porte, en retrait de la joue de l'escalier.
    P=[(-.23,-1.514),(2.66,-8.323),(15.98,-8.353),(16.51,-5.81),(13.27,-4.346),(10.87,-4.186),(10.32,-5.44),(2.85,-5.14)]
    plat(base,S,[(min(u,-.366),v)for u,v in (S.uv(*E(*t,0)[:2]) for t in P)],46.813,66.39,M_MOELLON,M_MOELLON)
    E.volume(base,[(1.59,-5.27),(10.4,-5.979),(10.48,-4.895),(2.22,-4.677)],46.772,65.76,M_MOELLON)
    E.volume(base,[(9.91,-6.63),(13.42,-6.73),(13.39,-4.172),(10.2,-4.01)],51.32,65.732,M_MOELLON)
    # Couper chaque couronnement à mi-angle. Le dernier couvre-joint ne
    # déborde pas sur le passage du palier.
    points=[(.046,-.31),(1.26,D(1.26)),(4,D(4)),(16.155,D(16.155)),s1]
    dirs=np.diff(points,axis=0);dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    N=np.stack([-dirs[:,1],dirs[:,0]],axis=1)
    onglet=[N[0]]+[(a+b)/(1+np.dot(a,b)) for a,b in zip(N,N[1:])]+[N[-1]]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        F=Repere(E(*a,0)[:2],E(*b,0)[:2])
        F.parement(face,0,F.L,-.004,49.4,61.207,.246,.461)
        def rive(j,d):return points[j]+d*onglet[j]
        def plan(t,d):return (1.-t)*rive(i,d)+t*rive(i+1,d)
        E.volume(base,[rive(i,-.342),rive(i+1,-.342),rive(i+1,-.008),rive(i,-.008)],61.188,61.465,M_MOELLON)
        n=max(1,round(F.L/.609))
        for j in range(n):
            x=(j+.004)/n;y=(j+.996)/n
            E.volume(couv,[plan(x,-.392),plan(y,-.392),plan(y,.057),plan(x,.057)],61.444,61.596,un(PIERRES))
    # Pied d'arbre laissé en terre avec un rang de claveaux courts.
    def cercle(i,r):
        return (7.49+r*cos(i*pi/8),-1.897+r*sin(i*pi/8))
    E.volume(lit,[cercle(i,.535)for i in range(16)],61.286,61.374,TERRE)
    for i in range(16):
        E.volume(lit,[cercle(i,.522),cercle(i,.641),cercle(i+.976,.641),cercle(i+.976,.522)],61.305,61.407,un(PIERRES))
    C=Repere(E(2.68,-3.08,0)[:2],E(14.69,-3.622,0)[:2])
    C.bloc(lit,0,C.L,-1.841,.018,61.242,61.819,M_MOELLON)
    C.bloc(lit,0,C.L,-1.86,-.217,61.802,61.9,TERRE)
    C.chaperon(couv,0,C.L,-.227,.063,61.947,.63,.152)
    for i in range(28):
        u=1.54+i*.523
        for j in range(2):
            d=-1.46+j*.424
            if j==0 and 6.41<u<8.19:continue
            E.dalle(dalle,u,u+.515,d,d+.413,61.291,61.352,un(PIERRES),.008)
    escalier(base,deg,fer)
    # Bouches d'évacuation en grès et descentes au pied de la cour.
    for u in [3.14,8.29,13.41]:
        v=D(u)
        E.bloc(couv,u-.176,u+.176,v-.106,v+.191,60.74,60.98,TAILLE)
        E.bloc(fer,u-.122,u+.12,v+.187,v+.199,60.801,60.944,M_NOIR)
def plat(m,F,P,z,Z,flanc,sol):
    from shapely import Polygon,constrained_delaunay_triangles
    poly=Polygon(P);assert poly.is_valid and poly.area>0
    # En coordonnées (u,d), d croît vers la droite de l'axe. L'orientation en XY est inversée.
    if poly.exterior.is_ccw:P=list(reversed(P))
    for i,a in enumerate(P):
        b=P[(i+1)%len(P)]
        m.face([F(*a,z),F(*b,z),F(*b,Z),F(*a,Z)],flanc)
    for q in constrained_delaunay_triangles(poly).geoms:
        t=list(q.exterior.coords)[:-1]
        m.face([F(*u,Z)for u in t],sol,vers=(0,0,1))
        m.face([F(*u,z)for u in t],flanc,vers=(0,0,-1))

def retours(base,pare,sol,lit,deg,fer):
    # Sablières et bases des écoinçons. Les parements reculent sous les deux voûtes.
    O.bloc(base,-4.42,.38,-5.519,-1.99,50.911,65.38,M_MOELLON)
    O.bloc(base,-.74,2.54,-6.84,-3.43,60.375,65.072,M_MOELLON)
    O.bloc(base,2.46,5.87,-6.94,-5.697,62.12,65.19,M_MOELLON)
    O.bloc(base,18.643,22.91,-8.77,-5.476,57.2,65.44,M_MOELLON)
    O.bloc(base,21.52,22.84,-5.49,-4.618,59.64,64.965,M_MOELLON)
    O.bloc(base,.39,22.14,-9.643,-6.94,61.957,lambda u,v:63.321-.0295*u-.015*v,M_PAVE)
    O.bloc(base,1.76,21.62,-11.66,-9.643,60.65,lambda u,v:63.321-.0295*u-.015*v,M_MOELLON)
    # Appui en fond de cour, légèrement sous les seuils des arcades.
    O.bloc(base,-.57,22.92,-12.173,-6.782,59.41,62.711,M_MOELLON)
    O.bloc(base,1.57,6.37,-9.85,-7.08,62.1,65.32,M_MOELLON)
    O.bloc(base,17.55,21.3,-10.38,-8.69,61.2,64.38,M_MOELLON)
    # Joues des arcades et parement en fond de galerie, derrière les claveaux V46.
    O.bloc(base,5.21,19.09,-11.44,-10.272,62.34,66.751,M_MOELLON)
    for a,b in [(5.952,6.342),(10.791,11.58),(15.94,16.682),(17.951,18.872)]:
        O.bloc(base,a,b,-10.429,-7.204,62.379,65.058,M_MOELLON)
    # Le pied de la façade des anciennes infirmeries est légèrement désaxé.
    F=Repere((-35.53,-28.901),(-20.37,-32.14))
    F.bloc(base,-.65,F.L+.25,-3.28,.102,53.22,61.674,M_MOELLON)
    F.bloc(base,-.43,F.L+.28,-1.27,.889,54.65,60.418,M_MOELLON)
    for u in (1.38,6.41,11.09,14.819):
        F.bloc(pare,u-.42,u+.42,-.82,.617,56.8,60.407,M_MOELLON)
        F.bloc(pare,u-.46,u+.46,-.659,.647,60.363,lambda t,d:60.651-.324*d,TAILLE)
    G=Repere((-30.2,-32.17),(-21.24,-32.818))
    G.bloc(base,.16,G.L,-2.436,.168,51.93,60.521,M_MOELLON)
    G.chaperon(pare,.12,G.L+.07,-.628,.222,60.65,.583,.183)
    # Le retour sud sous les fenêtres des logis rejoint le pignon. Une seule joue au bout du massif.
    E.volume(lit,[(-.695,-3.2),(.71,-7.45),(3.396,-6.17),(1.276,-.964),(-.396,.274)],38.211,66.201,M_MOELLON)
    E.bloc(lit,.378,1.774,-4.022,-.554,46.89,65.824,M_MOELLON)
    E.bloc(lit,1.04,1.61,-.772,.81,57.72,61.619,M_MOELLON)
    E.bloc(lit,16.57,18.91,-5.601,-.237,47.168,57.55,M_MOELLON)
    E.bloc(lit,18.73,21.732,-4.26,.53,47.109,57.55,M_MOELLON)
    # Jointe les dos de mur sous le léger surplomb de la façade conservée.
    E.bloc(lit,1.31,10.73,-6.96,-4.911,61.25,67.421,M_MOELLON)
    E.bloc(lit,10.59,13.32,-6.2,-4.42,62.17,67.12,M_MOELLON)
    S.bloc(lit,-2.109,-.568,.87,3.26,61.49,66.93,M_MOELLON)
    S.bloc(lit,-.49,7.24,-2.14,-.339,59.11,67.29,M_MOELLON)
    E.bloc(lit,9.44,13.267,-5.791,-4.029,61.818,66.15,M_MOELLON)
    S.bloc(lit,-1.442,.143,3.39,5.626,61.42,66.189,M_MOELLON)
    E.bloc(lit,.06,1.777,-3.905,-.079,61.381,66.402,M_MOELLON)
    E.chaperon(deg,.022,1.837,-.872,.036,66.507,.656,.165)
    E.bloc(lit,1.74,2.78,-3.574,-.803,61.25,66.287,M_MOELLON)
    E.chaperon(deg,1.686,2.849,-2.783,-.71,66.425,.67,.18)
    E.chaperon(deg,9.31,13.442,-4.702,-3.99,66.271,.757,.172)
    S.chaperon(deg,.41,7.918,-.634,-.079,66.709,.691,.201)
    # Seuil et huisserie du palier supérieur. Face au débouché des marches.
    S.bloc(lit,-1.456,-.336,-.61,1.997,58.374,67.392,M_MOELLON)
    for v in (0.,1.19):
        for i in range(8):
            S.bloc(deg,-.393,-.118,v-.112,v+.113,64.406+.264*i,64.661+.264*i,un(PIERRES))
    S.bloc(deg,-.41,-.107,-.197,1.399,66.515,66.804,TAILLE)
    S.bloc(fer,-.337,-.286,.1,1.104,64.414,66.536,M_NOIR)
    for j in range(8):
        v=.112+.121*j
        S.bloc(fer,-.311,-.261,v,v+.116,64.441,66.514,M_BOIS)
    for h in (64.721,65.925):S.bloc(fer,-.261,-.23,.121,.947,h,h+.057,M_FER)
    S.bloc(fer,-.26,-.201,.954,1.043,65.352,65.523,M_FER)
