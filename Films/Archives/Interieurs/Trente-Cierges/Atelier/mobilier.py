"""Mobilier amovible. Évocation d'après les clichés 050–055 et WCE 240."""
from metier import *
def embleme(t,x,y,z,r,m):
    p=[]
    for i in range(4):
        a=i*pi/2
        for u,v in [(1,-.41),(1,.41),(.44,.203),(.241,.241),(.203,.44)]:
            p.append((y+r*(u*cos(a)-v*sin(a)),z+r*(v*cos(a)+u*sin(a))))
    t.extrusion(Polygon(p),murx(x),-.016,.004,m)
def sanctuaire(t):
    c=AY;x=16.29
    for i in range(5):
        for j in range(4):
            u=15.27+j*.508;v=c-1.145+i*.458
            t.bloc(u,u+.502,v,v+.452,-.012,.165,'base')
    for i in range(14):
        for j in range(12):
            u=15.305+j*.163;v=c-1.12+i*.16
            mat='terre' if i in [0,13] or j in [0,11] or (i+j)%2 else 'ferme'
            t.bloc(u,u+.158,v,v+.156,.158,.187,mat)
    for z,h,a,b,m in [(.186,.237,.492,.544,'parement'),(.238,.445,.434,.495,'arc'),(.45,.696,.436,.493,'arc'),(.70,.969,.434,.495,'arc'),(.972,1.061,.464,.531,'parement'),(1.063,1.174,.555,.601,'calcaire')]:
        t.bloc(x-a,x+a,c-b,c+b,z,h,m)
    embleme(t,x-.441,c,.638,.245,'sable')
    embleme(t,x-.456,c,.638,.204,'calcaire')
    for sg in [-1,1]:
        q=x+.06,c+.892*sg
        lathe(t,q,[(.18,.099),(.21,.099),(.27,.053),(.31,.02),(1.28,.019),(1.355,.092),(1.383,.096)],'fer')
        for j in range(6):olive(t,(*q,.36+j*.16),.033,.033,.046,'clou')
        lathe(t,q,[(1.376,.04),(1.592,.04),(1.602,.034)],'cire')
        t.barre((*q,1.594),(*q,1.615),.0032,'noir')
        for i in range(3):
            a=2*pi*i/3
            t.barre((*q,.282),(q[0]+.154*cos(a),q[1]+.154*sin(a),.192),.014,'fer')
    # Croix de métal suspendue.
    u=16.13;v=c+.025
    t.barre((u,v,2.83),(u,v,5.412),.003,'fer',8)
    for d,r,m in [(0,.022,'or'),(-.024,.009,'brun')]:
        t.bloc(u+d-.019,u+d+.019,v-r,v+r,2.039,2.846,m)
        t.bloc(u+d-.019,u+d+.019,v-.298,v+.298,2.574-r,2.574+r,m)
    for h,k in [(0,2.574),(-.26,2.574),(.26,2.574),(0,2.807),(0,2.093)]:
        olive(t,(u-.043,v+h,k),.008,.018,.018,'or')
    # Tabernacle sur console et deux petits panneaux sur la courbe.
    t.bloc(17.962,18.66,c-.235,c+.235,.899,1.006,'bois')
    t.extrusion(Polygon([(c-.174,1),(c+.174,1),(c+.174,1.297),(c,1.486),(c-.174,1.297)]),murx(18.016),0,.349,'or')
    t.extrusion(cintre(c,1.239,.113,1.04),murx(18.01),-.004,.01,'bleu')
    embleme(t,18.006,c,1.19,.075,'or')
    for sg in [-1,1]:
        a=sg*.677
        def m(y,z,d):return AX+(AR+d)*cos(a)-y*sin(a),c+(AR+d)*sin(a)+y*cos(a),z
        for l,z,d,mat in [(.191,.314,-.06,'bois'),(.182,.304,-.074,'or'),(.166,.288,-.082,'grenat'),(.159,.278,-.087,'or')]:
            t.extrusion(rect(-l,1.553-z,l,1.553+z),m,d,d+.039,mat)
        for z,ra,rb,d,mat in [(1.621,.119,.122,-.098,'grenat'),(1.621,.112,.113,-.101,'or'),(1.614,.078,.091,-.111,'brun'),(1.61,.055,.072,-.12,'peau')]:
            t.extrusion(Polygon([(ra*cos(a),z+rb*sin(a)) for a in progression(0,tau,28)[:-1]]),m,d,d+.011,mat)
        t.extrusion(Polygon([(-.148,1.284),(.148,1.284),(.127,1.491),(.039,1.539),(-.044,1.539),(-.122,1.464)]),m,-.105,-.077,'bleu' if sg>0 else 'grenat')
        for w in [-1,1]:
            olive(t,m(w*.021,1.622,-.127),.005,.005,.004,'brun')
            t.barre(m(.113*w,1.31,-.121),m(.046*w,1.462,-.123),.013,'or')
        t.barre(m(-.013,1.576,-.122),m(.013,1.576,-.122),.004,'brun')
        t.extrusion(rect(-.023,1.316,.063,1.433),m,-.136,-.104,'bois')
        for y1,y2,h,k in [(-.012,.048,1.382,1.392),(.013,.022,1.337,1.417)]:
            t.extrusion(rect(y1,h,y2,k),m,-.142,-.132,'or')
