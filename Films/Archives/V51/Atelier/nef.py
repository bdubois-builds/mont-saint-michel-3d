"""Nef • parement méridional, du glacis des petites couvertures à la corniche."""
from blocs import *

# Centres dans le repère du toit, mesurés sur les verres et conservés tels quels.
CENTRES=(-25.83542746,-20.11060976,-14.38579205,-8.66097435)
TRUMEAUX=(-28.34,-22.973,-17.249,-11.523,-6.05)
def profondeur(x,z=0):return 6.042-.0415*(x+14.0)
def vitre(x,z=0):return 5.66781-.00798043*(x-CENTRES[0])
def rive_basse(x,z=0):return 10.55-.04*(x+14.0)
def enduit(x,z=0):return profondeur(x)-.026
def revers(x,z=0):return vitre(x)+.041

def bas_vitre(x,z=0):return 10.189-.00798043*(x+8.6238)
def bas_profil(x,z=0):return 10.56-.039*(x+14.0)+.016*max(0,x+11.)
def jour(mur,baies,plomb,centre,a,b,bas_cote=False):
    mur_nu,verre=(bas_profil,bas_vitre) if bas_cote else (profondeur,vitre)
    mort=decal(mur_nu,-.011)
    fond=decal(verre,.002)
    sommet=88.62 if bas_cote else 96.32
    # Seuil et naissance proviennent du vitrage de la nef, construit en V19.
    s,h=91.47,94.871
    r=.735;ext=1.035
    if bas_cote:s,h,r,ext=81.8,85.393,.865,1.166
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
    baies.anneaux([[(u,s-.024,fond(u,s)-.022),(u,s-.062,tablette(u,s)),(u,s-.011,tablette(u,s)),(u,s+.054,fond(u,s)-.022)][::-1] for u in (g+.004,d-.004)],'ter4')
    baies.bloc(g-.024,d+.024,s-.167,s-.089,mur_nu,decal(tablette,.022),ton(),.009)
    for i in range(12):
        l=s+(h-s)*i/12;u=s+(h-s)*(i+1)/12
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
    lits=12 if bas_cote else 6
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


def collateral(mur,pile,plomb):
    # À l'est des deux baies déjà appareillées, entre le dernier refend et la tourelle.
    a,b=-12.435,-6.55
    jour(mur,mur,plomb,-8.6238,a,b,True)
    bas=79.98
    mur.bloc(a,b,bas,81.572,decal(bas_vitre,.016),decal(bas_profil,-.013),'mortier')
    for i in range(6):
        mur.rang(a,b,bas+i*.265,bas+(i+1)*.265,decal(bas_profil,-.028),bas_profil,.53)
    for c in (-20.07344,-14.34862):
        losanges(plomb,c,81.80,85.393,.864,bas_vitre)
    c=-11.188
    pile.bloc(c-.491,c+.491,79.99,86.491,decal(bas_profil,-.065),11.56,'mortier')
    for i in range(22):
        l=79.99+.295*i
        pile.moellon(c-.508,c+.508,l,l+.295,decal(bas_profil,-.07),11.579,ton(),.004)
    pile.bloc(c-.556,c+.556,86.467,86.645,decal(bas_profil,-.08),11.627,'rive2',.012,.012)
    pile.bloc(c-.46,c+.46,86.611,88.599,decal(bas_profil,-.04),10.768,'mortier')
    for j in range(7):
        l=86.61+j*.284
        pile.moellon(c-.485,c+.485,l,l+.284,decal(bas_profil,-.058),10.792)
    def glacis(x,z):return (11.632-1.131*(z-86.64))
    for j in range(3):
        pile.moellon(c-.546,c+.546,86.637+j*.241,86.637+(j+1)*.241,10.69,glacis,rive(),.0035)
    # Crochets des fers en retour, relevés sur les clichés du portail.
    for c in (-23.65,-19.13,-13.04):
        d=bas_profil(c)+.02
        for a,b in [((c,86.58,d-.21),(c,86.58,d+.115)),((c,86.58,d+.115),(c,86.69,d+.138)),((c-.105,86.56,d-.018),(c+.105,86.56,d-.018))]:
            plomb.tube(a,b,.021,'fer')

