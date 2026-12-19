"""Raccord proposé entre la ruelle du Cimetière et le perron de la maison 057.

L'extrémité du dallage et le bord de la ruelle sont relevés sur la V60.
Le portillon et ses deux degrés sont une hypothèse de passage.
"""
from math import sin, cos, pi, tau
from mathutils import Vector as V
from cours import Repere, Lot, palette, paver, pierres, Z, retirer_plantations

R=Repere(69.2876,-65.845,.739476,.673183)
d,e=R.d,R.e
def bas(x,y):return 22.922+.019*x-.012*y
def haut(x,y):return 23.275-.059*y+.018*(x-7.62)
def mi(x,y):return 23.145-.020*(y-.82)
def seuil(g):
    # L'arête du mortier ancien est en biais. Au sommet, chaque pierre touche
    # la première rangée du pavage de rue sans recouvrir les pavés.
    def bord(y):return 8.072-.064*y
    def module(u0,u1,y0,y1,z,dz,k,b=.006):
        c=[(u0,y0),(u0,y1),(u1,y1),(u1,y0)]
        g.section([[R(x(y)+t*(b if i<2 else -b),y+t*(b if i in (0,3)else -b),z(x(y),y)+h)
                    for i,(x,y) in enumerate(c)]for t,h in ((0,-dz),(0,-b),(1,0))],k)
    paver(g,R,(5.94,6.831,-.035,2.263),bas,22.12,.201)
    for j in range(3):
        y0=(0,.446,.951)[j];y1=(.446,.951,1.533)[j]
        module(lambda y:6.816,lambda y:7.232,y0+.001,y1-.003,mi,.242,g.choix(pierres),.012)
    module(lambda y:7.205,bord,-.025,1.457,lambda x,y:haut(x,y)-.024,.5,'Mortier',.001)
    for j in range(4):
        y0,y1=[-.022,.369,.786,1.147][j],[.369,.786,1.147,1.453][j]
        x=7.574+.048*(-1)**j
        module(lambda y:7.177,lambda y:x,y0+.003,y1-.003,haut,.129,g.choix(('Granit','Grès')),.012)
        module(lambda y:x+.004,bord,y0+.003,y1-.003,haut,.128,g.choix(pierres),.008)
    # Joues sous les nez et retour au droit de la partie basse du muret existant.
    for i,x in enumerate((6.999,7.227)):
        g.bloc(R(x,.736,22.651),d,e,(.334,.124)[i],1.482,.716,'Gneiss',.006)
    g.bloc(R(7.037,1.89,22.586),d,e,.426,.77,.85,'Mortier')
    for j in range(3):
        g.bloc(R(7.044,1.628+.254*j,23.025),d,e,.444,.247,.092,g.choix(pierres),.009)
    # Trois dés irréguliers de couronnement raccordés au garde-corps hérité.
    for i in range(3):
        g.bloc(R(6.161+i*.441,2.343,23.037),d,e,.434,.213,.171,'Gneiss',.008)
    for j in range(3):
        for i in range(4):
            g.bloc(R(6.089+i*.321,2.257,22.973-.142*(j+.5)),d,e,.315,.17,.139,g.choix(pierres),.004)
    # La rampe prend appui sur le dernier montant de la V60.
    p=R(5.63,2.354,bas(5.63,2.354)+.103)
    q=R(7.29,2.344,23.176)
    for j in (1,2):
        v=p.lerp(q,j/2)
        g.tige(v-Z*.10,v+Z*.895,.018,'Fer',n=12)
        for h in (.03,.811):g.tige(v+Z*(h-.02),v+Z*(h+.017),.026,'Fer',n=12)
    for h,r in ((.104,.011),(.79,.011),(.895,.024)):
        g.tige(p+Z*h,q+Z*h,r,'Fer',n=12)
    for i in range(1,16):
        if i==8:continue
        v=p.lerp(q,i/16)
        g.tige(v+Z*.104,v+Z*.79,.007,'Vert wagon',n=8)

