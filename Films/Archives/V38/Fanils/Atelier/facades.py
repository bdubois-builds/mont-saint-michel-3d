"""Façade sur le Couesnon, glacis et retour de la porte. Repère en mètres, altitudes du projet."""
from ouvrage import *
CENTRE=11.16
RAYON=2.185
NAISSANCE=8.008
def fenetres():
    L=[-9.145,-5.58,-2.034,1.49,4.925]
    H=[8.46,11.171,14.166,16.84]
    a=[];b=[]
    for j,u in enumerate(L+H):
        w=[.97,1.,.982,1.,.97,.94,.965,.971,.945][j]
        q=a if j<5 else b
        if j==5:q.append((7.965,8.515,11.675,12.215))
        else:q.append((u-w/2,u+w/2,11.34-j*.011,13.34-j*.011))
        q.append((u-w/2,u+w/2,15.645-j*.014,17.57-j*.012))
        if j>=5:q.append((u-w/2,u+w/2,19.078-(j-5)*.011,20.937-(j-5)*.013))
    return a,b
def agrafes(C,P,x,X,t,axes):
    for j in range(round((X-x)/1.71)):
        u=x+.96+j*1.744
        if u>X-.28 or any(abs(u-w)<.85 for w in axes):continue
        h=t+C.r.uniform(-.073,.073)
        # Une attache ne doit pas chevaucher les claveaux, même vue en oblique.
        if t<10.6 and math.hypot(u-CENTRE,h-NAISSANCE)<RAYON+.49:
            u=CENTRE+math.copysign(math.sqrt((RAYON+.55)**2-(h-NAISSANCE)**2),u-CENTRE)
        if t<10.6:assert math.hypot(u-CENTRE,h-NAISSANCE)>RAYON+.48
        C.bloc(P,u-.052,u+.052,h-.076,h+.076,'fer',-.033,.003,1,.008)
        C.tube(P(u,h,-.031),P(u,h,-.058),.026,'zinc',7)
def fenetrer(C):
    a,b=fenetres()
    C.groupe('Chaux et baies de la grève')
    for nom,x,X,H,A in [('Aile basse',-11.307,6.08,18.051,a),('Pavillon',6.08,19.472,21.423,b)]:
        C.pan(mer,x,X,10.59,H,A,'enduit')
        for k in A:C.baie(mer,k,nom)
        for h in [11.96,15.066,16.32]+([18.64,19.87]if H>19 else[]):
            agrafes(C,mer,x,X,h,[(u+U)*.5 for u,U,z,Z in A if z-.4<h<Z+.38])
    C.groupe('Harpage et cordons')
    for x,s in [(-11.29,1),(6.077,1),(19.497,-1)]:
        C.chaine(mer,x,s,10.45 if x<0 else 8.86,18.06 if x<0 else 21.43)
    for x,X,z in [(-11.31,19.50,14.579),(-11.31,19.5,15.435),(6.06,19.5,18.021),(6.06,19.5,18.957)]:
        C.bande(mer,x,X,z,.177 if z in (14.579,18.021)else .086,-.083)
    C.groupe('Retour vers le corps de garde')
    A=[]
    for u in [5.18,8.619,11.34,14.25,17.078,19.831]:
        for z,h in [(11.23,1.99),(15.524,1.93),(19.035,1.87)]:
            if z<14 and u>10:continue
            A.append((u-.491,u+.491,z,z+h))
    C.pan(retour,3.22,10.02,10.59,21.43,A,'enduit')
    C.pan(retour,10.02,22.94,14.572,21.43,A,'enduit')
    C.bloc(retour,10.014,22.95,14.50,14.62,'pierre',-.013,.685)
    C.bloc(retour,10.014,22.95,21.22,21.36,'bois',-.009,.655)
    C.chaine(retour,22.95,-1.,14.56,21.43)
    C.plaque(retour,3.22,10.04,3.89,10.594,'mur')
    for b in A:C.baie(retour,b,'Retour')
    C.chaine(retour,3.211,1.,8.85,21.43)
    for z in [14.579,15.435,18.021,18.957]:
        C.bande(retour,3.24,22.922,z,.177 if z in (14.579,18.021)else .086,-.082)
    # Flanc du pavillon, au-dessus de l’aile de deux niveaux.
    C.plaque(gauche,-10.2,-3.218,14.46,21.415,'enduit')
    C.chaine(gauche,-3.215,-1,17.94,21.401)
    C.groupe('Corniches et eaux pluviales')
    for P,u,U,h in [(mer,-11.36,6.07,18.047),(mer,6.05,19.51,21.42),(retour,3.19,22.97,21.42),(gauche,-10.12,-3.16,21.42)]:
        C.bande(P,u,U,h-.12,.135,-.112,'clair')
        C.bloc(P,u,U,h-.033,h+.072,'bois',-.241,.039)
        C.tube(P(u,h+.019,-.272),P(U,h+.019,-.272),.083)
        for j in range(1,int((U-u)/.78)):
            w=u+j*.78
            C.tube(P(w,h-.097,-.066),P(w,h+.005,-.289),.021,'fer',7)
    C.tuyau(mer,5.92,9.92,18.05);C.tuyau(mer,18.646,8.09,21.432)
    C.tuyau(mer,-11.208,12.01,18.04)
    C.tuyau(retour,22.241,14.52,21.41)
    for u in (10.53,14.82):
        C.tube(mer(u,10.98,.013),mer(u,10.878,-.222),.055,'zinc')
        C.tube(mer(u,10.89,-.21),mer(u,10.86,-.244),.072,'fer')
