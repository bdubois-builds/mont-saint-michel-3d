"""Pignon oriental de la Merveille, au-dessus du mur de la croix du réfectoire."""
from taille import *
from nef_est import monde_est
SOMMET=94.231
PENTE=1.319
NU=.454
bas=87.581
base_oculus=90.791
haut_oculus=91.627
centre=-.041
rayon=.132
def fer():
    return R.choices(['ter1','ter2','ter3','ter4','ter5','ter6','ter7','ter8'],[2,1,21,27,1,7,7,9])[0]
def arceaux(o,centre,h,r=rayon):
    # Arc en petit appareil avec des claveaux rayonnants et un fond retiré.
    for i in range(9):
        a=i*pi/9+.003;b=(i+1)*pi/9-.003
        def pol(l,t):return (centre+l*cos(t),h+l*sin(t))
        q=[pol(r,a),pol(r,b),pol(r+.226,b),pol(r+.226,a)]
        o.panneau(q,.015,NU+.036,fer(),.006,.003)
    q=[(centre+r,base_oculus),(centre-r,base_oculus)]+[pol(r,pi*(1-k/14))for k in range(15)]
    o.panneau(q,.013,.061,'ombre')
    for x in [centre-r-.177,centre+r]:
        for i in range(4):
            u=(h-base_oculus)/4
            o.bloc(x,x+.177,base_oculus+i*u+.004,base_oculus+(i+1)*u-.004,.019,NU+.028,fer(),.007)
    o.bloc(centre-.38,centre+.38,base_oculus-.13,base_oculus,.022,NU+.072,'ter6',.008,.004)
    for z in [91.048,91.349]:o.tube((centre-r,z,.149),(centre+r,z,.149),.011,'fer')
    o.tube((centre,base_oculus,.123),(centre,h+r,.123),.012,'fer')
def ouvrage(lots):
    m=Lot();bloc=Lot();r=Lot();occ=Lot();rives=Lot()
    arceaux(occ,centre,haut_oculus)
    def lim(h):return (SOMMET-h)/PENTE
    # La maçonnerie porte sur le couronnement horizontal des deux grandes niches.
    # Les deux demi-pans se rejoignent sur l'axe de la charpente.
    t=bas
    for haut in (base_oculus-.124,base_oculus,haut_oculus,haut_oculus+.132,haut_oculus+.351,SOMMET-.07):
        n=max(1,round((haut-t)/.207))
        niv=[t]+[t+(haut-t)*(i+R.uniform(-.111,.111))/n for i in range(1,n)]+[haut]
        for z,Z in zip(niv,niv[1:]):
            d=(z+Z)/2
            h=0
            if base_oculus-.125<d<base_oculus:h=.32
            if base_oculus<d<haut_oculus:h=.289
            if haut_oculus<d<haut_oculus+.134:h=rayon
            if h:
                lignes=[(-lim(z),centre-h,-lim(Z),centre-h),(centre+h,lim(z),centre+h,lim(Z))]
            else:lignes=[(-lim(z),lim(z),-lim(Z),lim(Z))]
            for a,b,c,f in lignes:
                m.panneau([(a,z),(b,z),(f,Z),(c,Z)],.019,NU-.025,'mortier')
                w=max(b-a,f-c)
                def p(u,v):
                    x=a+(b-a)*u
                    # Les lits restent droits, seuls les bouts épousent les rampants.
                    if f-c>.333:
                        t=c+.005 if x<a+.008 else f-.005 if x>b-.008 else min(f-.077,max(c+.077,x))
                    else:t=c+(f-c)*u
                    return (x+(t-x)*v,z+(Z-z)*v)
                for x,y in coupe(0,w,.462):
                    u=(x+.005)/w;v=(y-.005)/w
                    q=[p(u,.024),p(v,.024),p(v,.976),p(u,.976)]
                    bloc.panneau(q,NU-.057,NU+R.uniform(-.009,.006),fer(),.007,.012)
        t=haut
    # Raccord arrière de la nouvelle élévation avec la volige et les deux nappes d’ardoise.
    for s in [-1.,1.]:
        for j in range(19):
            a=j*(SOMMET-bas)/19;b=(j+1)*(SOMMET-bas)/19
            x=(a+.004)/PENTE;y=(b-.004)/PENTE
            q=[(s*x,SOMMET-PENTE*x-.188),(s*y,SOMMET-PENTE*y-.188),
               (s*(y+.021),SOMMET-PENTE*y+.031),(s*(x+.021),SOMMET-PENTE*x+.031)]
            r.panneau(q,-.528,NU+.089,rive(),.01,.008)
        q=[(0.,SOMMET-.161),(s*lim(bas),bas-.151),(s*lim(bas),bas-.813),(0.,SOMMET-.94)]
        rives.panneau(q,-.506,.034,'ter4')
        for a,b in coupe(0,lim(bas),.741):
            q=[(s*a,SOMMET-PENTE*a-.726),(s*b,SOMMET-PENTE*b-.726),
               (s*b,SOMMET-PENTE*b-.538),(s*a,SOMMET-PENTE*a-.538)]
            rives.panneau(q,-.591,-.489,'solin',.009)
    r.bloc(-.12,.12,94.045,94.291,-.532,.546,'ter3',.009,.005)
    # Larmier et couvertine, avec un léger devers vers l'extérieur.
    for i,j in coupe(-5.204,6.25,.672):
        r.bloc(i+.004,j-.004,87.577,87.694,.441,1.353,rive(),.008,.009)
    for nom,lot in [('Blocage du pignon',m),('Granite du mur oriental',bloc),('Jour haut et ferrures',occ),('Chaperon des rampants',r),('Joues et solins du comble',rives)]:lots.ajouter('Réfectoire • '+nom,lot,monde_est)

