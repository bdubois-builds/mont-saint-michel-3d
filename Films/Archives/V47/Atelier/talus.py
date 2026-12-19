"""Blocs, frondes et rameaux, en vraies coordonnées mondiales."""
from pierre import *
def pierre(m,x,y,z,r,h):
    n=un([6,7,8]);a=alea(0,pi);ratio=alea(.62,.99)
    points=[(math.cos(i*pi*2/n)*alea(.84,1.12),math.sin(i*pi*2/n)*ratio*alea(.89,1.06))for i in range(n)]
    u=alea(-.37,.42);v=alea(-.18,.31)
    def tour(d,H,t):
        return [(x+r*(d*(i*cos(a)-j*sin(a))+u*t),y+r*(d*(i*sin(a)+j*cos(a))+v*t),z+h*(H+alea(-.095,.095)+.19*j))for i,j in points]
    P=tour(.86,-1.1,0);Q=tour(1.,.32,.37);T=tour(.684,.82,.87);F=tour(.41,1.,1.)
    mat=un(['V46 • Granit de la margelle',TAILLE,TAILLE,M_TAILLE])
    for A,B in [(P,Q),(Q,T),(T,F)]:m.prisme(A,B,mat,False)
    for i in range(1,n-1):m.face([F[0],F[i],F[i+1]],mat,vers=(0,0,1))
    m.face(P,mat,vers=(0,0,-1))
def feuilles(m,o,r,n,coul):
    # Feuilles lancéolées pliées en deux, réparties sur plusieurs profondeurs de couronne.
    x,y,z=o
    for _ in range(n):
        t=alea(0,2*pi);q=alea(-1,1);rho=alea(.55,1)*r
        l=rho*sqrt(1-q*q);p=(x+l*cos(t),y+l*sin(t),z+.86*rho*q)
        ang=t+alea(-1.54,1.54);s=alea(.041,.098)*min(1.35,.49+r*2.5)
        d=s*alea(-.67,.84);X=s*cos(ang);Y=s*sin(ang);W=alea(.31,.62)
        x0,y0,z0=p
        points=[(x0-X,y0-Y,z0-d),(x0+Y*W,y0-X*W,z0+.23*s),(x0+X,y0+Y,z0+d),(x0-Y*W,y0+X*W,z0+.28*s)]
        mat=FEUILLES[un(coul)]
        k=len(m.v);m.v.extend(points);m.uv.extend([(0,.5),(.5,0),(1,.5),(.5,1)])
        if mat not in m.mats:m.mats.append(mat)
        m.f.extend([(k,k+1,k+2),(k,k+2,k+3)]);m.m.extend([m.mats.index(mat)]*2)
def arbre(o,f,base,h,r,n=10):
    x,y,z=base;A=(x,y,z-.25);B=(x-.08*r,y+.03*r,z+h*.47);tige(o,A,B,h*.032,h*.018,M_BOIS,10)
    for i in range(n):
        a=i*2.39996;L=alea(.33,.92)*r
        C=(B[0]+L*cos(a),B[1]+L*sin(a),z+h*alea(.61,.89));tige(o,B,C,h*.012,.014,M_BOIS,6)
        for j in range(5):
            b=a+j*2.39996;P=(C[0]+.242*r*cos(b),C[1]+.249*r*sin(b),C[2]+h*alea(-.027,.135))
            tige(o,C,P,.018,.006,M_BOIS,4);feuilles(f,P,.275*r,int(63*r),[0,2,4,6,7,3 if j==2 else 1])
