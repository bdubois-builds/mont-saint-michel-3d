"""Croix de Jérusalem. Le niveau du gazon et les trois marches du modèle sont conservés."""
from flore import *
from support import pre,ancrer
from bordures import tiges

def mur():
    # Mur pignon vu depuis la pelouse. Face avant selon +Y, lit de joints continu.
    g=Lot('07 • Mur de la Croix • moellons, lits et joints')
    g.bloc(V((56.593,46.35,40.46)),V((64.624,46.35,40.46)),.076,3.06,'Chaux')
    couleurs=['Granit brun','Gris doux','Granit brun','Gris doux','Gris','Sombre','Granit blond','Gris doux','Granit blond']
    def moellon(x0,x1,z0,z1):
        a=V(((x0+x1)*.5,46.381,(z0+z1)*.5))
        v=[]
        for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]:
            q=V((x,46.381,z))
            q.x+=u(-.013,.013)
            q.z+=.024*sin(x*4+z*.7)+u(-.012,.012)
            v.append(q)
        w=[]
        for j,p in enumerate(v):
            w.extend([p.lerp(v[j-1],u(.063,.27)),p.lerp(v[(j+1)%4],u(.061,.24))])
        t=u(.006,.014)
        r0=[a.lerp(o,.985)-Y*.063 for o in w]
        r1=[a.lerp(o,.882)+Y*(t+u(-.003,.004)) for o in w]
        r2=[a.lerp(o,u(.58,.8))+Y*(t+.006+u(.0,.006))for o in w]
        c=pick(couleurs)
        g.tube([r0[::-1],r1[::-1],r2[::-1]],c)
        inventaire['moellons de la Croix']+=1
    y=38.951
    while y<41.94:
        h=u(.105,.171)
        if y+h>41.864:h=41.957-y
        x=56.6
        while x<64.57:
            r=u(.118,.286)
            if x+r>64.5:r=64.614-x
            if h>.144 and rng.random()<.24:
                moellon(x,x+r,y,y+h*.51)
                moellon(x,x+r,y+h*.51,y+h)
            else:moellon(x,x+r,y,y+h)
            x+=r
        y+=h
    for j in range(19):
        a=56.568+.425*j
        g.bloc(V((a,46.142,42.038)),V((a+.417,46.142,42.038)),.71,u(.119,.134),'Gris')
    g.fin()

def calvaire():
    g=Lot('08 • Croix claire • consoles et ferrures')
    def p(x,z,d=0):return V((60.6+x,46.53+d,39.01+z))
    for a,b in [(p(0,.04),p(0,2.758)),(p(-.79,2.024),p(.79,2.024))]:
        g.bloc(a-Y*.035,b-Y*.035,.122,.153,'Plomb')
        g.bloc(a,b,.104,.13,'Zinc')
    for z in [.61,1.55,2.54]:
        g.bloc(p(-.093,z,.07),p(.093,z,.07),.018,.024,'Étain')
        for x in [-.056,.056]:g.axe(p(x,z,.072),p(x,z,.093),.012,'Clou',8)
    g.bloc(p(-.094,2.497,.075),p(.094,2.497,.075),.03,.106,'Étain')
    g.bloc(p(-.081,2.51,.093),p(.081,2.51,.093),.009,.022,'Zinc')
    g.fin()
    # Petite sculpture métallique, traitée pour une lecture à distance.
    g=Lot('08 • Figure du calvaire • étain patiné')
    g.tube([[p(x+r*cos(j*tau/13),z,.18+s*sin(j*tau/13))for j in range(13)]
            for z,x,r,s in [(1.20,.017,.113,.072),(1.34,.02,.137,.096),(1.50,.016,.10,.076),(1.64,0,.134,.085),(1.77,0,.17,.101),(1.84,0,.164,.072),(1.885,0,.065,.057)]],'Étain')
    g.axe(p(0,1.826,.188),p(.027,1.994,.226),.054,'Étain',10)
    g.boule(p(.035,1.983,.254),.084,.092,.114,'Étain',11)
    g.boule(p(.035,2.008,.22),.089,.073,.105,'Plomb',11)
    for side in [-1,1]:
        a=p(side*.136,1.813,.177);b=p(side*.395,1.872,.18);c=p(side*.658,2.015,.094)
        g.axe(a,b,.064,'Étain',10,.043);g.axe(b,c,.048,'Étain',10,.023)
        g.boule(a,.057,.059,.06,'Étain')
        g.boule(c+X*.036*side,.062,.035,.043,'Étain')
        g.axe(c+X*.038*side,c+X*.038*side+.053*Y,.012,'Clou',7)
        a=p(side*.064,1.237,.174);b=p(side*.065-.045,.895,.227);c=p(.017+side*.019,.582,.124)
        g.axe(a,b,.081,'Étain',10,.052);g.axe(b,c,.055,'Étain',10,.026)
        g.boule(b,.05,.064,.061,'Étain')
        g.axe(c,p(.04,.51,.188),.036,'Étain',8)
    g.tube([[p(x+.14*cos(i*pi/8),z+.023*sin(i*2.4),.19+.113*sin(i*pi/8)) for i in range(16)]
            for z,x in [(1.146,0),(1.212,.026),(1.302,.019)]],'Zinc')
    g.fin(True)
    g=Lot('09 • Socle de pierre, mousse et fougères')
    for j in range(34):
        x=u(-3.36,3.25)
        h=.072+.17*math.exp(-x*x*1.84)
        a=p(x,.008,u(-.042,.126))
        g.boule(a,u(.13,.347),u(.133,.297),h,pick(['Roche','Gris','Sombre']),9,.23)
        g.boule(a+Z*.64*h,.171,.147,h*.59,pick(['Mousse','Mousse sèche']),6,.32)
    g.boule(p(0,.072,.089),.41,.345,.264,'Sombre',10,.25)
    for j in range(24):
        x=u(-3.43,3.48)
        if abs(x)<.35:continue
        fougere(g,p(x,-.043,u(.094,.274)),u(.145,.342),7)
    g.fin()

