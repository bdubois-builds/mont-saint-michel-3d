"""Raccord des rampants à la baie du Poulain, sous le Saut-Gaultier."""
from baies import *
C=-18.807
SEUIL=71.349
def haut(x):
    if x<-17.503:
        return 75.031+sqrt(max(0.,3.834**2-(x+21.671)**2))
    j,r,h,w=(-14.746,3.656,75.22,2.333)if x<-11.976 else(-9.226,3.714,75.23,2.316)
    return h+sqrt(max(0.,r*r-(abs(x-j)+r-.066-w)**2))
def facade(pan,pierres,grille):
    F=G
    # Retraits de part et d'autre du premier pilier, conservé du modèle des Arches.
    porte=voute(C,.879,SEUIL,74.246,74.978)
    petites=[(-21.531,73.11,.415,.76),(-21.822,76.308,.342,.774),(-21.824,77.405,.343,.408)]
    fentes=[(-13.537,73.621,.141,74.61,74.796),(-9.837,72.48,.103,73.563,73.676)]
    mur(pan,F,-22.969,-17.47,59.894,79.132,[porte]+[rectangle(*q)for q in petites],-1.73,-.791)
    mur(pan,F,-17.487,-7.302,66.631,79.254,[voute(x,r,b,s,h)for x,b,r,s,h in fentes],-1.426,-.316)
    # Talus mesuré des deux dernières travées. Le nu vertical se forme à 70,5 m.
    def lit(z,v):
        return [F(u,d,z)for u,d in [(-17.466,-1.082),(-7.547,-1.082),(-7.547,v),(-17.466,v)]]
    pan.prisme(lit(65.317,1.362),lit(70.526,-.32),M_MOELLON)
    # Écoinçons derrière chaque voussure. Les clefs, tailloirs et piédroits restent en place.
    for a,b in [(-22.778,-17.497),(-17.497,-11.976),(-11.976,-7.491)]:
        points=[(u,haut(u))for u in np.linspace(a+.0001,b-.0001,73)]+[(b,80.973),(a,80.973)]
        paroi(pan,F,Polygon(points),-.863,.009,M_MOELLON)
    F.bloc(pan,-22.852,-7.392,-1.779,.017,79.142,81.238,M_MOELLON)
    F.chaperon(pierres,-22.88,-7.381,-.407,.104,81.419,.641,.218)
    for x,b,w,h in petites:
        encadrer(pierres,F,x,b,w,h,-.79,.091)
        F.bloc(grille,x-w*.52,x+w*.52,-1.217,-1.148,b-.031,b+h+.028,M_NOIR)
        F.bloc(grille,x-w*.464,x+w*.464,-.975,-.946,b+.014,b+h-.01,VERRE)
        F.bloc(grille,x-.016,x+.016,-.949,-.92,b,b+h,M_FER)
    for x,b,r,s,h in fentes:
        sommier(pierres,F,x,r,b,s,-.326,.101)
        cintre(pierres,F,x,r,s,h-s,-.32,.101,7)
        vitre(grille,F,x,r+.018,b-.011,s,h+.02,-.648,.154)
        F.dalle(pierres,x-r-.107,x+r+.107,-.561,-.219,b-.116,b+.024,PATINE)
    sommier(pierres,F,C,.879,SEUIL,74.246,-.788,.167)
    cintre(pierres,F,C,.879,74.246,.732,-.79,.172,17)
    # Rebord de la baie et murs du sas, vus depuis l'extérieur.
    for x in (C-1.327,C+.877):F.bloc(pan,x,x+.455,-4.13,-1.71,71.02,75.297,M_MOELLON)
    F.bloc(pan,C-1.484,C+1.518,-4.153,-1.69,74.986,75.853,M_MOELLON)
    F.bloc(pan,C-1.468,C+1.499,-4.285,-4.103,70.846,75.377,M_MOELLON)
    F.bloc(pan,C-1.47,C+1.32,-4.2,-.67,69.315,SEUIL,M_PAVE)
    F.bloc(pan,-23.033,-22.484,-1.71,.138,60.181,79.324,M_MOELLON)
    F.bloc(pan,-22.98,-22.241,-1.76,.532,60.221,75.933,M_MOELLON)
    F.dalle(pierres,-23.053,-22.176,-.697,.624,75.902,76.091,PATINE)
    F.bloc(pan,-22.653,-19.547,-2.37,-.535,60.832,63.097,M_MOELLON)
    F.bloc(pan,-17.87,-16.325,-1.73,.214,59.731,67.041,M_MOELLON)
    # Pied ouest du Gaultier, avec fruit mesuré sur le profil du relevé.
    for a,b,r,s in [(59.885,65.784,1.485,1.37),(65.784,71.452,1.37,.396),
                    (71.452,76.37,.396,.318),(76.37,81.308,.318,-.02)]:
        def assise(d,z):
            return [F(u,v,z)for u,v in [(-24.405,-2.268),(-22.553,-2.268),(-22.553,d),(-24.405,d)]]
        pan.prisme(assise(r,a),assise(s,b),M_MOELLON,fonds=False)
    F.dalle(pierres,-24.462,-22.522,-1.853,.133,81.202,81.411,TAILLE)
    # Le fruit des talons prolonge les deux files de claveaux de la version antérieure.
    for x,d in [(-17.503,.462),(-11.976,.398)]:
        F.bloc(pan,x-.442,x+.442,-.93,d-.252,65.153,75.251,M_MOELLON)
