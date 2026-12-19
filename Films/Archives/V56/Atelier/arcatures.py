"""Mur des logis au levant. Les profondeurs sont comptées suivant la normale à la façade."""
from taille import *
from axe import *
def face(u,z):return .064-.004*(z-67)
travees=[-3.653+i*1.039 for i in range(8)]
def profil(lot,u,d,sections,m,n=12):
    lot.anneaux([[(u+r*cos(a*2*pi/n),z,d-r*sin(a*2*pi/n))for a in range(n)] for z,r in sections],m)
def grille(lot,u,r,z,Z,d,n=3,nb=4,b=.015,m='fer'):
    for t in np.linspace(u-r,u+r,n+2)[1:-1]:
        lot.tube((t,z-.018,d),(t,Z+.015,d),b,m)
    for t in np.linspace(z,Z,nb+2)[1:-1]:
        lot.tube((u-r-.026,t,d+b),(u+r+.026,t,d+b),b,m)
def plombs(lot,u,r,z,Z,d,pas=.128):
    for sgn in (-1,1):
        for i in range(-2,int((Z-z)/pas)+3):
            x=i*pas+z
            a=max(-r,(z-x)/1.28);b=min(r,(Z-x)/1.28)
            if b-a>.014:
                lot.tube((u+sgn*a,x+1.28*a,d),(u+sgn*b,x+1.28*b,d),.0047,'came',6)
def table(lot,u,r,z,Z,g,h,t):
    # tableaux et appuis travaillés en profondeur
    for s in (-1,1):
        for a,b in assises(z,Z,.267):
            v=sorted((u+s*r,u+s*(r+t)))
            lot.bloc(*v,a+.003,b-.003,g,h,ton(),.012,.006)
    lot.bloc(u-r-t,u+r+t,z-.082,z,g,decal(h,.027),rive(),.009,.007)
def clair(v,f,m,u,z,Z,h=0):
    r=.189;d=-.383
    table(m,u,r,z,Z,d-.094,-.083,.093)
    if h:
        cintre(m,u,r,Z,h,.083,-.094,.4,k=.48,nb=10,haut=Z+h+.131,debord=.007)
        v.panneau(panneau(u,r+.014,z-.014,Z,h+.02,.48),d-.123,d,'vitra1')
        for j in (-1,0,1):
            zz=Z+h*(1-abs(j)*.344)
            f.tube((u+j*.08,Z,d+.009),(u+j*.08,zz,d+.009),.006,'came')
    else:
        m.bloc(u-r-.111,u+r+.111,Z,Z+.076,d-.09,-.093,rive(),.009,.01)
        v.bloc(u-r-.023,u+r+.023,z-.038,Z+.025,d-.123,d,'vitra0')
    plombs(f,u,r,z,Z,d+.009,.146)
    grille(f,u,r,z,Z,d+.051,1,4,.012)
    for y in (z+.019,Z-.019):f.bloc(u-r,u+r,y-.022,y+.022,d,d+.051,'fer',.005)
    v.bloc(u-r-.04,u+r+.04,z-.105,Z+h+.08,-.694,d-.063,'ombre')
def baie_basse(m,v,f,u,r,a,b,n,d):
    table(m,u,r,a,b,d-.32,d+.022,.105)
    m.bloc(u-r-.16,u+r+.16,b,b+.128,d-.324,d+.027,rive(),.01,.006)
    v.bloc(u-r-.061,u+r+.061,a-.068,b+.075,d-.45,d-.295,'vitra2')
    grille(f,u,r,a,b,d-.109,n,2,.016)
