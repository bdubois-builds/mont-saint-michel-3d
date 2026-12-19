"""Lucarnes à croupe des combles. Relief observé dans le levé du CMN et les deux bandes IGN."""
from blocs import *
# Origine de la rive, sens de montée en plan, pente, égout du toit,
# égout de lucarne, faîtage, demi-largeur, départ de la croupe.
REPERES=[
(-6.112,13.567,1,0,1.065,93.46,95.244,96.116,.656,.073),
(4.153,13.831,-1,0,1.032,93.46,95.242,96.111,.646,.104),
(-6.122,7.083,1,0,.918,96.66,98.491,99.487,.656,.096),
(5.223,7.278,-1,0,.905,96.66,98.325,99.264,.626,.094),
(-9.594,9.316,0,-1,.6975,88.92,90.697,91.492,.65,.177)]

def pivoter(lot,index,x,y,f,g):
    # (abscisse, hauteur, saillie) dans le plan de la façade.
    for i in range(index,len(lot.v)):
        u,z,d=lot.v[i]
        lot.v[i]=(x+u*g-d*f,y-u*f-d*g,z)

def lucarne(a,b,m,param):
    x,y,f,g,t,H,h,A,l,q=param
    nb=[len(o.v)for o in (a,b,m)]
    s=H+t*(q+.11)+.053
    # Deux jouées triangulaires en essentes, coupées au rampant.
    w=l-.083
    j0=q+.052
    for sig in [-1,1]:
        def joue(v,V,z,Z,deb,fin,mat):
            def anneau(k):return [(k,z,-v),(k,z,-V),(k,Z,-fin),(k,Z,-deb)]
            p,P=sorted([w*sig,(w-.087)*sig])
            b.anneaux([anneau(p),anneau(P)],mat)
        # La profondeur se réduit à quelques centimètres au pied.
        joue(j0,j0+.033,s-.036,h-.009,j0,(h-H)/t,'schiste2')
        for i in range(10):
            z=s+(h-s)*i/10;Z=s+(h-s)*(i+1)/10
            limite=(Z-H)/t
            for deb,fin in coupe(j0,limite,.214,.093):
                if fin-deb<.022:continue
                z0=max(z+.003,H+t*deb+.002);z1=max(z+.003,H+t*fin-.021)
                if z1>Z-.009:continue
                def bord(k):
                    return [(k,z0,-deb),(k,z1,-fin),(k,Z-.002,-fin),(k,Z-.002,-deb)]
                p,P=sorted([sig*(w-.006),sig*(w+R.uniform(.008,.015))])
                b.anneaux([bord(p),bord(P)],'schiste'+str(R.choice([1,2,2,3,4])))
        a.bloc(*sorted([(w-.104)*sig,w*sig]),s-.076,h-.033,-j0-.241,-j0+.013,'chene',.004)
        a.bloc(*sorted([(w-.09)*sig,(w-.015)*sig]),s-.084,h-.088,-j0-.052,-j0+.038,'solin',.004)
        m.tube((sig*(w+.031),s-.082,-j0),(sig*(w+.031),h+.019,-(h-H)/t),.038,'solin')
    # Volet à planches debout et œilleton cerclé. Un fond sombre ferme le volume.
    front=-j0-.087
    a.bloc(-w+.066,w-.066,s-.061,h-.019,front-.055,front,'fer')
    hauteur=h-.402
    def planche(u,U,z,Z):
        a.bloc(u+.002,U-.002,z,Z,front-.003,front+.028,'schiste3',.0025)
    b0=w-.091
    for i in range(8):
        u=-b0+2*b0*i/8;U=u+.25*b0
        if i in (3,4):
            planche(u,U,s,hauteur-.088);planche(u,U,hauteur+.088,h-.083)
        else:planche(u,U,s,h-.083)
    for j in range(20):
        t0=j*pi/10;t1=t0+pi/10
        def point(k,r):return (r*cos(k),hauteur+r*sin(k))
        def rayon(k):return min(.117/max(abs(cos(k)),.002),.092/max(abs(sin(k)),.002))
        a.panneau([point(t0,.061),point(t0,rayon(t0)),point(t1,rayon(t1)),point(t1,.061)],front-.003,front+.029,'schiste3')
        m.tube((*point(t0,.063),front+.03),(*point(t1,.063),front+.03),.009,'zinc',6)
    a.bloc(-w,w,s-.145,s+.003,-j0-.218,-j0+.013,'solin',.005)
    a.bloc(-w-.04,w+.04,s-.033,s+.015,-j0-.19,-q+.053,'zinc',.004)
    a.bloc(-w-.018,w+.018,h-.122,h+.003,-j0-.22,-q+.014,'chene',.005)
    m.bloc(-l,l,h-.064,h+.005,-j0-.08,-q+.042,'solin',.005)
    # Trois versants se rencontrent en un point, au droit du poinçon.
    jonction=q+.742;D=(A-H)/t
    def etage(pts,mat,ep=.02):
        # Horizontale u, profondeur -d, verticale z. Orienter la peau vers le haut.
        aire=sum(x1*(-d2)-x2*(-d1)for (x1,z1,d1),(x2,z2,d2) in zip(pts,pts[1:]+pts[:1]))
        if aire<0:pts=pts[::-1]
        b.anneaux([pts,[(u,v+ep,d) for u,v,d in pts]],mat)
    for face in (-1,0,1):
        def p(ligne,r):
            z=h+(A-h)*ligne
            d=q+(jonction-q)*ligne
            if face==0:return (l*(1-ligne)*(2*r-1),z,-d)
            return (l*face*(1-ligne),z,-d-r*((z-H)/t-d+.01))
        if face:etage([p(0,0),p(0,1),p(1,1),p(1,0)],'schiste5')
        else:etage([p(0,0),p(0,1),p(1,0)],'schiste5')
        for i in range(7):
            t0=i/7;t1=(i+1)/7-.003
            n=max(1,round((2*l*(1-t0) if face==0 else (h-H)/t-q)/.203))
            for j in range(n):
                v=(j+.008)/n;V=(j+.992)/n
                etage([p(t0,v),p(t0,V),p(t1,V),p(t1,v)],'schiste'+str(R.choice([1,2,2,3,4])),R.uniform(.026,.03))
    for sig in [-1,1]:
        m.tube((l*sig,h+.024,-q),(0,A+.032,-jonction),.023,'zinc')
        m.tube((l*sig,h+.021,-(h-H)/t),(0,A+.019,-D),.042,'solin')
    for deb,fin in coupe(jonction,D,.284,.15):
        m.tube((0,A+.013,-deb),(0,A+.013,-fin),.051,'faitiere',10)
        m.tube((0,A+.013,-deb+.011),(0,A+.013,-deb-.013),.057,'solin',10)
    m.bloc(-.067,.067,A-.036,A+.124,-jonction-.066,-jonction+.066,'zinc',.005)
    for o,i in zip((a,b,m),nb):pivoter(o,i,x,y,f,g)

def combles(a,b,m):
    for v in REPERES:lucarne(a,b,m,v)
    for x,y,f,g,t,H,*_ in REPERES[:2]:
        for dec in [-2.51,2.487]:
            k=len(m.v);d=3.62;z=H+t*d
            m.bloc(-.196,.196,z-.022,z+.13,-d-.055,-d,'fer')
            m.panneau([(-.185,z+.081),(.185,z+.081),(.362,z+.533),(-.362,z+.533)],
                lambda u,h:-d-(h-z)/t-.012,lambda u,h:-d-(h-z-.152)/t,'schiste3',.004)
            m.bloc(-.212,.212,z+.131,z+.16,-d-.021,-d+.067,'solin')
            pivoter(m,k,x,y+dec,f,g)

