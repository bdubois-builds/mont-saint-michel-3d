"""Ronces et lierre du versant, enracinés sur la maçonnerie et dans les creux du rocher."""
from taille import *
def tige(lot,p,q,r,R1):
    p=np.array(p);q=np.array(q);a=q-p
    if np.linalg.norm(a)<.008:return
    a/=np.linalg.norm(a)
    u=np.cross(a,[1.,0.,0.]if abs(a[0])<.8 else [0.,0.,1.]);u/=np.linalg.norm(u)
    v=np.cross(a,u)
    h=np.array([u*cos(j*pi/3)+v*sin(j*pi/3)for j in range(6)])
    lot.anneaux([p+r*h,q+R1*h],'ecorce')
def feuille(lot,p,theta,longueur,lever,forme=0):
    # Dans le repère (x,z,d) les trois directions du limbe forment un trièdre direct.
    c=cos(theta);s=sin(theta)
    v=np.array([c*cos(lever),sin(lever),s*cos(lever)])
    u=np.array([s,0.,-c]);w=np.cross(v,u)
    angle=R.uniform(-.776,.776)
    u,w=u*cos(angle)+w*sin(angle),w*cos(angle)-u*sin(angle)
    teinte=R.choices(('feu1','feu2','feu3','feu4','feu5'),(5,9,8,3,2))[0]
    if forme==1:
        arc=[(0.,0),(.11,-.504),(.38,-.351),(.622,-.522),(.67,-.22),(1.,0.),(.696,.189),(.594,.512),(.34,.337),(.123,.46)]
    elif forme==2:
        arc=[(0.,-.044),(.53,-.047),(1.,-.009),(.966,.015),(.52,.039),(0.,.035)]
        teinte=R.choice(('foin','herbe','feu3','feu4'))
    else:
        arc=[(0,0),(.314,-.252),(.553,-.245),(1,0),(.58,.254),(.287,.203)]
    ra=R.uniform(.718,1.135)
    k=R.uniform(.112,.34)if forme==2 else R.uniform(.031,.165)
    L=np.array([p+longueur*(x*v+ra*y*u+w*(k*4.*x*(1.-x)+.097*abs(y)))for x,y in arc])
    # Triangulation du limbe autour de la nervure, même topologie sur les deux faces.
    centre=p+longueur*(.43*v+(k+.022)*w)
    c=len(lot.v)
    n=len(L)
    lot.nb+=1
    lot.v.extend(lot.contact(*q) for q in L-w*.00181)
    lot.v.extend(lot.contact(*q) for q in L+w*.00176)
    lot.v.extend([lot.contact(*(centre-w*.00181)),lot.contact(*(centre+w*.00176))])
    for j in range(n):
        a=c+j;b=c+(j+1)%n
        lot.f.extend([(b,a,c+n*2),(a+n,b+n,c+n*2+1),(a,b,b+n,a+n)])
        lot.m.extend([teinte]*3)
def plante(bois,feu,p,haut,large,nb=8):
    # Croissance à partir d'un collet, avec ramifications irrégulières et pousses terminales.
    p=np.array(p)
    for j in range(nb):
        theta=j*2.399+R.uniform(-.54,.54)
        l=large*R.uniform(.21,.89)
        e=haut*R.uniform(.67,1.03)
        q=p.copy()
        for i in range(1,7):
            a=i/6
            b=theta+R.uniform(-.41,.41)
            h=p+np.array([cos(b)*l*a,e*a,sin(b)*l*a*.83])
            tige(bois,q,h,.007+.009*haut*(1.-a+.163),.005+.009*haut*(1.-a))
            q=h
            if i==1:continue
            for j in range(3):
                b+=2.399
                L=large*R.uniform(.224,.522)
                t=q+np.array([cos(b)*L,R.uniform(.068,.245)*e,sin(b)*L])
                tige(bois,q,t,.0068,.0031)
                for m in range(10):
                    a=(m+1)/10
                    feuille(feu,q+(t-q)*a,b+(-1)**m*R.uniform(.329,1.411),R.uniform(.092,.197)*min(1.,.54*haut+.54),R.uniform(-.61,.81))
def liane(bois,feu,x,z,h,large):
    p=(x,z,peau(x,z)-.05)
    a=R.random()*4
    for i in range(1,round(h/.124)+1):
        t=i*.124/h
        X=x+large*(.21*sin(t*11+a)+.173*cos(t*8-a)+.106*sin(t*33))
        Z=z+i*.124
        q=(X,Z,peau(X,Z)+.075+.064*cos(t*16)**2)
        tige(bois,p,q,.014-.01*t,.013-.01*t)
        p=q
        for signe in [-1,1]:
            if R.random()<.173:continue
            L=signe*large*R.uniform(.16,.619)*(1.-.52*t)
            u=(X+L,Z+R.uniform(-.111,.317),peau(X,Z)+R.uniform(.056,.288))
            tige(bois,p,u,.006,.0032)
            for j in range(6):
                v=np.array(p)+(np.array(u)-p)*(j+1)/6
                feuille(feu,v,R.uniform(.113,3.1),R.uniform(.09,.188)*(1-.235*t),R.uniform(-1.36,.72),1)
def racines(bois,feu,lierre,pied,ouest):
    for x,d,h,w in [(-40.85,20.14,2.08,.716),(-40.28,20.65,1.39,.556),(-38.12,20.11,3.236,1.04),(-37.45,20.83,2.26,.684),(-39.63,21.05,.83,.543),(-40.86,21.05,.926,.641)]:
        plante(bois,feu,(x,59.68,d),h,w)
    for x,h,l in [(-40.84,4.916,.75),(-41.049,5.84,.444),(-40.371,3.422,.64),(-38.33,4.759,1.053),(-37.82,6.44,.87),(-37.19,7.998,.41),(-38.85,3.9,.72)]:
        liane(bois,lierre,x,59.962,h,l)
    # Massif de l'éperon occidental. Son implantation est calée sur la forme du terrain en V54.
    for u,v,z,h,r in [(65.7,-7.59,54.799,2.114,.727),(66.7,-7.26,54.23,2.584,.755),(65.42,-6.351,55.67,3.43,.927),(66.,-5.636,55.729,3.95,.976),(66.2,-4.813,56.43,2.014,.685),(67.114,-6.256,54.85,1.595,.962)]:
        plante(bois,ouest,(-u+.04*(v+9),z,-v-.04*(u-63.75)),h,r,9)
    for x,z,d,l in [(-39.2,59.69,20.56,.73),(-38.63,59.76,21.09,.65),(-38.135,59.78,21.476,.526),(-40.686,59.71,20.93,.593),(-36.805,59.848,22.06,.572),(-39.51,59.53,21.756,.558)]:
        plante(bois,feu,(x,z,d),l,.478,5)
    for j in range(111):
        if j<54:
            x=R.choice([-40.179,-37.742,-38.378,-33.096,-31.5,-30.38])+R.uniform(-.441,.441);z=R.uniform(59.317,59.759)
        elif j<71:
            z=R.uniform(50.134,57.517);x=-44.17+.36*(z-50)+R.uniform(.033,.436)
        else:
            x=R.uniform(-42.392,-33.472);z=R.uniform(50.182,51.239)
        d=talus(x,z)
        for _ in range(12):
            xx=x+R.uniform(-.128,.128)
            feuille(pied,np.array([xx,z-.047,talus(xx,z)-.039]),R.uniform(.53,2.68),R.uniform(.16,.46),R.uniform(.065,1.364),2)

