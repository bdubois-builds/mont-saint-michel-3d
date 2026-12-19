"""Calepinage du mur gouttereau nord. Les quatre vitrages d'origine restent en place."""
from blocs import *
CENTRES=(-25.921198,-20.196379,-14.47156,-8.746744)
TRUMEAUX=(-28.388,-23.0588,-17.3340,-11.6091,-6.773)
def vitre(x,z=0):return 5.079854+.00798043*(x-CENTRES[0])
def profondeur(x,z=0):return vitre(x)+.226
def enduit(x,z=0):return profondeur(x)-.026
def jour(mur,baies,plomb,centre,a,b,ouest=False):
    mur_nu,verre=(nu,tableau) if ouest else (profondeur,vitre)
    mort=decal(mur_nu,-.014)
    fond=decal(verre,-.078 if ouest else .084)
    sommet=90.214 if ouest else 96.285
    s,h,r,ext=(87.994,88.856,.448,.674) if ouest else (91.47,94.871,.735,1.035)
    g,d=centre-ext,centre+ext
    face=decal(mur_nu,.016)
    # Les lits de mortier comblent les interstices derrière les claveaux.
    for x,X in [(a,centre-r),(centre+r,b)]:
        mur.bloc(x,X,s,h,fond,mort,'mortier')
    h0=s-.236
    for u,v in ((a,centre-r),(centre+r,b)):mur.bloc(u,v,h0,s-.001,fond,mort,'mortier')
    mur.rang(a,g,h0+.022,s,decal(mort,-.018),mur_nu)
    mur.rang(d,b,h0+.022,s,decal(mort,-.018),mur_nu)
    # Appui en pente, débord et larmier.
    def tablette(x,z):return mur_nu(x)+.126-.17*(z-s+.18)
    baies.bloc(g,d,h0+.024,s,fond,tablette,rive(),.009,.007)
    # Appui à pente sortante continu, y compris au contact du verre.
    baies.anneaux([[(u,s-.024,verre(u,s)-.016),(u,s-.062,tablette(u,s)),(u,s-.011,tablette(u,s)),(u,s+.054,verre(u,s)-.016)][::-1] for u in (g+.004,d-.004)],'ter4')
    baies.bloc(g-.024,d+.024,s-.167,s-.089,mur_nu,decal(tablette,.022),ton(),.009)
    for i in range(4 if ouest else 12):
        l=s+(h-s)*i/(4 if ouest else 12);u=s+(h-s)*(i+1)/(4 if ouest else 12)
        retour=.134 if i%3==1 else (.059 if i%3==2 else 0)
        for x,X in [(a,g-retour),(d+retour,b)]:
            mur.rang(x,X,l,u,decal(mort,-.012),mur_nu,.57)
        for x,X in [(g-retour,centre-r),(centre+r,d+retour)]:
            baies.moellon(x,X,l,u,fond,face,ton(),.0048)
    # Claveaux et maçonnerie de chaque côté de la tête de fenêtre.
    def arc(t,q):return (centre+q*cos(t),h+q*sin(t))
    n=17
    for j in range(n):
        t=j*pi/n;u=t+pi/n
        baies.panneau([arc(t,r),arc(t,ext+.004),arc(u,ext+.004),arc(u,r)],fond,mort,'mortier')
        q=decal(face,R.uniform(.005,.016)if j==8 else R.uniform(-.006,.002))
        baies.panneau([arc(t+.004,r),arc(t+.004,ext-.003),arc(u-.004,ext-.003),arc(u-.004,r)],fond,q,ton(),.0041,.0048)
    # Les coins sont taillés suivant l'extrados et le lit d'assise.
    lits=6
    for j in range(lits):
        z=h+j*(sommet-h)/lits;Z=h+(j+1)*(sommet-h)/lits
        for signe,bord in [(-1,a),(1,b)]:
            def pos(f):return centre+signe*sqrt(max(0,ext*ext-(f-h)**2))
            if z>=h+ext:
                mur.bloc(min(centre,bord),max(centre,bord),z,Z,fond,mort,'mortier')
                mur.rang(min(centre,bord),max(centre,bord),z,Z,decal(mort,-.015),mur_nu)
                continue
            arret=pos(z)+signe*R.uniform(.28,.45)
            if signe*(bord-arret)<.18:arret=bord
            for marge,bas,haut,m in [(0,fond,mort,'mortier'),(.005,decal(mort,-.019),mur_nu,ton())]:
                y1,y2=z+marge,Z-marge
                hmax=min(y2,h+ext)
                xs=[(pos(f)+signe*marge,f) for f in np.linspace(y1,hmax,9)]
                if hmax<y2: xs.append((centre+signe*marge,y2))
                mur.panneau(xs+[(arret-signe*marge,y2),(arret-signe*marge,y1)],bas,haut,m)
            x,X=sorted([bord,arret])
            if X-x>.01:
                mur.bloc(x,X,z,Z,fond,mort,'mortier')
                mur.rang(x,X,z,Z,decal(mort,-.014),mur_nu,.56)
    # Le verre et ses barres intérieures sont ceux de l'église. Ajouter seulement les cames
    # en losange et les fers horizontaux aperçus sur les photographies de la face sud.
    losanges(plomb,centre,s,h,r,verre)

