"""Le comble de la tour. Le coyau fait varier la pente de 115 à 116,6 m."""
from moulures import *
from bisect import bisect
PENTES=[(114.951,6.492),(115.07,6.328),(115.40,6.047),(115.70,5.82),(116.,5.628),(116.34,5.47),(116.60,5.376),(126.96,1.714)]
def rayon(z):
    j=max(0,min(len(PENTES)-2,bisect(PENTES,(z,9.))-1))
    a,b=PENTES[j];c,d=PENTES[j+1]
    return b+(d-b)*(z-a)/(c-a)
def pan(i,z):return rayon(z)-.895*(i%2)
def largeur(i,z):return rayon(z)-.895*(1-i%2)
def tambour(z):return (2.188-.008*(z-123.))*C
def sommet(i):return 122.265 if i%2==0 else 117.635
def volige(m,i,z,Z,a,b,l,h,d):
    m.anneaux([[(a,z,d(z)+w),(b,z,d(z)+w),(h,Z,d(Z)+w),(l,Z,d(Z)+w)]for w in (-.132,-.019)],'fon')

def ardoises(m,a,b,A,B,z,Z,d,octogonal=False):
    """Alternance des joints. Les ardoises de rive suivent l’arêtier de leur propre pan."""
    teintes=['a0']*6+['a1']*4+['a2']*4+['a3']*2+['a4']
    w=R.uniform(.196,.213)
    t=max(1,round(((b-a)+(B-A))*.5/w))
    demi=bool(round(z*9.7)%2)
    series=[1.]*t if not demi or t<2 else [.53]+[1.]*(t-1)+[.47]
    if len(series)>3:
        k=R.randint(1,len(series)-2);series[k]+=.08;series[k+1]-=.08
    pente=(d(Z)-d(z))/(Z-z)
    def extrap(x,X):return X+.014*(X-x)
    y=0.
    for g in series:
        p=y;y+=g/t
        x=a+(b-a)*p+.00129;u=a+(b-a)*y-.00129
        X=A+(B-A)*p+.00129;U=A+(B-A)*y-.00129
        v=R.uniform(-.0019,.0019)
        e=R.uniform(.002,.011);f=R.uniform(.002,.0085)
        ll=z+R.uniform(-.0023,.0015);hh=Z+.014*(Z-z)
        points=[(x,ll+e),(x+e,ll),(u-f,ll),(u,ll+f),(extrap(u,U),hh),(extrap(x,X),hh)]
        def prof(x,h):return d(z)+(h-z)*pente+.006+v-(h-z)*.012/(Z-z)
        m.anneaux([[(j,k,prof(j,k)+v0)for j,k in points]for v0 in (-.016,0.)],R.choice(teintes))

def lucarne(m,rive,i):
    z=sommet(i);D=pan(i,z)+.184
    m.face(i*pi/2);rive.face(i*pi/2)
    # L'ouverture traverse le support et le pureau. Tableau menuisé en retrait.
    m.bloc(-.39,.39,z-.04,z+1.25,D-1.05,D-1.005,'fe')
    for s in [-1,1]:
        x=.358*s
        m.bloc(x-.052,x+.052,z-.036,z+.52,D-.992,D-.029,'bo')
        for h in [0,.233,.47]:
            m.bloc(x-.065,x+.065,z+h-.022,z+h+.017,D-.721,D-.007,'cu')
        m.tour(.367*s,D,[(z-.034,.059),(z+.29,.043),(z+.382,.058)],'co',9)
    for h in np.arange(.098,.796,.112):
        b=.339 if h<.43 else .339-.36*(h-.43)
        m.bloc(-b,b,z+h,z+h+.036,D-.686,D-.568,'bo',.007)
    m.bloc(-.427,.427,z-.038,z+.024,D-.574,D+.035,'pl',.006)
    arc(m,0,z+.343,.327,.524,.431,z+1.221,D-.133,D,'cu',True,.016,True)
    for s in [-1,1]:
        # Losanges de la petite bâtière et rive repliée.
        m.lame([(0,z+1.262,D+.073),(.499*s,z+.449,D+.073),(.499*s,z+.449,D-.901),(0,z+1.262,D-.901)],(0,.035,0),'cu')
        m.lame([(.392*s,z+.378,D-.9),(.392*s,z+.378,D),(.392*s,z+.563,D),(.392*s,z+.563,D-.9)],(.042*s,0,0),'cf')
        m.panneau([(s*.37,z+.47),(s*.445,z+.456),(s*.396,z+.607)],D-.78,D-.009,'co')
        m.tube((.5*s,z+.462,D+.076),(0,z+1.279,D+.076),.036,'cv',10)
        m.tube((.5*s,z+.47,D+.074),(.5*s,z+.47,D-.98),.026,'co')
        m.tube((s*.51,z+.014,D-.17),(s*.51,z+.014,D+.03),.017,'pl')
    m.tube((0,z+1.29,D-.937),(0,z+1.29,D+.105),.043,'co',10)
    m.tour(0,D+.045,[(z+1.27,.044),(z+1.36,.026),(z+1.402,.049),(z+1.47,.015),(z+1.583,.009)],'cu',9)
    fleur(m,0,z+1.456,D+.052,.074,'co',4)
    m.boule((0,z+1.596,D+.045),.023,'cu')
    # Jouées sous les rampants du toit.
    for s in (-1,1):
        for step in [0,.5]:
            y=D-.048-step*.428;u=y-.43
            m.lame([(0,z+1.27,y),(.495*s,z+.461,y),(.495*s,z+.461,u),(0,z+1.27,u)],(0,.052,0),'cv' if step else 'cu')

