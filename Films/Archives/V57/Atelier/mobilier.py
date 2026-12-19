"""Mobilier et plantations de la maison 022. Placement indicatif d’après le relevé de 2022."""
from maison22 import *
def mobilier(lots):
    tables=Lot();plantes=Lot()
    def disque(o,x,y,z,Z,r,R,m):
        o.anneaux([[(x+t*cos(j*pi/12),y+t*sin(j*pi/12),k)for j in range(24)]for k,t in [(z,r),(Z,R)]],m)
    def table(x,y,z):
        disque(tables,x,y,z,z+.039,.174,.185,'fer')
        tables.tube((x,y,z),(x,y,z+.671),.037,'bac',12)
        disque(tables,x,y,z+.626,z+.674,.115,.284,'bac')
        disque(tables,x,y,z+.674,z+.704,.35,.35,'lin')
        disque(tables,x,y,z+.696,z+.718,.346,.331,'ivoire')
    def siege(x,y,z,a,longue=False):
        o=Lot();k=1.081 if longue else .225
        f=.314 if longue else .412
        for s in (-.222,.222):
            for j in [-.178,k-.03]:
                o.tube((s,j,z+.005),(s,j+.061,z+f),.016,'bac')
                o.tube((s,j-.029,z+.015),(s,j+.023,z+.015),.019,'fer')
            o.tube((s,-.226,z+f),(s,k+.016,z+f),.023,'planches')
            o.tube((s,-.223,z+f),(s,-.489,z+f+.537),.023,'planches')
            if not longue:
                o.tube((s,-.343,z+f+.253),(s,.141,z+f+.253),.023,'planches')
                o.tube((s,.132,z+f+.253),(s,.121,z+f),.016,'bac')
        o.bloc(-.218,.218,-.235,k,z+f,z+f+.037,'lin' if longue else 'planches',.009)
        for i in range(8):
            u=-.215+i*.054
            o.bloc(u,u+.048,-.226,-.198,z+f+.028,z+f+.58,'lin'if longue else'planches',.005)
        # Inclinaison du dossier autour de la charnière.
        v=np.array(o.v)
        j=(v[:,2]>z+f+.048)&(abs(v[:,0])<.22)&(v[:,1]>-.233)&(v[:,1]<-.18)
        v[j,1]-=.46*(v[j,2]-z-f)
        o.v=list(v)
        def P(q):
            u,h,k=q.T
            return horizontal(np.c_[x+cos(a)*u-sin(a)*h,y+sin(a)*u+cos(a)*h,k])
        lots.ajouter('Maison 022 • Fauteuils et bains de soleil',o,P)
    def pot(x,y,z,r):
        disque(plantes,x,y,z,z+r*1.4,r*.762,r,'faitiere')
        disque(plantes,x,y,z+r*1.379,z+r*1.61,r*1.09,r*1.083,'faitiere')
        disque(plantes,x,y,z+r*1.601,z+r*1.625,r*.903,r*.906,'joint')
        for i in range(14):
            a=i*2.4
            q=R.uniform(.54,1.49)*r
            p=np.array([x+cos(a)*q,y+sin(a)*q,z+r*R.uniform(2.34,3.61)])
            plantes.tube((x,y,z+1.43*r),p,r*.041,'ecorce',5)
            for j in range(10):
                phi=a+j*2.4
                m=p+np.array([R.uniform(-.53,.53),R.uniform(-.48,.48),R.uniform(-.72,.413)])*r
                f=np.r_[cos(phi),sin(phi),R.uniform(-.44,.59)]*.32*r
                t=np.r_[-sin(phi),cos(phi),R.uniform(-.42,.44)]*.146*r
                p0=[m-f,m-t,m+f,m+t]
                plantes.anneaux([p0,p0+np.array([0.,0.,.0022])],R.choice(['feu1','feu2','feu3','feu4']))
    table(1.315,1.313,39.49);table(6.224,1.342,39.49)
    for x,y,t in [(.71,1.215,-1.22),(1.839,1.659,2.056),(5.597,1.591,-2.17),(6.821,1.394,1.35),(7.768,.889,.749),(3.487,.684,.045)]:
        siege(x,y,39.49,t)
    for x in (1.517,2.254,5.764,6.539):siege(x,3.641,36.151,-.059 if x<4 else .073,True)
    for x,y,z,r in [(3.84,1.3,39.49,.202),(4.761,1.,39.49,.194),(.756,4.82,36.15,.233),(3.901,4.828,36.15,.286),(4.892,2.79,36.15,.2),(8.031,3.248,36.15,.208)]:pot(x,y,z,r)
    table(7.442,4.29,36.153)
    lots.ajouter('Maison 022 • Guéridons',tables,horizontal)
    lots.ajouter('Maison 022 • Terre cuite et feuillages',plantes,horizontal)

