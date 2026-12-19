"""Tôles en chevrons, arêtiers, crosses de la flèche et transition sous l'archange."""
from moulures import *

def apotheme(z):
    # Fruit de la pyramide et cote du support circulaire sous l’archange.
    return 1.231-.06138*(z-134.)

def crosse(m,z,d,x,l,diam,ton,axis=0):
    v=cos(axis);u=sin(axis)
    def p(t,r):return (x+u*t*l,z+r*l,d+v*t*l)
    m.courbe([p(t,r)for t,r in [(-.02,-.26),(.18,-.12),(.37,.018),(.64,.066),(.85,.083),(1.,.028)]],
       np.array([1.15,1.31,1.,.69,.78,.91])*diam,ton,8)
    m.boule(p(.917,-.063),(diam,diam*1.12,diam),ton,9,6)
    feuille(m,[p(t,r)for t,r in [(0,-.04),(.23,.035),(.56,.129),(.826,.161),(1.084,.123),(1.091,-.007)]],
            diam*np.array([.22,.51,1.,1.37,1.10,.35]),ton,(v,0,-u))
    for s in (-1,1):
        m.boule(np.array(p(.754,.042))+np.array((v,0,-u))*s*diam*.747,(diam*.663,diam*.692,diam*.873),ton)

def tole(fond,m,ar,rub):
    # Le bas de la couverture s'évase au droit de la ceinture de feuillage.
    fond.cone([(133.78,1.852),(133.965,1.837),(134.19,1.565),(134.36,1.41),(134.945,1.26),(151.778,.137)],'cf')
    for j in range(8):
        a=(j+.5)*PAS;m.face(a);rub.face(a)
        for z,Z,d,D in [(133.802,133.998,1.772,1.717),(133.998,134.215,1.717,1.459),(134.215,134.42,1.459,1.268),(134.42,135.112,1.268,1.154)]:
            m.anneaux([[(-K*d,z,d+e),(K*d,z,d+e),(K*D,Z,D+e),(-K*D,Z,D+e)]for e in (-.048,.005)],'cu')
        # Les lignes de pliage descendent depuis les nervures principales.
        def bord(z,s):
            h=z+s*((j%2)*2-1)*min(1.,(z-134.02)*1.78)*K*.849*apotheme(z)
            return (s*K*apotheme(h),h,apotheme(h))
        for k in range(40):
            z=134.028+k*.446;h=z+.446
            v=R.uniform(-.0018,.003)
            points=[bord(z,-1),bord(z,1),bord(h,1),bord(h,-1)]
            m.anneaux([[(x,u,d+e)for x,u,d in points]for e in (-.016,v)],R.choices(['c1','c2','c3','c4','c5'],[38,31,11,13,7])[0])
            rub.tube(*[(x,u,d+.0075)for x,u,d in points[:2]],.0095,'co',7)
            if k<28:
                for x,u,d in points[:2]:
                    rub.boule((x*.766,u+(z-u)*.234+.027,apotheme(u+(z-u)*.234)+.008),.0088,'co',6,4)
        a=j*PAS
        ar.face(a);rub.face(a)
        # Relevé sur l’arête et tore extérieur, légèrement amincis vers le sommet.
        def large(z):return .064-.0021*(z-134.)
        for z,Z in [(134.21,137.67),(137.62,144.48),(144.43,151.93)]:
            ar.anneaux([[(-large(v),v,apotheme(v)/C-.044),(-large(v),v,apotheme(v)/C+.046),(large(v),v,apotheme(v)/C+.046),(large(v),v,apotheme(v)/C-.044)]for v in (z,Z)],'co')
        ar.courbe([(0,h,apotheme(h)/C+.058)for h in [134.35,136.,151.89]],[.057,.052,.026],'cu',10)
        for k in range(12):
            z=136.61+k*1.402;d=apotheme(z)/C+.049
            if z>152.23:break
            e=1.-.032*k
            ar.tube((0,z-.175*e,d+.019),(0,z+.069*e,d-.004),large(z)*1.038,'cu',9)
            crosse(ar,z,d,0,.269*e,.048*e,'cu')
    # Pied de la hampe et consoles terminales visibles sur les clichés rapprochés.
    fond.cone([(151.727,.189),(151.809,.205),(151.97,.185),(152.94,.134),(153.56,.124),(153.76,.132),(154.684,.134)],'co',24)
    for j in range(8):
        ar.face(j*PAS);rub.face(j*PAS)
        ar.tube((0,151.689,.219),(0,153.574,.11),.032,'cv',9)
        ar.panneau([(-.114,151.809),(0,152.157),(.114,151.809),(.076,151.793),(0,151.997),(-.076,151.793)],.129,.251,'cu')
        ar.courbe([(0,152.067,.224),(0,152.124,.297),(0,152.30,.368)],[.043,.029,.011],'co',8)
        ar.boule((0,152.294,.371),.027,'cv')
        for s in (-1,1):
            rub.tube((s*.118,151.812,.239),(0,152.149,.241),.016,'cv',8)
    for z,d in ((151.826,.248),(153.738,.231),(154.588,.151)):
        fond.cone([(z-.111,d*.645),(z-.065,d*.76),(z-.04,d*.952),(z,d),(z+.047,d*.91),(z+.085,d*.674)],'cu',24)