def arc(C):
    C.groupe('Arc muré • pan de maçonnerie')
    c,r,h=CENTRE,RAYON,NAISSANCE
    C.plaque(mer,-14.,c-r,3.72,10.6,'mur')
    C.plaque(mer,c+r,19.471,3.72,10.6,'mur')
    # L'intrados a une profondeur. Les moellons du bouchage sont derrière les claveaux.
    def point(i,R):return c-R*cos(i*pi/23),h+R*sin(i*pi/23)
    def fond(u,v,d):return mer(u,v,d+.47+.148*(u-c)+.19)
    C.plaque(fond,c-r-.13,c+r+.13,4.21,h+r+.12,'mortier')
    C.moellons(fond,c-r-.086,c+r+.086,4.51,h+r+.13,.259,.53,.058)
    C.groupe('Arc muré • voussoirs')
    for j in range(23):
        A,B=point(j,r),point(j+1,r)
        C.plan(mer,[A,B,(B[0],10.6),(A[0],10.6)],'mur')
        ep=.36 if j==11 else .31+C.r.uniform(-.026,.023)
        poly=[point(j+.017,r),point(j+1-.017,r),point(j+1-.017,r+ep),point(j+.017,r+ep)]
        C.prisme(mer,poly,'clair'if j==11 else C.taille(),-.068 if j==11 else -.036,.069,C.r.uniform(.57,1.03),.014)
        C.face([mer(*A,-.004),mer(*B,-.004),fond(*B,.06),fond(*A,.06)],'pierre',.78)
        C.recensement['claveaux']+=1
    for u,e in [(c-r,-1),(c+r,1)]:
        C.face([mer(u,4.01,.0),mer(u,h,0.),fond(u,h,.056),fond(u,4.01,.056)],'mur')
        for i in range(10):
            C.pierre(mer,min(u,u+e*.31),max(u,u+e*.31),h-.403*(i+1),h-.403*i,-.041,.21)
    for h0 in (9.68,10.273):
        agrafes(C,mer,6.85,18.95,h0,[9.94,11.11,12.15])
