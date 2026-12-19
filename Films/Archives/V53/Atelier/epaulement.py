"""Parement de la coursière. Les épaulements sont ajustés à la coupe du relevé."""
from nef import *

def appareil(m,a,b,z,Z,arriere,avant,n):
    mort=decal(avant,-.016)
    m.bloc(a,b,z,Z,arriere,mort,'mortier')
    for i in range(n):
        m.rang(a,b,z+i*(Z-z)/n,z+(i+1)*(Z-z)/n,decal(mort,-.019),avant,.527)
def reprise(p,a,b,d,z,Z,h,retrait):
    """Contrefort dont le fruit et le glacis sont pris sur les deux niveaux du relevé."""
    base=decal(nu,-.016)
    def regler(x,y):
        return d+.023*(x-(a+b)/2)-retrait*max(0,y-h)/(Z-h)
    p.bloc(a,b,z,h,base,decal(regler,-.027),'mortier')
    n=round((h-z)/.269)
    for j in range(n):
        l=z+(h-z)*j/n;u=z+(h-z)*(j+1)/n
        y=regler if j>=3 else decal(regler,.033)
        # Pierres d'angle traversantes, harpage variable.
        for x,X in coupe(a,b,.526):
            p.moellon(x,X,l,u,base,y,ton() if j%6 else rive(),.005)
    p.bloc(a,b,h,Z,base,decal(regler,-.022),'mortier')
    for i in range(3):
        for x,X in coupe(a-.014,b+.014,.54):
            p.moellon(x,X,h+(Z-h)*i/3,h+(Z-h)*(i+1)/3,base,decal(regler,.023),rive(),.004)
    appareil(p,a+.031,b-.031,Z,93.126,base,d-retrait-.01,max(1,round((93.126-Z)/.255)))
    p.rang(a-.038,b+.038,93.112,93.253,base,d-retrait+.084,.627,rive,.003)
    p.bloc(a-.041,b+.041,93.252,93.31,base,d-retrait+.091,ton(),.009,.005)

def flanc(p,b,v,r,a,f):
    # La partie en travers de la galerie remplace les anciens fonds de baie.
    A,B=9.225,17.709
    arriere=decal(nu,-.409)
    for aa,bb in ((A,12.434),(12.434,12.649),(12.649,B)):
        appareil(p,aa,bb,84.263,87.758,arriere,nu,13)
        appareil(p,aa,bb,90.214,93.073,arriere,nu,11)
    appareil(p,A,12.421,87.758,90.214,arriere,nu,10)
    jour(p,b,v,15.855,12.421,B,True)
    # Prolongement intérieur au droit de la culée du pignon.
    appareil(p,B,19.135,87.404,91.46,arriere,nu,15)
    # Le jour unique est celui dont le cintre apparaît dans le relevé.
    c,s,h,e=15.855,87.994,88.856,.451
    arc=[(c+e*cos(t),h+e*sin(t)) for t in np.linspace(0,pi,25)]
    v.panneau([(c-e,s-.007),(c+e,s-.007)]+arc,decal(tableau,-.022),tableau,'verre')
    for j in (-1,1):
        v.bloc(c+j*e-.019,c+j*e+.019,s,h,decal(tableau,-.025),decal(tableau,.046),'fer',.002)
    for t,u in zip(arc,arc[1:]):
        v.tube((*t,tableau(*t)+.012),(*u,tableau(*u)+.012),.017,'fer')
    # Le support du comble se referme sur l'angle de la coursière.
    corniche(p,f,9.35,17.694,93.041,nu,6.544)
    reprise(r,12.655,14.887,7.824,84.328,92.154,90.918,.263)
    reprise(r,16.592,17.685,7.853,84.369,92.051,90.937,.319)
    # Amorces de contrefort, en retrait sous le collatéral.
    for c,d,z,Z in [(9.719,7.43,84.3,88.41),(12.557,7.354,84.31,90.956),(14.955,7.229,84.43,91.126)]:
        appareil(r,c-.158,c+.158,z,Z,6.804,d,round((Z-z)/.291))
        r.bloc(c-.167,c+.167,Z-.003,Z+.246,6.832,lambda y,h:d+.015-(h-Z)*1.25,ton(),.007)
    r.rang(9.351,12.678,87.723,87.957,6.767,6.983,.696,rive,.003)
    # Petit retour entre les couvertures haute et basse.
    def cote(y,z):return 6.844+.012*(y-5.217)
    appareil(a,5.22,9.393,89.01,96.274,6.209,cote,27)
    corniche(a,f,5.406,9.342,96.258,cote,6.443)
    # Arête libre à la retombée du comble haut et solin du rampant.
    appareil(a,9.371,9.543,92.93,96.313,6.043,6.978,12)
    a.rang(9.328,9.584,96.315,96.448,6.014,7.074,.37,rive,.003)
    for y,Y in coupe(5.929,9.396,.565):
        def l(k):return 91.298-.6974*(k-6.016)
        a.panneau([(y,l(y)-.04),(Y,l(Y)-.04),(Y,l(Y)+.17),(y,l(y)+.17)],6.817,6.963,'solin',.003)
        a.panneau([(y,l(y)+.032),(Y,l(Y)+.032),(Y,l(Y)+.049),(y,l(y)+.049)],6.836,7.099,'solin')