def couverture(fond,pans,tour,rive,luc):
    # Bandeau contre la corniche existante, au nu de ses derniers blocs.
    fond.face(0)
    for z,Z,x,y,mat in [(114.973,115.015,6.52,5.617,'pl'),(115.015,115.057,6.361,5.466,'fon')]:
        fond.bloc(-y,y,z,Z,-x,x,mat)
    for i in range(4):
        angle=i*pi/2
        for lot in (fond,pans,rive):lot.face(angle)
        d=lambda z:pan(i,z);w=lambda z:largeur(i,z)
        z0=sommet(i);fin=z0+.651
        marques=sorted(set([z for z,_ in PENTES]+[z0,fin]))
        for z,Z in zip(marques,marques[1:]):
            coupe=z>=z0 and Z<=fin
            n=max(1,round(hypot(Z-z,d(Z)-d(z))/.111))
            for j in range(n):
                u=z+(Z-z)*j/n;v=z+(Z-z)*(j+1)/n
                if coupe:
                    q=[(-w(u),-.299,-w(v),-.299),(.299,w(u),.299,w(v))]
                else:q=[(-w(u),w(u),-w(v),w(v))]
                for a,b,l,h in q:
                    volige(fond,i,u,v,a,b,l,h,d)
                    ardoises(pans,a,b,l,h,u,v,d)
        ct=[(w(z),z,d(z)+.003)for z,_ in PENTES]
        # Couture de l’arêtier, repliée sous le fût octogonal.
        rive.courbe(ct,.018,'pl',9)
        rive.tube((-w(114.979),114.979,d(114.979)),(w(114.979),114.979,d(114.979)),.025,'pl',8)
        for h in [116.34,118.18,120.93,123.06]:
            for prop in (-.81,-.43,.43,.81):
                x=prop*w(h);y=d(h)
                rive.tube((x,h-.039,y+.01),(x,h+.038,y-.008),.036,'pl')
                rive.courbe([(x-.041,h+.019,y),(x-.041,h+.01,y+.064),(x,h,y+.093),(x+.041,h+.01,y+.064),(x+.041,h+.019,y)],.009,'co',7)
        lucarne(luc,rive,i)
    # Les pans et le tambour se recoupent à l’intérieur. Aucun pan parallèle superposé.
    for i in range(8):
        fond.face(PAS*(i+.5));tour.face(PAS*(i+.5));rive.face(PAS*i)
        z0=122.865;Z=128.252;d=tambour
        w=lambda z:d(z)*K
        volige(fond,i,z0,Z,-w(z0),w(z0),-w(Z),w(Z),d)
        for j in range(50):
            z=z0+j*(Z-z0)/50;u=z+(Z-z0)/50
            ardoises(tour,-w(z),w(z),-w(u),w(u),z,u,d,True)
        rive.tube((0,z0,d(z0)/C),(0,Z,d(Z)/C),.016,'co',8)
    fond.face(0);fond.cone([(128.11,2.105),(128.24,2.105)],'fon')