def talus(C):
    C.groupe('Éperon du mur de grève')
    # Chaque tronçon est calé sur la cassure de pente du nuage et du relevé.
    sommets=[(-14.37,2.56,9.78),(-11.20,2.27,9.96),(-7.20,1.89,10.05),(-1.54,1.34,10.245),(.05,1.52,9.815),(3.22,1.94,9.532),(6.42,2.50,9.22),(8.86,3.055,8.39)]
    def fac(a,b):
        def p(u,z,d):
            t=(u-a[0])/(b[0]-a[0])
            return u,a[1]*(1-t)+b[1]*t+.128*(z-5.)+d,z
        return p
    for j,(a,b)in enumerate(zip(sommets,sommets[1:])):
        x,A,h=a;X,B,H=b
        P=fac(a,b);w=h-.44;W=H-.44
        C.plan(P,[(x,3.6),(X,3.6),(X,W),(x,w)],'mortier')
        C.face([P(x,w,0),P(X,W,0),mer(X,H,.115),mer(x,h,.115)],'mur')
        n=max(1,round((X-x)/.495))
        for k in range(n):
            t=k/n;T=(k+1)/n
            l=x+(X-x)*t+.004;r=x+(X-x)*T-.004
            z=w+(W-w)*t;Z=w+(W-w)*T
            def cap(u,v,d):
                y=P(u,v,-.051)[1]
                return (u,y+(mer(u,v,.1)[1]-y)*d,v+.45*d)
            C.prisme(cap,[(l,z-.19),(r,Z-.19),(r,Z+.018),(l,z+.018)],C.taille(),-.023,1.,C.r.uniform(.65,.98),.01)
        for k in range(21):
            u=x
            while u<X-.03:
                v=min(u+C.r.uniform(.27,.82),X)
                if X-v<.148:v=X
                def haut(u,t):return 3.6+(w+(W-w)*(u-x)/(X-x)-3.6)*t
                z=(k/21)+.00079;Z=((k+1)/21)-.00079
                C.prisme(P,[(u+.006,haut(u,z)+C.r.uniform(-.008,.011)),(v-.005,haut(v,z)+C.r.uniform(-.007,.009)),(v-.008,haut(v,Z)+C.r.uniform(-.009,.007)),(u+.008,haut(u,Z)+C.r.uniform(-.01,.007))],C.taille(),-C.r.uniform(.013,.035),.013,C.r.uniform(.5,1.03),C.r.uniform(.01,.027))
                C.recensement['moellons']+=1
                u=v
        if j in (0,len(sommets)-2):
            u=x if j==0 else X
            h0=w if j==0 else W
            C.face([P(u,3.62,-.005),P(u,h0,-.005),mer(u,h0+.43,.08),mer(u,3.6,.08)],'mur')
    C.groupe('Contrefort du quai et glacis')
    # Le renfort situé à droite de l’ancienne ouverture a un fruit plus marqué.
    def coin(u,z,d):
        return 13.59+u*(1.83-.155*(z-5)),1.52+.348*(z-5)+d,z
    C.plaque(coin,0,1,4.1,9.485,'mortier')
    C.moellons(coin,0,1,4.1,9.475,.312,.408,.032)
    for u in [0,1]:
        C.face([coin(u,4.1,0),coin(u,9.47,0),coin(u,9.47,.39),coin(u,4.1,2.37)],'mur')
    C.face([coin(0,9.47,-.03),coin(1,9.47,-.03),coin(1,9.48,.34),coin(0,9.48,.34)],'pierre')
    # Terre-plein arrondi. Le couronnement est constitué de dalles rayonnantes.
    contour=[(13.68,3.30),(13.68,1.15)]
    contour+=[(15.54-1.86*cos(k*pi/14),1.12-1.86*sin(k*pi/14)) for k in range(8)]
    contour+=[(18.6,-.63),(20.66,.04),(21.51,.95),(21.68,4.75)]
    C.face([(x,y,6.323) for x,y in contour],'pave')
    for (x,y),(X,Y)in zip(contour,contour[1:]):
        e=math.hypot(X-x,Y-y)
        if e<.04:continue
        def front(u,z,d):return x+(X-x)*u/e-(Y-y)*d/e,y+(Y-y)*u/e+(X-x)*d/e,z
        C.plaque(front,0,e,3.55,6.295,'mortier')
        C.moellons(front,0,e,3.55,6.14,.31,.55,.023,'froid')
        C.bande(front,-.015,e+.015,6.125,.223,-.062,'froid')
    # Complément du socle du garde-corps.
    C.plaque(retour,3.25,9.88,4.,7.2,'mur',.013)