def clochetons(m,dor,br):
    for j in range(8):
        angle=j*PAS;m.face(angle);dor.face(angle);br.face(angle)
        def section(z,r,w):
            return [(-w,z,r-w),(-w,z,r+w),(w,z,r+w),(w,z,r-w)]
        m.anneaux([section(*q)for q in [(133.37,1.763,.127),(133.72,1.794,.156),(133.788,1.798,.165),(134.61,1.783,.127),(134.685,1.768,.144),(134.735,1.767,.123),(136.883,1.723,.082),(136.992,1.723,.108)]],'cu')
        m.tour(0,1.73,[(136.93,.123),(136.998,.141),(137.06,.144)],'co',4,pi/4)
        for s in (-1,1):
            m.tube((s*.102,134.65,1.867),(s*.058,136.932,1.797),.017,'cv')
            br.courbe([(s*.04,136.62,1.724),(s*.04,136.949,1.561),(s*.04,137.21,1.381),(s*.04,137.39,1.181)],[.044,.045,.046,.042],'co',7)
        br.bloc(-.068,.068,136.052,136.164,1.125,1.747,'cu',.014)
        br.courbe([(0,135.823,1.748),(0,136.028,1.656),(0,136.079,1.454)],[.052,.049,.039],'cu')
        dor.tour(0,1.724,[(137.028,.132),(137.266,.118),(139.531,.023),(139.571,.012)],'or',8,pi/8)
        for k in range(6):
            z=137.253+k*.386
            r=.118-k*.0142
            dor.tour(0,1.724,[(z-.066,r*.86),(z-.036,r*1.04),(z+.012,r*1.038),(z+.047,r*.84)],'br',8)
            for i in range(4):
                g=i*pi/2+pi/4
                crosse(dor,z,1.724+r*.77*cos(g),r*.77*sin(g),.152-.006*k,.029-.0014*k,'or',g)
        dor.tour(0,1.724,[(139.346,.026),(139.436,.065),(139.479,.052),(139.529,.087),(139.569,.061),(139.644,.008)],'or',9)
        for s in (-1,1):
            dor.tube((0.,139.417,1.724),(s*.104,139.513,1.724),.021,'or')
            dor.boule((s*.107,139.523,1.724),.039,'or')

def rinceaux(m):
    for j in range(8):
        m.face((j+.5)*PAS)
        m.bloc(-.672,.672,133.816,133.877,1.712,1.778,'br',.008)
        for s in [-1,1]:
            def lier(q,r=.018):
                m.courbe([(s*x,z+133.852,1.769-.34*z)for x,z in q],r,'or',7)
            lier([(0,.019),(.125,.123),(.19,.24),(.211,.293),(.31,.326),(.391,.301),(.415,.207),(.37,.171),(.32,.201)])
            lier([(.19,.237),(.217,.143),(.297,.071),(.384,.053),(.507,.09),(.641,.218)],.021)
            for k,(x,z)in enumerate([(.158,.142),(.259,.09),(.454,.122),(.574,.202),(.159,.356)]):
                feuille(m,[(s*(x+a),133.85+z+b,1.771-.34*(z+b)+c)for a,b,c in [(.007,-.025,0),(-.009,.045,.038),(-.054,.093,.061),(-.087,.094,.031)]],[.012,.047,.049,.004],'or',(1,0,0),True)
            fleur(m,s*.329,134.061,1.703,.081,'or')
        m.courbe([(0,133.849,1.776),(0,134.235,1.646),(0,134.443,1.59)],[.037,.024,.012],'or')
        fleur(m,0,134.328,1.637,.162,'or',5)
        for s in [-1,1]:
            lier([(0.,.268),(.064,.338),(.142,.383),(.215,.333)],.025)
def pyramide(a,b,c,d,e,f,g,h):
    tole(a,b,c,d);clochetons(e,f,g);rinceaux(h)

