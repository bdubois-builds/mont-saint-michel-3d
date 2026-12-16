"""Fûts, corbeilles et arcs porteurs. Lecture de la fig. 54 de Corroyer, photographies R06514–R06530."""
from appareil import *
X=(0.,2.4,7.15,11.70,16.35)
N=3.19
H=6.36           # Différence de niveau interprétée d'après la coupe 31
Z=3.085          # Arase du tailloir
S='Piles et chapiteaux'
A='Doubleaux et arcades'
G='Voûtes d’arêtes'
def rond(p,x,y,sections,m,n=64):
    p.prisme([[(x+r*cos(a),y+r*sin(a),z) for a in progression(0,tau,n)[:-1]] for z,r in sections],m)
def carre(p,x,y,sections,m):
    p.prisme([[(x+i*r,y+j*r,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,r in sections],m)
def chapiteau(p,x,y,k):
    # Astragale et corbeille s'évasant du cercle au carré, sous un tailloir à ressauts.
    rond(p,x,y,[(2.396,.255),(2.41,.284),(2.439,.30),(2.468,.296),(2.488,.274),(2.506,.272)],'calcaire')
    p.prisme([[(x+r*cos(a)/max(abs(cos(a)),abs(sin(a)))**u,
                y+r*sin(a)/max(abs(cos(a)),abs(sin(a)))**u,h)
        for a in progression(0,tau,56)[:-1]]
        for h,r,u in [(2.49,.27,0),(2.556,.284,.05),(2.69,.343,.27),(2.762,.382,.62),(2.836,.403,1),(2.881,.409,1)]],'calcaire')
    for j in range(4):
        a=tau*j/4;d=V((cos(a),sin(a),0));f=V((-sin(a),cos(a),0));e=V((0,0,1));o=V((x,y,2.51))
        def pt(u,v,h):return o+d*u+f*v+e*h
        # Crochets d'angle et feuilles d'eau des faces, nervures incurvées et enroulements.
        for sign in (1,-1,0):
            t0=.261+.024*sign
            for main in [-1,1]:
                lits=[]
                for t in progression(0,1,11):
                    larg=.066+.057*sin(pi*t)+.015*t
                    v0=sign*(.138+.211*t**1.35)
                    bord=[]
                    for h,w in [(0.,0),(.34,.011),(.84,-.006),(1.,-.027),(1.,-.063),(.37,-.068),(0.,-.079)]:
                        v=v0+main*h*larg
                        u=.272+.144*t**1.49+.059*sin(t*pi)+w-(v/.45)**2*.072*(1-t)
                        if sign:
                            u-=.036*(1-t)
                        bord.append(pt(u,v,.019+t*(t0+.021*(k%2))-.027*h*t))
                    lits.append(bord)
                p.prisme(lits,'calcaire')
            if sign:
                a0=pt(.363,sign*.334,.231)
                p.barre(a0,pt(.412,sign*.334,.231),.082,'calcaire',24)
                lits=[]
                for t in progression(0,1,32):
                    w=t*2.72*pi-.671*pi;r=.102*(1.-.892*t)
                    origin=a0+f*(sign*r*cos(w))+e*(r*sin(w))+d*(.047+.030*t)
                    ray=f*(sign*cos(w))+e*sin(w)
                    lits.append([origin+ray*(cos(b)*(.022-.013*t))+d*(sin(b)*(.041-.008*t)) for b in progression(0,tau,8)[:-1]])
                p.prisme(lits,'calcaire')
            else:
                p.barre(pt(.392,0,.25),pt(.449,0,.25),.058,'calcaire',20)
                for n in range(6):
                    rho=tau*n/6
                    p.barre(pt(.435,0,.25),pt(.46,.045*cos(rho),.25+.045*sin(rho)),.015,'calcaire',8)
                p.tore(pt(.451,0,.25),e,f,.056,.056,.009,'calcaire',18,7)
    carre(p,x,y,[(2.861,.396),(2.883,.412),(2.913,.45),(2.928,.453),(2.938,.43),(2.989,.48),(3.062,.48),(Z,.468)],'calcaire')
def supports(b):
    for k,x in enumerate(X[1:-1]):
        p=b.lot('Socle à griffes %d'%(k+1),S,.005)
        carre(p,x,0,[(-.07,.50),(.18,.495),(.208,.465),(.237,.454),(.264,.426)],'base')
        rond(p,x,0,[(.236,.424),(.267,.449),(.30,.434),(.35,.384),(.395,.357),(.422,.354),(.45,.296),(.474,.285),(.497,.298),(.519,.297),(.537,.261)],'granit')
        for a in [.125,.375,.625,.875]:
            v=V((cos(a*tau),sin(a*tau),0))
            p.barre(V((x,0,.315))+v*.33,V((x,0,.264))+v*.53,.064,'base')
        p=b.lot('Fût monolithe %d'%(k+1),S)
        rond(p,x,0,[(.513,.265),(.545,.257),(1.27,.256),(2.38,.246),(2.427,.251)],'fut',96)
        p=b.lot('Corbeille à volutes %d'%(k+1),S,.00145)
        chapiteau(p,x,0,k)
        p.bloc(x-.356,x+.356,-.346,.346,3.071,3.164,'arc')
    p=b.lot('Retombées engagées',S,.004)
    for x,y in [(x,s*N) for x in X for s in (-1,1)]+[(0.,0),(X[-1],0)]:
        if y==0:
            rond(p,x,y,[(-.05,.408),(.18,.41),(.32,.344),(.39,.282),(.451,.255),(2.42,.25)],'granit')
            chapiteau(p,x,y,1);continue
        z=progression(-.033,2.798,9)
        for j,(a,c) in enumerate(zip(z,z[1:])):
            r=uni(.278,.298)
            p.bloc(x-r,x+r,y-.29,y+.29,a+.003,c-.003,'granit')
        carre(p,x,y,[(2.791,.296),(2.819,.327),(2.85,.324),(2.901,.371),(2.941,.402),(3.03,.411),(3.062,.398),(Z,.381)],'arc')
def arc(p,mp,u,v,w=.286,z=Z,cle=5.055,ep=.417,ret=.293):
    """Deux segments circulaires tangents aux piles. Joints perpendiculaires à l'intrados."""
    c=(u+v)/2;r=(v-u)/2-ret;h=cle-z;R=(r*r+h*h)/(2*r)
    ang=atan2(h,R-r)
    for s in (-1,1):
        def pte(a,d,b):
            # À la clef, couper les deux extrados dans un même plan vertical.
            dist=r-R+(R+d)*cos(a)
            if a>=ang-.0041/R:dist=max(0.,(ang-a)*R)
            return mp(c+s*dist,z+(R+d)*sin(a),b)
        def lit(t,d,D,f):
            return [pte(t,l,q) for l,q in [(d,-f),(d,f),(D,f),(D,-f)]]
        p.prisme([lit(t,.009,ep+.033,w-.011) for t in progression(0,ang,40)],'joint')
        # Blocage maçonné au-dessus de l'arc, continu jusqu'au plancher.
        if z>2:p.prisme([[mp(c+s*r*(1-t),h,b) for h,b in ((z+sqrt(max(0,R*R-(R-r*t)**2))+.101,-w+.036),(z+sqrt(max(0,R*R-(R-r*t)**2))+.101,w-.036),(5.796,w-.036),(5.796,-w+.036))] for t in progression(0,1,44)],'joint')
        n=round(ang*R/.231)
        for a,b in zip(progression(0,ang,n),progression(0,ang,n)[1:]):
            g=uni(-.006,.004);f=w+uni(-.006,.006)
            p.prisme([lit(t,g,ep+.009,f) for t in progression(a+.004/R,b-.004/R,3)],'arc')
def voutes(b):
    p=b.lot('Grandes arcades • axe des colonnes',A,.0039)
    for j,(u,v) in enumerate(zip(X,X[1:])):
        arc(p,mury(0),u,v,.292,cle=5.124,ret=.288)
    for j,x in enumerate(X):
        p=b.lot('Doubleaux • ligne %d'%(j+1),A,.004)
        for s in (-1,1):
            if j==4 and s==-1:continue
            arc(p,murx(x),min(0,s*N),max(0,s*N),.268,cle=4.965)
    for j,(u,v) in enumerate(zip(X,X[1:])):
        for s in (1,-1):
            # Le voûtain du XVIIe est repris à l'est par le rampant maçonné de la cage.
            p=b.lot('Travée %d • '%(1+j)+('nord' if s>0 else 'sud'),G)
            x0=u+.209;x1=v-.209
            passage=j==3 and s==-1
            if passage:x1=14.973
            y0=.197;y1=N+.021
            # Intersection de deux berceaux. Quatre quartiers continus, joints de pose décroisés.
            for k in range(2 if passage else 8):
                def P(t,l,d):
                    # Chaque demi-quartier va du piédroit vers la clef.
                    # Arête commune au bord l=-1. Le lit s’élargit vers le faîte.
                    e=.5*(l+1)
                    h=Z+.021+(5.416-Z)*sqrt(max(0,t*(2-.845*t)/(2-.845)))+.085*t*(1-e)+d
                    a=(1-t)*(1 if k%2 else -1)
                    c=(1-t+t*e)*(1 if (k//2)%2 else -1)
                    if k>=4:a,c=c,a
                    if passage:a,c=l,a
                    return ((x0+x1+a*(x1-x0))/2,s*(y0+y1+c*(y1-y0))/2,h)
                ts=[1-cos(pi*.5*q/16) for q in range(17)]
                ts[0]=.00007
                def quarte(l,r,t,T,bas,haut,m):
                    def lit(a):
                        return [P(a,l,bas),P(a,r,bas),P(a,r,haut),P(a,l,haut)]
                    p.prisme([lit(a) for a in progression(t,T,2)],m)
                for i,(t,T) in enumerate(zip(ts,ts[1:])):
                    quarte(-1,1,t,T,.009,.186,'joint')
                    n=max(1,round(((x1-x0) if passage else t*.5*((y1-y0) if k<4 else (x1-x0)))/uni(.296,.407)))
                    ls=progression(-1,1,n)
                    for h in range(1,n):ls[h]+=uni(-.54,.54)/n
                    for l,r in zip(ls,ls[1:]):
                        a=.014/n;d=(T-t)*.039
                        quarte(l+a,r-a,t+d,T-d,uni(-.011,.004),.039,'voute' if uni(0,1)<.77 else 'moellon')
            p.bloc(x0-.03,x1+.03,min(s*y0,s*y1)-.12,max(s*y0,s*y1)+.12,5.609,5.76,'joint')

