"""Local modulaire visible dans l'enclos en 2022 et sur le nuage de 2026.
Le bardage, la rive de toiture et la végétation sont des interprétations du relevé."""
from taille import *
U=np.sqrt(.5)
def pos(q):
    x,y,z=q.T;return np.c_[(x+y-124)*U,(y-124-x)*U,z]
def loge(lots):
    a,b,y,Y=-24.153,-18.157,18.346,22.775
    x0=(a+b)*.5
    base=Lot();dev=Lot();l=Lot();h=Lot()
    base.bloc(a+.06,b-.06,y+.038,Y-.07,13.34,15.789,'bas')
    for z,Z,mat in [(15.779,15.887,'bac'),(15.893,15.965,'ivoire'),(18.445,18.668,'ivoire'),(18.648,18.799,'zinc')]:
        h.bloc(a,b,y,Y,z,Z,mat,.008)
    for x in (a,b-.074):
        for u in (y,Y-.073):h.bloc(x,x+.074,u,u+.073,15.88,18.723,'acier',.008)
    for X in [a+.006,b-.07]:
        for j in range(5):
            e=(Y-y-.139)/5
            l.bloc(X,X+.063,y+.073+j*e,y+.067+(j+1)*e,15.954,18.462,'ivoire',.005)
    for j in range(12):
        u=a+.077+(b-a-.153)/12*j;e=(b-a-.153)/12-.003
        l.bloc(u,u+e,Y-.073,Y-.004,15.96,18.45,'ivoire',.004)
        l.bloc(u,u+e,y+.007,y+.066,15.96,17.031,'ivoire',.004)
        l.bloc(u,u+e,y+.007,y+.066,18.125,18.455,'ivoire',.004)
    for i,j in [(a+.073,x0-2.676),(x0-.713,x0+.713),(x0+2.676,b-.073)]:
        l.bloc(i,j,y+.006,y+.066,17.025,18.135,'ivoire')
    for x in [x0-1.6945,x0+1.6945]:
        dev.bloc(x-.982,x+.982,y+.185,y+.217,17.023,18.128,'ombre')
        for u in (-.982,-.033,.916):
            dev.bloc(x+u,x+u+.066,y-.037,y+.13,17.025,18.125,'blanc',.005)
        for z in [17.013,18.069]:dev.bloc(x-.988,x+.988,y-.052,y+.125,z,z+.067,'blanc',.005)
        for i in [-.92,.032]:dev.bloc(x+i,x+i+.888,y+.054,y+.084,17.056,18.116,'vitra1')
    def toit(u,v):return 18.842+.0093*(v-20.153)
    h.bloc(a-.048,b+.048,y-.185,Y+.05,18.768,toit,'acier',.007)
    for j in range(21):
        x=a-.016+j*(b-a+.044)/20
        h.bloc(x-.016,x+.015,y-.156,Y+.054,decal(toit,-.011),decal(toit,.034),'acier',.005)
    for x in (a-.065,b+.035):
        h.bloc(x,x+.035,y-.181,Y+.063,decal(toit,-.13),decal(toit,.048),'zinc',.006)
    for t in [y-.21,Y+.041]:h.bloc(a-.079,b+.081,t,t+.046,18.582,18.882,'acier',.007)
    h.tube((b-.064,Y+.08,16.087),(b-.064,Y+.08,18.82),.044,'zinc')
    for n,t in [('Maçonnerie de l’assise',base),('Bardage de l’atelier',l),('Doubles châssis',dev),('Ossature et couverture de tôle',h)]:
        lots.ajouter('Enclos • '+n,t,pos)
    feuilles(lots,a,b,y,Y)
def feuilles(lots,a,b,y,Y):
    l=Lot();bouts=Lot()
    for i in range(40):
        haut=R.uniform(.61,2.38)
        if i<20:
            x=R.uniform(a+.11,b-.166);u=y-R.uniform(.136,.402);z=14.87
            if x>a+1.92 and x<b-1.89:haut+=.71
        elif i<32:
            x=a-R.uniform(.278,1.43);u=R.uniform(y+.27,Y-.37);z=14.12
        else:
            x=b+R.uniform(.066,.551);u=R.uniform(y+.316,Y-.46);z=15.95
        t=np.array([x,u,z])
        p=t
        for k in range(16):
            q=t+np.array([.14*sin(7*k/16+i*5.),.091*cos(k/3+i),k*haut/15])
            if k:bouts.tube(p,q,.012-.00055*k,'ecorce',5)
            for j in range(3):
                r=R.uniform(.092,.195);v=R.uniform(0,2*pi)
                u1=r*np.array([sin(v),cos(v),R.uniform(-.62,.67)])
                w=r*np.array([-cos(v),sin(v),.133])*R.uniform(.302,.52)
                poly=np.array([q,q+.416*u1-w,q+u1,q+.416*u1+w])
                f=R.choice(['feu1','feu2','feu3','feu4','feu5'])
                l.anneaux([poly,poly+[0,0,.0018]],f)
            p=q
    lots.ajouter('Enclos • Rameaux des lierres',bouts,pos)
    lots.ajouter('Enclos • Feuillage de la terrasse',l,pos)