def losanges(plomb,c,s,h,r,prof):
    def point(x,z,offset):return (x+c,z,prof(c+x,z)+offset)
    Rr=r-.009
    for signe in (-1,1):
        for k in range(-5,34):
            # z = signe*x + b, coupé par les jambages et l'arc de tête.
            b=s+.178*k
            def contient(x):return abs(x)<=Rr+.00001 and s<=signe*x+b<=h+sqrt(max(0,Rr**2-x*x))+.0001
            cand=[-Rr,Rr,(s-b)*signe]
            delta=2*Rr**2-(b-h)**2
            if delta>0:
                cand.extend((-(b-h)*signe+i*sqrt(delta))/2 for i in (-1,1))
            res=[x for x in cand if abs(x)<=Rr+.00001 and contient(x)]
            if len(res)<2 or max(res)-min(res)<.023:continue
            p,q=[point(x,signe*x+b,.019+.003*signe)for x in (min(res),max(res))]
            plomb.tube(p,q,.0046,'came',4)
    for z in np.linspace(s,h,5)[1:]:
        plomb.bloc(c-r,c+r,z-.013,z+.013,decal(prof,.017),decal(prof,.049),'fer',.002)
    plomb.bloc(c-.014,c+.014,s,h+r,decal(prof,.016),decal(prof,.048),'fer',.002)

def haut(mur,baies,piles,plomb):
    for j,c in enumerate(CENTRES):jour(mur,baies,plomb,c,TRUMEAUX[j],TRUMEAUX[j+1])
    for j,c in enumerate(TRUMEAUX[:-1]):
        # Les refends ne se prolongent pas au-dessus des modillons.
        w=.34 if j else .407
        d=.178 if j else .221
        piles.bloc(c-w,c+w,91.255,96.14,enduit,decal(profondeur,d-.038),'mortier')
        for i in range(17):
            z=91.28+i*.281
            nu=decal(profondeur,d+(.046 if not i else 0))
            piles.moellon(c-w-.009,c+w+.009,z,z+.281,decal(enduit,.012),nu,rive() if i in(1,14)else ton(),.0049)
        piles.bloc(c-w-.012,c+w+.012,96.057,96.215,profondeur,decal(profondeur,d+.025),ton(),.007,.003)


def nu(y,z=0):return 6.846+.004*(y-11) if y<12.45 else 6.949+.016*(y-12)
def tableau(y,z=0):return nu(y)-.331
def corniche(p,f,a,b,z,nu,arriere):
    # Larmier en trois lits. Chaque passage reçoit une console à deux ressauts.
    p.bloc(a,b,z+.005,z+.145,arriere,decal(nu,.199),'mortier')
    for i,(h,H,s) in enumerate([(-.018,.032,.116),(.032,.154,.224),(.154,.197,.24)]):
        f.rang(a,b,z+h,z+H,decal(nu,-.06),decal(nu,s),.744,rive,.0034)
    for x in np.linspace(a+.22,b-.22,int((b-a)/.485)):
        for w,d,h,H in [(.078,.11,-.216,-.115),(.097,.14,-.115,-.051),(.116,.175,-.051,-.014)]:
            f.bloc(x-w,x+w,z+h,z+H,decal(nu,-.018),decal(nu,d),ton(),.004,.002)
def retombee(p,f):
    corniche(p,f,-28.38,-6.787,96.259,profondeur,3.825)
    # Bandes de plomb entre les appuis et le comble du bas-côté.
    for x,X in coupe(-28.408,-6.74,1.04):
        p.bloc(x,X,91.015,91.374,decal(profondeur,-.061),decal(profondeur,.026),'solin',.003)
        p.bloc(x,X,91.296,91.314,decal(profondeur,-.017),decal(profondeur,.102),'solin',.003)
