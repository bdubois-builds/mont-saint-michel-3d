"""Absidiole du bras nord. Tête de la chapelle au contact du chevet et de la Merveille."""
from taille import *
from degager import pts
from limites import couper
XC=5.193;YC=13.562
RAY=3.376
def retraits(o,j):
    if j==33:
        assert len(o.data.polygons)==10189
        # L'ancienne tablette portait jusqu'à l'aplomb de la calotte.
        i=np.arange(len(o.data.polygons));k=((i>=5777)&(i<5968))|((i>=9862)&(i<9868))
        x,y,z=local(pts(o)[k]).T
        assert min(x)>4.1 and min(y)>9.22 and min(z)>90.9
        return k
    if o.data.library:
        o['V57 • origine']=o.data.name
        o.data=o.data.copy()
    couper(o,[(0,8.615),(1,10.357)])
    x,y,z=local(pts(o)).T
    return (x<8.615)&(x>4.69)&(y>10.357)&(y<13.612)&(z>89.889)&(z<92.13)
def polaire(a,r):return XC+cos(a)*r,YC+sin(a)*r
def pierre(l,a,b,r,R,z,Z,m,chan=.0,eclat=0.):
    l.panneau([polaire(a,r),polaire(a,R),polaire(b,R),polaire(b,r)],z,Z,m,chan,eclat)
def chapelle(lots):
    ass=Lot();mur=Lot();baie=Lot();toit=Lot();cour=Lot()
    A=-pi*.558;B=pi*.558
    # Le toit touche le nu du transept. Son fruit est établi sur les deux
    # bandes IGN en évitant le pinacle et les retours de la Merveille.
    def niveau(x,y):return 90.562-.789*math.hypot(x-XC,y-YC)
    for j in range(56):
        a,b=np.linspace(A,B,57)[j:j+2]
        pierre(ass,a,b,.095,3.192,78.71,87.849,'mortier')
        pierre(toit,a,b,.078,3.287,decal(niveau,-.134),decal(niveau,-.027),'schiste5')
    for j in range(31):
        r,s=np.linspace(.136,3.309,32)[j:j+2]
        n=max(6,round(pi*s/.195))
        for k in range(n):
            a,b=np.linspace(A,B,n+1)[k:k+2]
            a+=.0014/s;b-=.0014/s
            pierre(toit,a,b,r+.0007,s-.0006,decal(niveau,-.054),decal(niveau,R.uniform(-.005,.002)),R.choice(['schiste1','schiste2','schiste3','schiste5']))
    # Épi conique à embase et jonc.
    def cone(r,z,s,Z,m):
        toit.anneaux([[(*polaire(k*pi/14,R),h)for k in range(28)]for R,h in [(r,z),(s,Z)]],m)
    cone(.372,90.241,.301,90.591,'solin');cone(.304,90.582,.033,91.275,'zinc')
    cone(.047,91.226,.049,91.316,'solin');cone(.068,91.298,.026,91.385,'laiton')
    # Trois baies radiales. Les contours des piédroits sont creusés dans la peau.
    centres=[-.838,.0,.838]
    for k in range(34):
        z,Z=np.linspace(79.522,87.716,35)[k:k+2]
        h=(z+Z)/2-85.557
        e=.672 if 81.736<h+85.557<=85.557 else sqrt(max(0,.672**2-h*h)) if h>0 else 0
        trous=[(a-e/3.364,a+e/3.364) for a in centres] if e>0 else []
        for i,j in hors(A,B,trous):
            for p,q in coupe(i*3.364,j*3.364,.456):
                a=p/3.364;b=q/3.364
                pierre(ass,a,b,3.147,3.309,z,Z,'mortier')
                pierre(mur,a+.0014,b-.0014,3.296,3.345+R.uniform(-.007,.008),z+.005,Z-.005,ton(),.005,.008)
    for a in centres:
        def P(v):
            x,z,d=v.T
            return monde(np.c_[XC+cos(a)*d-sin(a)*x,YC+sin(a)*d+cos(a)*x,z])
        verre=Lot();b=Lot()
        z,Z=81.739,85.557;r=.671
        q=[(-r,z),(r,z)]+[(r*cos(f),Z+r*sin(f)) for f in np.linspace(0,pi,24)]
        verre.panneau(q,3.154,3.218,'vitra1')
        verre.bloc(-.796,.796,z-.153,z+.041,3.134,3.486,'ter6',.013,.017)
        for i in range(17):
            f,g=np.linspace(0,pi,18)[i:i+2]
            q=[(p*cos(u),Z+p*sin(u))for p,u in [(r-.095,f+.006),(r+.205,f+.006),(r+.205,g-.006),(r-.095,g-.006)]]
            b.panneau(q,3.125,3.39,rive(),.008,.008)
        for x in [-r-.205,r-.092]:
            for j in range(14):
                y,Y=np.linspace(z,Z,15)[j:j+2]
                b.bloc(x,x+.297,y+.004,Y-.004,3.102,3.385,rive(),.008,.013)
        for y in np.arange(z+.287,Z+.381,.376):
            t=sqrt(max(0,.62**2-max(0,y-Z)**2))
            verre.bloc(-t,t,y-.014,y+.014,3.22,3.266,'fer')
        for x in np.linspace(-.556,.556,7):
            verre.bloc(x-.013,x+.014,z+.009,Z+sqrt(.627**2-x*x),3.22,3.264,'came')
        lots.ajouter('Absidiole • Claveaux et piédroits',b,P)
        lots.ajouter('Absidiole • Vitrages et fers',verre,P)
    for z,Z,r in [(87.394,87.561,3.415),(87.728,87.912,3.517),(87.915,88.193,3.504),(88.205,88.304,3.559)]:
        for x,y in coupe(3.37*A,3.37*B,.475):pierre(cour,x/3.37+.0014,y/3.37-.0014,3.124,r,z,Z,rive(),.008,.006)
    for a in np.linspace(A+.041,B-.041,27):
        pierre(cour,a-.027,a+.027,3.296,3.486,87.415,87.746,'ter4',.009,.011)
    for name,o in [('Noyau',ass),('Parement courbe',mur),('Modillons et couronne',cour),('Ardoise et épi',toit)]:lots.ajouter('Absidiole • '+name,o,monde)