def vierge(t):
    x=14.98;y=.917;z=1.42
    t.bloc(x-.4,J+.017,y-.466,y+.466,z-.06,z,'brun')
    for s in [-1,1]:t.barre((J,y+s*.36,z-.5),(x-.329,y+s*.36,z-.049),.018,'fer')
    t.bloc(x-.32,x+.26,y-.346,y+.346,z,z+.129,'base')
    t.bloc(x-.112,x+.222,y-.278,y+.278,z+.126,z+.612,'arc')
    # La sculpture est suggérée en volume sans reproduire les détails du visage.
    def p(a,b,c):return x+a,y+b,z+c
    def pan(profil,m,c=0):
        def r(a,b,h,u,v,f):
            w=1+f*(.084*cos(11*a+h*2)+.046*cos(6*a-h*4))
            return p(b+w*u*cos(a),c+w*v*sin(a),h)
        t.prisme([[r(a,b,h,u,v,g) for a in progression(0,tau,64)[:-1]] for h,b,u,v,g in profil],m)
    pan([(.113,-.102,.246,.303,1),(.186,-.092,.219,.296,1),(.427,-.068,.225,.287,1),(.601,-.094,.225,.301,.8),(.675,-.112,.184,.263,.86),(.775,.039,.106,.201,.5),(.907,.041,.108,.173,.4)],'grenat')
    pan([(.647,.009,.174,.228,.72),(.853,.034,.12,.163,.52),(1.012,.021,.16,.209,.25),(1.154,.034,.149,.235,.32),(1.208,.047,.101,.105,0),(1.302,.021,.068,.076,0)],'calcaire')
    for s in [-1,1]:
        for j in range(3):
            v=s*(.089+j*.062)
            pts=[p(-.129,v,.697),p(-.28,v,.593),p(-.293,v*.942,.48),p(-.276,v*.721,.306),p(-.318,v*.678,.185)]
            t.prisme([[q+V((.013*cos(a),.014*sin(a),0)) for a in progression(0,tau,9)[:-1]] for q in map(V,pts)],'terre')
        pan([(.631,.018,.126,.091,.59),(.841,.068,.091,.058,.32),(1.118,.021,.122,.082,.481),(1.175,.005,.088,.062,.4),(1.333,.009,.083,.052,.12),(1.458,.015,.054,.038,0)],'calcaire',s*.13)
        t.barre(p(.02,s*.197,1.1),p(-.109,s*.266,.918),.064,'arc')
        t.barre(p(-.109,s*.266,.918),p(-.214,s*.244,.852 if s>0 else 1),.058,'calcaire')
        olive(t,p(-.221,s*.246,.848 if s>0 else 1),.05,.039,.073,'peau')
        olive(t,p(-.265,s*.164,.164),.092,.048,.038,'brun')
    def tete(a,d,h,k):
        olive(t,p(a+.028*k,d,h+.018*k),.137*k,.138*k,.16*k,'brun',24)
        olive(t,p(a-.037*k,d,h),.111*k,.114*k,.146*k,'peau',24)
        olive(t,p(a-.141*k,d,h-.017*k),.024*k,.019*k,.039*k,'peau')
        for s in [-1,1]:
            olive(t,p(a-.14*k,d+.043*s*k,h+.013*k),.008*k,.016*k,.006*k,'bois')
        olive(t,p(a-.136*k,d,h-.063*k),.006*k,.023*k,.005*k,'grenat')
    tete(-.013,0,1.378,1)
    lathe(t,(x,y),[(z+1.484,.13),(z+1.515,.145),(z+1.529,.149)],'or')
    for a in progression(0,tau,12)[:-1]:olive(t,p(.14*cos(a),.14*sin(a),1.543),.016,.016,.03,'or')
    pan([(.672,-.203,.103,.118,.91),(.969,-.182,.076,.082,.61),(1.081,-.185,.076,.112,.19),(1.116,-.189,.038,.045,.16)],'bleu',-.113)
    tete(-.194,-.112,1.18,.613)
    for s in [-1,1]:
        t.barre(p(-.193,-.113+s*.068,1.064),p(-.251,-.11+s*.101,1.02+s*.074),.027,'bleu')
        olive(t,p(-.255,-.11+s*.101,1.023+s*.074),.025,.023,.031,'peau')
