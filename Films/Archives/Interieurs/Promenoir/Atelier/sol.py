from taille import *
from math import atan
import facades
U=17.965
D=21.82
Y=-1.528
def sol(c,m):
    t=Taille()
    def tranche(a,b,y0,y1):
        t.pose(a,b,y0,y1,-.243,-.013,'fond')
        n=max(1,round((y1-y0)/.553))
        for k in range(n):
            y=y0+k*(y1-y0)/n;v=y0+(k+1)*(y1-y0)/n
            x=a
            while x<b-.001:
                r=x+alea.uniform(.68,1.15)
                if x==a and k%2:r=x+.438
                if b-r<.31:r=b
                t.pose(x+.0035,r-.0035,y+.0035,v-.0035,-.081,alea.uniform(-.0023,.0018),'sol'+str(alea.randrange(5)))
                x=r
    tranche(-3.535,30.1,Y,3.51)
    tranche(-3.535,U,-3.29,Y)
    tranche(D,30.1,-2.829,Y)
    for w in facades.NICHE:tranche(-w.x-w.r,-w.x+w.r,-5.02,-3.29)
    t.fin(c,m,'Calepinage • dalles de granit et joints',.0046)
    t=Taille()
    for w in facades.PASSAGES:
        t.pose(w.x-w.r,w.x+w.r,3.44,4.12,-.23,.004,'sol2')
    t.fin(c,m,'Seuils du mur nord',.004)

def escalier(c,m):
    t=Taille();width=1.274
    fond=-2.518
    # Descente de l'Aquilon, trémie découpée dans le pavement.
    for i in range(14):
        a=U+i*(D-U)/14;b=U+(i+1)*(D-U)/14
        z=fond+i*(-fond/14)
        t.pose(a-.013,b,Y-width-.08,Y+.06,fond-.43,z-.089,'bloc2')
        t.pose(a-.004,b+.017,Y-width-.08,Y+.065,z-.093,z,alea.choice(['bloc1','sol3','sol0','sol1']))
    t.pose(U-2.35,U+.1,Y-width-.485,Y+.1,fond-.23,fond-.009,'sol3')
    t.pose(U-2.39,U+.12,Y-width-.5,Y+.25,-.338,-.156,'bloc3')
    t.pose(U-2.427,U-2.301,Y-width-.48,Y+.29,fond-.12,-.24,'joint')
    for j in range(8):
        for k in range(4):
            u=Y-width-.4+k*.5-(j%2)*.156;z=fond+.29*j
            t.pose(U-2.38,U-2.263,u+.006,u+.495,z+.008,z+.282,bloc())
    t.fin(c,m,'Quatorze marches et palier de la descente',.007)
    t=Taille()
    facades.parement(t,U-2.32,D,fond-.07,-.027,Y,.375,petit=False)
    facades.parement(t,U-2.32,D,fond-.07,-.028,Y-width-.436,.425,petit=False)
    t.pose(U-2.36,D,Y-width-.38,Y-width-.021,-.035,.019,'pierre')
    t.pose(U-.05,U+.042,Y-width-.21,Y+.03,-.278,-.066,'bloc3')
    for k in range(12):
        l=Y-1.29+k*1.29/12;r=l+1.29/12
        t.volume([[(x,v,z) for x,z in [(U-.335,-.386+.086*sin((v-Y+1.29)/1.29*pi)),(U+.08,-.386+.086*sin((v-Y+1.29)/1.29*pi)),(U+.08,-.104),(U-.335,-.104)]] for v in (l,r)],'bloc3')
    # Assises de retour sur la joue sud, en regard des marches.
    for j in range(9):
        for k in range(9):
            x=U-2.28+k*.739+(j%2)*.23
            t.pose(x+.009,min(x+.738,D),Y-width-.074,Y-width+.007,fond+j*.28+.007,fond+(j+1)*.28-.007,bloc())
    t.fin(c,m,'Joues de pierre et voussure de la grille')
    f=Taille()
    for k in range(7):
        y=Y-k*width/6
        f.pose(U-.071,U-.038,y-.016,y+.016,fond,-.344+.085*sin(pi*k/6),'fer')
    for k in range(6):
        z=fond+.048+k*.393
        f.pose(U-.083,U-.042,Y-width-.02,Y+.027,z,z+.026,'fer')
    # Garde-corps à barres fines, bagues et contrefiches.
    a=U-.108;b=D+.015;y=Y+.074;z=1.017
    for k in range(5):
        x=a+k*(b-a)/4
        f.profil(V((x,y,0)),[(-.076,.018),(.017,.028),(.059,.023),(.19,.016),(.21,.021),(.243,.021),(.253,.017),(.894,.017),(.918,.023),(.944,.021),(.966,.016),(1.019,.016)],'fer',12)
        if k in (0,2,4):f.axe((x,y,.612),(x,y+.175,.015),.014,'fer')
    for u in (y-.69,y-1.405):
        f.axe((a,u,-.04),(a,u,z),.016,'fer')
    for i in range(4):
        h=.24+i*(z-.24)/3;r=.021 if i==3 else .009
        f.pose(a-r,b+r,y-r,y+r,h-r,h+r,'fer')
        f.pose(a-r,a+r,y-1.445,y+r,h-r,h+r,'fer')
        for k in range(5):
            x=a+k*(b-a)/4
            f.profil(V((x,y,0)),[(h-.029,.019),(h-.018,.026),(h+.013,.026),(h+.032,.021)],'rouille',12)
    f.fin(c,m,'Aquilon • grille et garde-corps en fer',.0015)

def mobilier(c,m):
    for i,(x,l) in enumerate([(3.121,1.828),(8.49,2.296),(12.661,1.612),(24.892,2.34)]):
        t=Taille()
        for k in range(3):
            y=2.68+.137*k
            t.pose(-l/2,l/2,y,y+.13,.425,.477,'bois')
        for k in (0,1):
            z=.639+.154*k
            t.pose(-l/2,l/2,3.04,3.079,z,z+.147,'bois')
        t.pose(-l*.42,l*.42,2.858,2.913,.244,.335,'bois')
        for s in (-1,1):
            u=l*.41*s
            for y,h in [(2.708,.431),(3.075,.947)]:
                t.pose(u-.036,u+.036,y,y+.059,-.007,h,'fer')
            t.pose(u-.04,u+.04,2.625,3.171,.005,.052,'fer')
            t.pose(u-.04,u+.04,2.667,3.116,.352,.431,'bois')
            for z in (.707,.864):t.axe((u,3.032,z),(u,3.065,z),.012,'fer')
        o=t.fin(c,m,f'Banc de chêne • {i+1}',.0045);o.location.x=x
    t=Taille()
    for w in facades.NICHE:
        x=-w.x;y=S+.19
        for s in (-1,1):
            t.profil(V((x+s*1.337,y,0)),[(0,.142),(.017,.142),(.037,.099),(.049,.021),(.834,.015),(.849,.036),(.872,.034),(.891,.005)],'fer',16)
        def p(i):
            u=(i-18)/18
            return (x+u*1.337,y,.84-.375*(1-u*u))
        for j in range(36):t.axe(p(j),p(j+1),.009,'fer',7)
    t.fin(c,m,'Trois cordons • retraits du sud')