def corniche(lots):
    mur=Lot();sol=Lot();t=Lot()
    # Aplomb du petit égout déplacé contre le nu de la façade nord-est.
    mur.bloc(4.313,4.68,9.31,19.449,92.672,93.266,'mortier')
    sol.bloc(4.068,4.969,9.265,19.482,93.221,lambda x,y:93.417-(x-4.08)*.087,'zinc',.006)
    for a,b in coupe(9.304,19.435,.482):
        mur.bloc(4.413,4.922,a+.004,b-.004,93.024,93.239,rive(),.008,.008)
        mur.bloc(4.516,4.839,a+.104,b-.103,92.71,93.056,ton(),.009,.007)
        sol.bloc(4.121,4.951,a-.014,a+.014,93.263,lambda x,y:93.436-(x-4.08)*.087,'solin',.003)
    sol.tube((4.954,9.263,93.273),(4.954,19.495,93.273),.077,'solin')
    # Retour continu en quart de cercle contre la terrasse du chevet.
    def bord(a):return polaire(a,3.964)
    def echantillon(p,q):
        a,b=bord(p);x,y=bord(q)
        return [(a,10.27),(x,10.27),(x,y),(a,b)]
    for i in range(24):
        a,b=np.linspace(-1.566,-.09,25)[i:i+2]
        x,y=bord(a);X,Y=bord(b)
        f=lambda t:b+(a-b)*t
        q=echantillon(a,b)
        if min(y,Y)>10.27:
            t.panneau(q,89.87,90.556,'ter4')
            sol.panneau(q,90.534,90.611,'zinc')
        pierre(t,a,b,3.724,3.956,86.556,90.558,'mortier')
        for j in range(14):
            z,Z=np.linspace(86.516,90.586,15)[j:j+2]
            pierre(t,a+.0012,b-.0012,3.692,3.828,z+.004,Z-.004,ton(),.005)
        pierre(t,a+.001,b-.001,3.657,4.037,90.507,90.732,rive(),.006)
    t.bloc(4.561,6.295,9.129,10.391,89.836,90.578,'ter4')
    sol.bloc(4.611,6.306,9.115,10.349,90.562,90.617,'zinc')
    # Contrefort en trois ressauts contre le bras nord. Parement et larmiers
    # ferment la bande sur laquelle le nuage de points masquait la chapelle.
    app=Lot()
    for i,(z,Z,x,y,Y) in enumerate([(79.12,85.24,6.942,16.794,18.295),(85.24,90.062,6.734,16.89,18.231),(90.062,93.32,6.47,16.969,18.147)]):
        app.bloc(4.456,x-.028,y+.02,Y-.02,z,Z,'mortier')
        for j in range(round((Z-z)/.285)):
            a,b=np.linspace(z,Z,round((Z-z)/.285)+1)[j:j+2]
            for c,d in coupe(y,Y,.516):
                app.bloc(x-.103,x,c+.004,d-.004,a+.005,b-.005,ton(),.006,.01)
            for c,d in coupe(4.54,x-.068,.461):
                for t0 in (y-.013,Y-.047):
                    app.bloc(c+.005,d-.005,t0,t0+.062,a+.004,b-.004,ton(),.006,.009)
        for c,d in coupe(4.42,x+.091,.486):
            app.bloc(c+.004,d-.004,y-.064,Y+.066,Z-.15,Z+.009,rive(),.009,.01)
    app.bloc(4.46,6.52,16.921,18.188,93.262,lambda x,y:93.761-(x-4.46)*.195,'ter4',.008)
    for a,b in zip(np.linspace(-1.572,-.08,23)[:-1],np.linspace(-1.572,-.08,23)[1:]):
        pierre(t,a,b,3.234,3.804,79.17,87.511,'ter2')
    lots.ajouter('Absidiole • Contrefort nord',app,monde)
    for n,o in [('Larmier du bras nord',mur),('Plomb et chéneau',sol),('Retour de la terrasse',t)]:lots.ajouter('Absidiole • '+n,o,monde)