def creer(roc,tronc,feu,herbe):
    from scipy.spatial import cKDTree
    from scipy.interpolate import LinearNDInterpolator
    a=np.load(D/'socle.npz');T=a['terrain'];sol=LinearNDInterpolator(T[:,:2],T[:,2])
    def alt(x,y):return float(sol(x,y))
    # Ancrage du dernier contrefort occidental et du revers sous le poulain.
    W=Repere((-64.95,-25.85),(-63.83,-29.76))
    W.bloc(roc,-.46,4.51,-4.65,-.175,43.51,58.07,M_MOELLON)
    W.chaperon(roc,-.48,4.58,-1.99,-.081,58.193,.71,.141)
    W.bloc(roc,3.91,4.41,-6.42,-.27,46.3,60.161,M_MOELLON)
    W.chaperon(roc,3.888,4.45,-6.48,-.23,60.305,.612,.153)
    # Sur la droite de la voie, la paroi se prolonge jusqu'à l'appui des trois arcs.
    A=Repere((-17.10,-30.4),(-6.02,-30.14))
    A.bloc(roc,-.14,11.26,-2.89,.742,50.,67.79,M_MOELLON)
    for i in range(84):
        u=alea(.02,11);v=alea(-.55,2.2)
        x,y,_=A(u,v,0)
        pierre(roc,x,y,59.72-1.37*v,alea(.54,1.34),alea(2.41,4.2))
    # Le long du traîneau on conserve un cône dégagé. Les graminées se raréfient sur la pierre.
    for gauche,X,x1,Y,y1,n in [(True,-69,-61,-35,-19,178),(False,-16.92,-6.4,-41,-29.51,181),(False,-35.36,-20.94,-39.2,-29.44,65)]:
        for i in range(n):
            x=alea(X,x1);y=alea(Y,y1);z=alt(x,y)
            if not math.isfinite(z):continue
            if gauche and x>-63.2 and y>-29.56:continue
            if x> -17 and y>-35.5:
                z=max(z,53.56+max(0,y+36)*1.62)
                pierre(roc,x,y,z-1.1,alea(.65,1.54),2.23)
            if x< -20 and x> -36 and -31<x< -22 and y< -30.57 and i%6!=0:continue
            r=alea(.33,1.20);pierre(roc,x,y,z-.27,r,r*alea(.61,1.32))
            if i%3==0:feuilles(herbe,(x,y,z+.74*r),.627*r,71,un([[0,2,6],[1,3,4],[2,7,6]]))
    for x,y,r in [(-65.6,-25.1,1.35),(-64.15,-32.69,1.98),(-68.21,-31,1.53),(-22.4,-31.1,1.19),(-33.8,-31.7,1.1),(-13,-39,1.1),(-15.7,-37,1.24),(-9.3,-37,1.45)]:
        arbre(tronc,feu,(x,y,alt(x,y)-.171),r*2.6,r,8)
    # Frondaison relevée au droit des logis, vue dans les photographies 040 et 060.
    arbre(tronc,feu,E(7.49,-1.897,61.31),7.29,2.575,17)
    for u in (2.81,5.12,7.24,9.52,11.71,13.71):
        arbre(tronc,feu,E(u,-3.90,61.88),alea(1.48,2.37),.921,6)
    for j in range(110):
        u=alea(2.66,14.47);d=alea(-4.73,-3.33)-u*.026;z=alea(61.87,62.37)
        feuilles(herbe,E(u,d,z),alea(.28,.54),78,[2,0,1,6,4])
    for j in range(56):
        u=alea(1.05,21.82);v=alea(-4.81,-3.68);z=63.31-.0295*u-.015*v
        feuilles(herbe,O(u,v,z+.065),alea(.096,.291),49,[3,1,4,0])


    # Bord de falaise boisé. Les buissons occupent les replats hors du traîneau.
    for a,b in [(-17.01,-7.24),(-34.7,-31.02),(-24.4,-21.515)]:
        for j in range(round((b-a)*2)):
            x=alea(a,b)
            if a>-18:
                y=alea(-34.08,-31.109);z=63.41+(y+33)*1.18
            else:
                y=alea(-32.021,-30.247);z=alt(x,y)-.08
            arbre(tronc,feu,(x,y,z-.823),alea(1.923,3.357),alea(.81,1.46),6)
    for j in range(190):
        x=alea(-16.84,-6.54);y=alea(-35.99,-31.91);z=63.34+(y+33)*1.42
        feuilles(herbe,(x,y,z),alea(.36,.786),96,[0,2,4,6,1])
    W.bloc(roc,3.954,7.512,-5.166,-1.189,43.215,58.371,M_MOELLON)
    W.bloc(roc,4.023,6.021,-4.729,-.904,47.382,60.084,M_MOELLON)
    for x,y in [(-64.61,-30.37),(-64.75,-32.13),(-64.5,-28.431),(-62.35,-34.8)]:
        arbre(tronc,feu,(x,y,alt(x,y)-.15),5.842,1.823,9)