def tympan(m,r):
    """Découper les lits et les solins suivant les deux pentes, dont les faîtages sont décalés."""
    for a,b in zip((-6.09,-1.06,-.49),(-1.06,-.49,4.13)):
        def h(x):return 93.46+5.38*min((x+6.112)/5.052,(4.153-x)/5.213)
        def H(x):return 96.66+5.17*min((x+6.122)/5.632,(5.223-x)/5.713)
        def morceau(x,X,g,f,v,w,k):
            r.panneau([(x,g(x)),(X,g(X)),(X,f(X)),(x,f(x))],v,w,k,.003)
        morceau(a,b,lambda x:h(x)-.056,lambda x:H(x)+.162,9.421,9.829,'mortier')
        def coupe_lit(l,g):
            out=[]
            for p,q in zip(l,l[1:]+l[:1]):
                u,v=g(*p),g(*q)
                if u>=0:out.append(p)
                if (u>=0)!=(v>=0):
                    t=u/(u-v)
                    out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
            return out
        for z in np.arange(93.361,102.02,.248):
            for x,X in coupe(a,b,.542):
                x+=.0045;X-=.0045
                q=[(x,z),(X,z),(X,z+.237),(x,z+.237)]
                q=coupe_lit(q,lambda l,k:k-h(l)-.102)
                q=coupe_lit(q,lambda l,k:H(l)+.13-k)
                if len(q)<3:continue
                if min(math.dist(p,u)for p,u in zip(q,q[1:]+q[:1]))<.007:continue
                m.panneau(q,9.812,R.uniform(9.841,9.852),ton(),.003,.005)
        for x,X in coupe(a,b,.487):
            morceau(x,X,lambda l:h(l)-.013,lambda l:h(l)+.19,9.787,9.867,'solin')
            morceau(x,X,lambda l:h(l)+.018,lambda l:h(l)+.046,9.836,10.01,'solin')
            morceau(x+.003,X-.003,lambda l:H(l)+.107,lambda l:H(l)+.297,9.421,9.904,rive())
    # Terminaison de la balustrade contre le pignon intermédiaire.
    for i in range(4):
        z=96.442+i*.222
        m.moellon(-6.892,-6.33,z,z+.222,9.334,9.553,ton(),.003)
    m.bloc(-6.926,-6.34,97.321,97.466,9.283,9.59,rive(),.007,.006)
    # Chaîne de la croisée. L'épaisseur diminue avec le fruit de l'arc triomphal.
    for i in range(9):
        z=96.48+.279*i
        x=-6.726+.043*max(0,i-3)
        e=5.702-.028*max(0,i-3)
        m.bloc(x,-5.617,z,z+.279,5.147,e-.015,'mortier')
        for a,b in coupe(x-.012,-5.605,.506):
            m.moellon(a,b,z,z+.279,5.109,e,ton(),.0043)
    m.bloc(-6.597,-5.676,98.956,99.086,5.118,5.593,rive(),.007)