def ferronnerie(g):
    """Vantail ouvert vers la terrasse, gonds sur le retour du parapet."""
    # Le support se cale contre le mur bas. La face opposée reçoit la gâche.
    for j in range(8):
        g.bloc(R(7.343,.099,23.237+(j+.5)*.185),d,e,.279,.215,.187,g.choix(pierres),.005)
    for h,w in [(24.73,.344),(24.787,.293)]:
        g.bloc(R(7.343,.112,h),d,e,w,w-.05,.067,'Gneiss',.005)
    g.bloc(R(7.31,.222,23.992),d,e,.075,.029,.148,'Fer',.008)
    g.bloc(R(7.306,.239,23.99),d,e,.041,.009,.06,'Suie')
    A=R(7.259,1.424,23.253)
    g.bloc(A+d*.064,d,e,.081,.075,2.798,'Fer',.009)
    for h in (.054,.241,.996,1.223,1.362):
        g.bloc(A+d*.064+Z*h,d,e,.099,.095,.042,'Vert wagon',.006)
    for h in (.21,1.132):
        g.tige(A+Z*h-d*.052+e*.009,A+Z*h+d*.083,.019,'Fer',n=10)
        g.tige(A+Z*(h-.042),A+Z*(h+.061),.024,'Zinc',n=12)
    angle=.225
    u=-cos(angle)*d+sin(angle)*e
    v=sin(angle)*d+cos(angle)*e
    def p(x,y,h):return A+u*x+v*y+Z*h
    def volute(x0,z0,sens):
        pts=[]
        for j in range(22):
            t=j/21
            r=.061-.048*t
            a=sens*(1.5*pi+2.7*pi*t)
            pts.append(p(x0+cos(a)*r,0,z0+sin(a)*r))
        for a,b in zip(pts,pts[1:]):g.tige(a,b,.006,'Fer',n=7)
    for h in (.085,.269,1.038,1.23):
        g.bloc(p(.603,0,h),u,v,1.17,.039,.035,'Vert wagon',.004)
    for j in range(10):
        x=.043+.125*j
        g.bloc(p(x,0,.672),u,v,.027 if j in (0,9)else .015,.026,1.19,'Fer',.003)
        for h in (.084,1.046,1.223):
            g.tige(p(x,-.024,h),p(x,.026,h),.012,'Zinc',n=9)
        h=1.282+.071*sin((j/9)*pi)
        g.tige(p(x,0,1.245),p(x,0,h),.011,'Fer',n=8)
        g.tige(p(x,0,h),p(x,0,h+.025),.015,'Vert wagon',fin=.023,n=8)
        g.tige(p(x,0,h+.025),p(x,0,h+.081),.023,'Vert wagon',fin=.001,n=8)
        if j<9:
            volute(x+.062,1.151,-1)
            volute(x+.062,.161,1)
    g.bloc(p(1.121,0,.746),u,v,.154,.061,.207,'Fer',.009)
    g.tige(p(1.118,-.059,.789),p(1.118,.064,.789),.016,'Zinc',n=12)
    for j in range(24):
        def anse(i):return p(1.117+.052*cos(i*tau/24),-.066,.745+.052*sin(i*tau/24))
        g.tige(anse(j),anse(j+1),.006,'Zinc',n=7)
    g.bloc(p(1.181,0,.718),u,v,.057,.059,.031,'Zinc')

def construire(a):
    mats=palette()
    for m in mats.values():m.name=m.name.replace('V60 • Cours','V61 • Palier')
    for j,fn in enumerate([seuil,ferronnerie]):
        g=Lot(a.coll,mats,fn.__name__,653+j)
        g.nom='V61 • Ruelle • '+('Seuil et retour' if not j else 'Portillon en fer forgé')
        fn(g);g.former()
    # Suivre le biais du mortier de rue et ne décaisser que sous le palier.
    def bord(y):return 8.072-.064*y
    coins=[R(5.94,-.024,0),R(bord(-.024),-.024,0),R(bord(1.45),1.45,0),R(5.94,1.45,0)]
    a.prisme('Versants et grève du Mont',coins,22.84,23.59)
    def sous_palier(v):
        if not 22.15<v.z<23.62:return False
        w=v-R.p
        y=w.dot(e)
        return -.024<y<1.45 and 5.94<w.dot(d)<bord(y)
    plantes=retirer_plantations(a,sous_palier)
    p=next(r for r in a.parcours if r['id']=='CO1')['points']
    depart=next(r for r in a.parcours if r['id']=='CO4')['points'][0]
    points=[depart]
    points.extend(R(x,y,h) for x,y,h in [
        (8.561,.608,23.297),(8.31,.762,23.275),(8.072,.815,23.25),(7.744,.831,23.235),
        (7.381,.84,23.22),(7.045,.844,23.145),(6.64,.863,23.032),(6.17,.907,23.021),
        (5.693,1.11,23.017),(4.88,1.294,22.99),(3.35,1.39,22.963),(2.102,1.374,22.951),
        (1.165,1.337,22.927),(.63,1.249,22.917),(.23,1.062,22.913)])
    points.extend(p[5:])
    a.trajet('CO5',points,largeur=.61,hauteur=1.90)
    a.vue('CO5','Le portillon depuis la ruelle',R(9.06,.452,24.812),R(4.55,1.22,23.855),18.5,.44,.015,'matin')
    return dict(implantations_retirees=plantes,seuil=list(R(7.3,.83,23.227)),provenance='Extrémités de CO1 et CO4 en V60',
                interpretation='Deux degrés en pierre, grille à volutes et position du vantail proposés en V61.')