def lisiere():
    g=Lot('10 • Érable pourpre en rive du pré')
    arbre(g,ancrer(g,pre(57.49,52.04),'pré','érable',.045),3.81,1.58,True)
    g.fin()
    g=Lot('11 • Bord de la terrasse et reprises de gazon')
    for j in range(2800):
        x=u(56.91,64.32);y=u(48.64,59.91)
        d=min(x-56.87,64.42-x,y-48.56,60.01-y)
        if d>.34 and j%7:continue
        p=ancrer(g,pre(x,y),'pré','brins',.007)
        tiges(g,p,u(.054,.163)if d<.34 else u(.038,.072))
        if j%10==1:
            e=p+Z*.081
            g.axe(p,e,.00123,'Rameau',4)
            fleuron(g,e,Z,.014,'Crème',10)
    for j in range(107):
        x=u(56.91,58.68);y=u(49.34,56.30)
        p=pre(x,y)
        feuille(g,p+Z*.014,az(u(0,tau))-Z*.12,u(.035,.097),.024,pick(['Ajonc','Feuille morte','Cuivré']),.12)
    for x,y in [(57.0,48.85),(57.11,51.11),(57.04,54.74),(57.43,59.48),(58.,59.5),(61.89,59.58),(63.75,59.47),(64.06,56.85),(64.04,54.1)]:
        p=ancrer(g,pre(x,y),'pré','rosette',.015)
        for j in range(76):
            h=u(.333,.843);d=az(j*2.4);a=p+d*.09
            t=d.cross(Z)*u(.018,.037);b=a+Z*h*.54+d*h*.18;c=a+Z*h*u(.45,1.1)+d*h*u(.35,.85)
            g.ajout([a-t,a+t,b-t,b,b+t,c],[(0,2,3,1),(3,4,1),(2,5,3),(3,5,4)],pick(['Sauge','Ombre','Lierre','If','Reflet']))
        inventaire['rosettes persistantes']+=1
    for j in range(54):
        y=u(48.84,59.22)
        x=pick([56.98,64.22])
        fougere(g,ancrer(g,pre(x,y),'pré','fougère',.012),u(.16,.34),5)
    # Lignes de dalles claires et attaches du portillon au nord.
    for j in range(20):
        y=48.53+j*.581
        a=pre(64.59,y);b=pre(64.59,y+.575)
        g.bloc(a+Z*.111,b+Z*.111,.403,.059,pick(['Gris doux','Gris','Gris doux']))
    g.fin()
    g=Lot('12 • Portillon, pentures et loquet')
    for x in [58.494,59.274,60.074]:
        p=pre(x,60.217)
        g.axe(p-Z*.031,p+Z*.732,.024,'Fonte',8)
        g.boule(p+Z*.746,.032,.032,.033,'Fonte')
        for h in [.071,.519]:g.axe(p+Z*h,p+Z*(h+.054),.032,'Clou',8)
    for i in range(2):
        a=pre(58.51+i*.78,60.24)+Z*.1
        b=pre(59.241+i*.78,60.24)+Z*.575
        g.bloc(a,b,.025,.019,'Fonte')
    p=pre(59.27,60.193)+Z*.584
    g.axe(p-X*.121,p+X*.148,.013,'Fonte',8)
    g.axe(p-X*.04,p-X*.04+Z*.074,.011,'Clou',8)
    g.fin()
def creer():
    etat=rng.getstate()
    mur()
    rng.setstate(etat)
    calvaire();lisiere()
