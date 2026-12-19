"""Second module de service, végétation du talus et de la cour des Fanils."""
from atelier_fanils import *
def second(lots):
    a,b,y,Y=-17.337,-10.246,17.768,20.336
    m=Lot();s=Lot();c=Lot()
    m.bloc(a,b,y+.023,Y,12.171,13.141,'mortier')
    m.bloc(a,b,y,Y,13.142,15.921,'ivoire',.014)
    for x in np.linspace(a+.046,b-.037,25):
        m.bloc(x-.018,x+.018,y-.017,y+.031,13.234,15.922,'acier',.005)
    for x in [a,b-.068]:
        for v in [y,Y-.062]:s.bloc(x,x+.068,v,v+.062,13.05,16.119,'acier',.005)
    for v in [y-.05,Y-.031]:
        s.bloc(a-.028,b+.017,v,v+.062,15.896,16.103,'acier',.006)
    def z(x,v):return 16.098+(v-18.67)*.015
    s.bloc(a-.028,b+.026,y-.093,Y+.049,15.952,z,'ivoire',.006)
    for x in np.linspace(a,b,31):
        s.bloc(x-.014,x+.014,y-.103,Y+.054,decal(z,-.012),decal(z,.027),'acier',.005)
    for j,(x,u)in enumerate(coupe(-17.543,-10.045,.409)):
        def Z(x):return 15.742-.201*(x+17.542)
        def h(x,k):return Z(x)+(k/10)*(11.468-Z(x))
        c.panneau([(x,17.525),(u,17.525),(u,17.757),(x,17.757)],10.934,lambda x,v:Z(x)-.118,'mortier')
        c.panneau([(x+.004,17.436),(u-.004,17.436),(u-.004,17.823),(x+.004,17.823)],lambda x,v:Z(x)-.167,lambda x,v:Z(x),rive(),.008,.008)
        for k in range(10):
            def niveau(i,d):return lambda x,v:h(x,i)-.154+d
            c.bloc(x+.005,u-.005,17.468+R.uniform(-.017,.008),17.563,niveau(k+1,.005),niveau(k,-.006),ton(),.006,.01)
    c.bloc(-17.59,-17.294,17.56,18.04,12.132,15.766,'ter6',.016,.013)
    lots.ajouter('Enclos • Annexe de plain-pied',m,pos)
    lots.ajouter('Enclos • Bac nervuré et profils',s,pos)
    lots.ajouter('Enclos • Retour le long de la voie',c,pos)
    arbustes(lots)
def arbustes(lots):
    # Feuilles groupées au bout de rameaux lignifiés. Les houppiers sont écartés des toitures.
    t=Lot();v=Lot()
    def bouquet(p,r,teinte,n=47):
        for i in range(n):
            u=R.uniform(-1.,1.);x=R.uniform(0,2*pi)
            vec=np.array([cos(x)*sqrt(1-u*u),sin(x)*sqrt(1-u*u),u*.7807])
            c=p+vec*r*R.uniform(.5,1.)
            f=R.uniform(0,2*pi);k=R.uniform(.06,.174)
            axe=np.array([cos(f),sin(f),R.uniform(-.41,.64)])*k
            l=np.array([-sin(f),cos(f),R.uniform(-.27,.27)])*k*.36
            q=np.array([c-axe*.62,c-axe*.07-l,c+axe*.74,c-axe*.07+l])
            v.anneaux([q,q+[0,0,.0016]],R.choice(teinte))
    def rameau(p,axe,ray,g,palette):
        q=p+axe
        t.tube(p,q,ray,'ecorce',6)
        if g<2:bouquet(q,.372 if g==0 else .425,palette,27)
        if g==0:return
        for i in range(3):
            a=i*2*pi/3+R.uniform(0,1.44)
            u=np.array([cos(a),sin(a),R.uniform(.204,.759)])
            rameau(p+axe*R.uniform(.68,.998),.52*axe+u*np.linalg.norm(axe)*.414,ray*.607,g-1,palette)
    for j,(x,y,z,s)in enumerate([(-14.46,21.674,13.624,3.27),(-12.749,21.672,13.446,2.94),(-24.744,20.747,13.611,1.907),(-16.87,21.959,15.451,1.863)]):
        palette=['feu2','feu3','feu3','feu4','feu1','feu5'] if j!=2 else ['pourpre','pourpre','bronze','feu1']
        rameau(np.array([x,y,z-.403]),np.array([.212,-.196,s]),.117,4,palette)
    for i in range(39):
        x=R.uniform(-17.783,-10.366)
        z=15.881-.132*(x+17.842)
        q=np.array([x,17.604,z-.633])
        rameau(q,np.array([.107,-.029,R.uniform(.483,1.244)]),.013,2,['feu2','feu4','feu3','feu2','feu1'])
    lots.ajouter('Enclos • Prunus et cépées',t,pos)
    lots.ajouter('Enclos • Houppiers et drapés de lierre',v,pos)