def corps(m,c,colon,v,f,s):
    for i,x in enumerate(travees):
        a,b=x-.463,x+.463
        def nu(u,U,z,Z):mur(m,u,U,z,Z,-.139,.265,.471,.64)
        def intervalle(z,Z,r):
            nu(a,x-r,z,Z);nu(x+r,b,z,Z)
        if 0<i<7:
            nu(a,b,68.413,68.64)
            intervalle(68.64,69.65,.148)
            baie_basse(c,v,f,x,.148,68.64,69.65,1,-.135)
            nu(a,b,69.65,70.95)
        else:nu(a,b,68.413,70.95)
        if i%2==0:
            intervalle(70.95,72.53,.189);nu(a,b,72.53,72.85)
            intervalle(72.85,74.772,.189)
            clair(v,f,c,x,70.95,72.53);clair(v,f,c,x,72.85,74.277,.347)
            # Fond du tympan caché derrière les voussoirs.
            m.bloc(x-.21,x+.21,74.54,74.795,-.71,-.465,'mortier')
        else:nu(a,b,70.95,74.773)
        cintre(c,x,.451,74.128,.601,.061,face,.48,k=.43,nb=14,haut=74.89,debord=.014)
        for j in range(22):
            p,q=[(*arc(x,.459,74.128,.612,t*pi/22,.43),.016)for t in (j,j+1)]
            colon.tube(p,q,.027,rive(),10)
        # Arase inclinée, au pied de chaque panneau.
        s.bloc(a,b,68.411,68.617,-.43,lambda u,z:.061-.953*(z-68.411),rive(),.007,.006)
    for i in range(9):
        x=travees[0]-.5195+i*1.039
        mur(m,x-.061,x+.061,68.4,74.89,-.005,.334,.175,.79)
        for a,b in assises(68.862,73.914,.39):
            profil(colon,x,-.006,[(a+.001,.062),(a+.011,.066),(b-.008,.066),(b-.001,.062)],rive())
        for z,Z,secs in [(68.4,68.87,[(0,.091),(.11,.097),(.17,.078),(.41,.079),(.44,.105),(.7,.102),(.81,.079),(.94,.086),(1,.065)]),
                           (73.903,74.193,[(0,.064),(.09,.08),(.15,.071),(.27,.07),(.69,.104),(.78,.094),(.89,.119),(1,.112)])]:
            profil(colon,x,-.012,[(z+(Z-z)*a,r) for a,r in secs],rive())
        for dx in (-.057,0,.057):
            colon.tube((x+dx*.54,73.985,.048),(x+dx,74.095,.077),.02,rive())
        colon.bloc(x-.114,x+.114,74.161,74.21,-.124,.111,rive(),.008,.014)
    mur(m,-5.853,-4.17,68.41,68.899,face)
    mur(m,-5.853,-5.057,68.899,69.598,face)
    mur(m,-4.403,-4.17,68.899,69.598,face)
    baie_basse(c,v,f,-4.73,.327,68.899,69.598,3,.045)
    mur(m,-5.853,-4.17,69.598,74.89,face)
    mur(m,4.141,4.977,68.41,74.89,face)
    mur(m,-5.853,4.977,74.89,75.547,face)
    # Mur de fond, invisible dans les jours.
    m.bloc(-5.85,4.971,68.35,75.689,-1.92,-.702,'mortier')
def sommitale(m,consoles,g):
    mur(m,-5.85,4.975,75.546,76.555,-.237,.23,.434,1.42)
    for a,b in ((-5.85,-4.916),(4.043,4.975)):
        mur(m,a,b,75.508,76.565,.081,.312)
    for a,b in coupe(-5.873,4.996,.651):
        m.bloc(a-.007,b+.007,76.513,76.672,-.481,.122,rive(),.019,.009)
    for a,b in coupe(-5.85,4.985,.59):
        m.bloc(a,b,76.284,76.544,-.34,.085,ton(),.008,.009)
    for a,b in coupe(-5.85,4.985,.52):
        m.bloc(a,b,75.485,75.617,-.353,.089,rive(),.015,.014)
    for i,x in enumerate(np.linspace(-4.951,4.075,17)):
        for z,Z,r,d,D in [(75.61,75.771,.073,.001,.065),(75.77,75.9,.087,.071,.151),(75.899,76.07,.115,.156,.183),(76.062,76.136,.14,.121,.189),(76.134,76.301,.141,.166,.115)]:
            consoles.bloc(x-r,x+r,z,Z,-.281,lambda u,h:d+(D-d)*(h-z)/(Z-z),rive(),.011,.014)
    for i,x in enumerate((-2.64,1.57)):
        g.bloc(x-.141,x+.141,75.42,75.59,-.25,.547,ton(),.028,.019)
        for side in (-1,1):
            g.bloc(x+side*.133-.042,x+side*.133+.042,75.51,75.673,-.067,.567,rive(),.019,.017)
        g.bloc(x-.09,x+.09,75.589,75.599,-.04,.551,'bas')
        g.bloc(x-.112,x+.112,75.19,75.439,-.23,lambda u,z:.092+1.47*(z-75.19),rive(),.016,.008)
        for dx in (-1,1):
            g.tube((x+dx*.03,75.31,.268),(x+dx*.121,75.45,.497),.052,rive())

    # Rejet en biais à l'angle du mur nord.
    for k in (-1,1):
        g.tube((4.861+k*.059,75.589,-.214-k*.074),(5.312+k*.059,75.422,.187-k*.074),.061,rive(),8)
    g.tube((4.871,75.556,-.214),(5.316,75.389,.187),.079,'ter4',8)