def disposer(b):
    t=b.lot('Autel et mobilier liturgique',F,.002)
    sanctuaire(t)
    vierge(b.lot('Vierge assise polychrome • évocation',F))
    # Pupitre et porte-cierges en fer forgé.
    x=15.038;y=-.789
    lathe(t,(x,y),[(.103,.054),(.228,.031),(1.001,.018),(1.066,.048)],'fer')
    for a in [0,tau/3,2*tau/3]:
        t.barre((x,y,.22),(x+.249*cos(a),y+.249*sin(a),.006),.017,'fer')
    for z,r,w,m in [(1.087,.16,.257,'brun'),(1.118,.144,.218,'grenat'),(1.125,.139,.209,'cire')]:
        t.prisme([[(x+q,y+v,z+.47*q+e) for q,e in [(-r,-.022),(r,-.022),(r,0),(-r,0)]] for v in [-w,w]],m)
    for u in [14.069,14.35]:
        for i in range(13):
            h=1.23-.042*(12-i) if u>14.2 else .97-.035*(12-i)
            lathe(t,(u,.336+i*.095),[(0,.012),(h-.114,.012),(h-.099,.022),(h,.002)],'fer',8)
        for d in (.09,.373,.651):t.barre((u,.314,d),(u,1.49,d+.311),.023,'bois')
    for v in [.336,1.467]:t.barre((14.05,v,.282),(14.427,v,.282),.017,'fer')
    for x in (7.942,8.821,9.714):
        for a,l in [(-3.363,1.833),(.136,1.692)]:
            t.bloc(x-.168,x+.164,a,a+l,.425,.488,'bois')
            for h in [.695,.834]:t.bloc(x-.168,x-.133,a,a+l,h,h+.11,'bois')
            for v in [a+.081,a+l-.154]:
                t.bloc(x-.179,x+.169,v,v+.087,.001,.454,'brun')
                t.bloc(x-.232,x-.166,v,v+.087,.004,.947,'brun')
            t.bloc(x-.214,x+.062,a+.13,a+l-.117,.127,.167,'brun')