def mecanisme(pente,bois,fer):
    # Le dernier tronçon est dans l'axe du rail existant, depuis la traverse Y = -31,40.
    # Même axe et arase sur les deux bords de la coupe du master.
    W=MONDE
    a=31.4;b=29.534;z=69.326426
    def x0(d):return -18.794144
    def rampe(d):return z+(SEUIL-z)*(a-d)/(a-b)
    longrine(pente,W,C-1.173,C+1.161,b,a,SEUIL-.079,z-.078,1.843,M_MOELLON)
    W.bloc(pente,C-1.149,C+1.173,29.743,31.393,59.611,lambda u,d:rampe(d)-.183,M_MOELLON)
    for i in (-1,1):
        x=x0(a)+i*.90
        longrine(pente,W,x-.252,x+.252,b,a,SEUIL+.332,69.89943,.855,M_MOELLON)
        for j in range(6):
            r=b+(a-b)*j/6;q=b+(a-b)*(j+1)/6
            longrine(pente,W,x-.263,x+.263,r+.002,q-.002,rampe(r)+.43+.243004*(r-b)/(a-b),rampe(q)+.43+.243004*(q-b)/(a-b),.11,un(PIERRES))
    # Rails de 10 cm et traverses ferrées. La voie se prolonge dans le renfoncement.
    for delta in [-.32,.32]:
        x=x0(a)+delta
        longrine(bois,W,x-.05,x+.05,b,a,SEUIL+.021,z+.021,.119,M_BOIS)
        longrine(fer,W,x-.05,x+.05,b,a,SEUIL+.038,z+.038,.018,M_FER)
        W.bloc(bois,x-.05,x+.05,26.746,b,SEUIL-.06,SEUIL+.038,M_BOIS)
    for j in range(6):
        d=a-.192-.31*j
        x=x0(d)
        longrine(bois,W,x-.544,x+.544,d-.059,d+.059,rampe(d-.059)-.014,rampe(d+.059)-.014,.109,M_BOIS)
    # Construction hypothétique du traîneau d'après sa silhouette, indépendante du rail.
    F=G;Z=SEUIL+.056
    for i in [-1,1]:
        x=x0(a)+.32*i
        F.bloc(bois,x-.06,x+.06,-2.764,-.808,Z,Z+.131,M_BOIS)
        F.bloc(fer,x-.063,x+.063,-2.769,-.803,Z-.018,Z+.013,M_FER)
    for j in range(12):
        d=-2.718+j*.148
        F.bloc(bois,C-.556,C+.556,d,d+.144,Z+.129,Z+.224,M_BOIS)
    for i in (-1,1):
        x=C+i*.487
        for j in range(4):
            h=Z+.227+.143*j
            F.bloc(bois,x-.045,x+.045,-2.696,-.956,h,h+.139,M_BOIS)
            d=-1.009 if i<0 else -2.702
            F.bloc(bois,C-.442,C+.442,d,d+.066,h,h+.139,M_BOIS)
        for d in [-1.018,-2.655]:
            x=C+i*.346
            F.bloc(fer,x-.034,x+.034,d+.003,d+.098,Z+.167,Z+.819,M_FER)
            for h in [.256,.49,.726]:
                F.baguette(fer,(x,d+.081,Z+h),(x,d+.109,Z+h),.021,.023)
    F.bloc(bois,C-.562,C+.561,-1.054,-.906,Z+.792,Z+.864,M_BOIS)
    F.baguette(fer,(C,-2.66,Z+.577),(C,-4.098,Z+1.38),.027,.027)

