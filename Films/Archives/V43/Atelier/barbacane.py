"""Barbacane du Châtelet. Toutes les cotes locales sont en mètres.
V43 ne touche ni au tablier de l’escalier public ni aux piédroits de la V42.
Le niveau haut et les deux profils viennent de l’IGN. Les détails de taille,
le fruit et le développement du petit degré sont une restitution.
"""
from maille import *
import numpy as np
from random import Random

COL='V43 • Barbacane du Châtelet'
NOM='V43 • '
MURETS='Murets, terrasses et garde-corps'
# Centres XY des tronçons et de leurs chaperons, sans sélection globale du quartier.
OUEST=[(45.785,22.741),(45.344,23.324),(45.311,24.593),(45.278,25.862),
       (45.245,27.131),(45.656,28.303),(46.334,29.459),(46.836,30.698),
       (47.337,31.937),(47.839,33.175),(48.095,34.171),(48.106,34.924)]
EST=[(53.862,22.477),(53.519,23.613),(53.177,24.749),(52.888,25.950),
     (52.652,27.217),(52.415,28.483),(52.179,29.750),(51.943,31.017),
     (51.707,32.283),(51.470,33.550)]
def ancienne(c):
    return any(abs(c.x-x)<.005 and abs(c.y-y)<.005 for x,y in OUEST+EST)
TESTS={MURETS:ancienne}
# Profils par stations y, de la cour vers la porte.
def profil(t,table):
    return float(np.interp(t,*zip(*table)))
Y0,Y1=26.49,30.78
N=19
Z0,Z1=52.017,55.47
G=(Y1-Y0)/N
H=(Z1-Z0)/N
def gauche(y):
    return 44.27+1.79*(y-Y0)/(Y1-Y0)
def droite(y):return gauche(y)+1.16
def ouest(y):
    return profil(y,[(Y0,43.32),(28.77,43.54),(31.60,42.84),(34.55,44.50)])
def bord(y):
    return profil(y,[(Y1,droite(Y1)),(31.99,47.51),(33.53,47.93)])
def haut(y):return Z1+(y-Y1)*.056
def cote(y):return profil(y,[(Y0,53.79),(28.74,54.64),(29.98,55.44),(Y1,Z1),(33.55,haut(33.55))])
def ext(y):
    return profil(y,[(21.80,54.50),(24.12,53.71),(27.17,53.47),(30.89,53.20),(33.49,52.96)])
def cour(y):
    return profil(y,[(21.80,53.25),(24.12,53.01),(25.02,52.94),(27.17,52.27),(30.89,51.90),(33.49,51.61)])
def zronde(y):
    return profil(y,[(21.80,55.47),(27.17,55.56),(30.89,55.59),(33.49,56.43)])
def bande(m,a,b,l,h,z0,z1,mat,fruit=0):
    """Prisme entre profils, extension éventuelle du pied vers la baie."""
    def face(y,z):
        L=l(y) if callable(l) else l
        R=h(y) if callable(h) else h
        return [(L,y,z(y) if callable(z) else z),(R,y,z(y) if callable(z) else z)]
    def plan(z):
        A,B=face(a,z);C,E=face(b,z);return [A,B,E,C]
    bas=plan(z0)
    if fruit:bas=[(x+(fruit*min(1.,(33.49-y)/2.6) if j in (1,2) else 0),y,z)for j,(x,y,z)in enumerate(bas)]
    m.prisme(bas,plan(z1),mat)
def drapeau(m,a,b,l,h,z,ep,mat):
    bande(m,a,b,l,h,lambda y:z(y)-ep,z,mat)
def serie(a,b,n,jeu=.004):
    for i in range(n):
        yield a+(b-a)*i/n+jeu,b-(b-a)*(n-1-i)/n-jeu
def pierres(m,a,b,l,h,z,mat=M_COURONNE):
    for u,v in serie(a,b,max(1,round((b-a)/.68))):
        drapeau(m,u,v,l,h,z,.124,mat)
def construire(collection):
    rng=Random(43)
    noms=['Épaulement ouest','Degré en biais','Palier et giron supérieur',
          'Dalles et nez de marche','Courtine orientale','Parapets et merlons',
          'Couvertines et chaînages','Assises des parements','Appuis du mur est','Bornes de la corde du parvis']
    objets=[Maille(NOM+'%02d · '%(i+1)+n) for i,n in enumerate(noms)]
    base,degre,palier,dalles,mur,parapet,caps,appareil,appuis,bornes=objets
    # Massif entre le pied de la tourelle et le retour. Le bout est taillé
    # sur le biais de la porte, sans doubler l’assise de son parement nord.
    for a,b in zip([Y0,28.74,29.98],[28.74,29.98,Y1]):
        bande(base,a,b,ouest,gauche,48.65,lambda y:cote(y)-.063,M_MOELLON)
        for u,v in serie(a,b,max(1,round((b-a)/.51))):
            drapeau(dalles,u,v,ouest,gauche,cote,.079,M_PT)
    # Retour du mur dans le décrochement du logis.
    base.prisme([(42.03,30.14,48.54),(43.48,29.52,48.54),(42.9,31.74,48.54),(41.68,31.25,48.54)],
                [(42.03,30.14,55.21),(43.48,29.52,55.34),(42.9,31.74,55.48),(41.68,31.25,55.36)],M_MOELLON)
    for a,b in ((Y1,31.6),(31.6,31.99),(31.99,33.566)):
        bande(base,a,b,ouest,bord,48.61,lambda y:haut(y)-.07,M_MOELLON)
        for u,v in serie(a,b,round((b-a)/.45)):
            n=5
            for j in range(n):
                def x(y,t):return ouest(y)+(bord(y)-ouest(y))*t
                drapeau(dalles,u,v,lambda y:x(y,j/n)+.004,lambda y:x(y,(j+1)/n)-.004,haut,.089,M_PT)
    # Coin ouest de la face avant.
    bande(base,33.566,34.536,ouest,44.507,48.65,55.62,M_MOELLON)
    # Remplissage du renfoncement au droit de la souche de la tourelle.
    bande(base,25.86,Y0,43.32,lambda y:43.78+.78*(y-25.86),49.8,
          lambda y:52.04+2.78*(y-25.86),M_MOELLON)
    # Volée secondaire et limon maçonné. Hauteur et giron constants.
    for j in range(N):
        a,b=Y0+j*G,Y0+(j+1)*G
        z=Z0+(j+1)*H
        bande(degre,a,b,gauche,droite,49.05,z-.092,M_MOELLON)
        bande(dalles,a-.013,b-.002,gauche,droite,z-.111,z,M_TAILLE)
    def limon(y):return Z0+.20+H*(y-Y0)/G
    bande(degre,Y0,Y1,droite,lambda y:droite(y)+.23,49.09,limon,M_MOELLON)
    pierres(caps,Y0,Y1,lambda y:droite(y)-.016,lambda y:droite(y)+.25,lambda y:limon(y)+.097)
    # Raccord de la lèvre du pavage ancien, sous la joue. Aucun pavé modifié.
    bande(base,27.53,29.55,lambda y:droite(y)+.20,lambda y:max(droite(y)+.24,46.32),49.11,lambda y:51.83-.064*(y-27.53),M_PAVE)
    # Reprise de cinq girons au droit de la crête d’origine.
    for j in range(5):
        a,b=32.01+j*.3,32.31+j*.3
        z=haut(32.01)+(56.435-haut(32.01))*(j+1)/5
        bande(palier,a,b,lambda y:bord(y)-1.26,bord,55.40,z-.091,M_MOELLON)
        bande(dalles,a-.01,b-.002,lambda y:bord(y)-1.27,lambda y:bord(y)+.014,z-.098,z,M_PT)
    # Le parapet ouest clôt le pan coupé. Les découpes conservent le nord
    # de l’avant-porte et sa corniche, qui sont des objets antérieurs.
    for a,b,lo,hi in [(31.48,32.36,56.92,57.68),(32.36,32.84,56.92,56.92),
                       (32.84,33.76,56.92,57.69),(33.76,34.06,56.92,56.92),
                       (34.06,34.54,56.92,57.87)]:
        def xlo(y):return ouest(y)-.005
        def xhi(y):return ouest(y)+.465
        bande(parapet,a,b,xlo,xhi,55.25,hi-.11,M_MOELLON)
        pierres(caps,a,b,lambda y:xlo(y)-.031,lambda y:xhi(y)+.031,lambda y:hi)
    # Face est : fruit léger sous le niveau du chemin de ronde. Une seule
    # enveloppe de la base au couronnement, sans l’ancien muret intérieur.
    for a,b in [(21.80,24.12),(24.12,25.02),(25.02,27.17),(27.17,30.89),(30.89,33.49)]:
        bande(mur,a,b,cour,ext,42.82,lambda y:zronde(y)-.09,M_MOELLON,.32)
        for u,v in serie(a,b,round((b-a)/.56)):
            drapeau(dalles,u,v,cour,lambda y:ext(y)-.43,zronde,.106,M_PT)
    # Liaison sous le piédroit de l’avant-porte et son retour, y compris
    # au-dessous de la volée, là où le terrain tombe du côté de la baie.
    bande(mur,33.476,34.534,51.69,52.947,44.39,49.42,M_MOELLON)
    # Retour du socle au droit des deux pans du piédroit existant.
    bande(mur,33.47,34.347,51.715,52.855,49.31,53.026,M_MOELLON)
    bande(mur,34.45,35.44,51.685,52.326,44.34,49.245,M_MOELLON)
    # Le talon au sud plonge dans le tronçon de garde-corps conservé.
    bande(mur,21.52,21.802,lambda y:53.99-(y-21.52)*2.65,lambda y:54.30+(y-21.52)*.69,
          45.69,lambda y:53.065+(y-21.52)*8.58,M_MOELLON,.14)
    # Arêtes détectées sur les deux lignes de vol. Hiatus des créneaux
    # interpolés entre retours, sans recopier une frise à pas constant.
    sections=[(21.80,22.64,56.78),(22.64,23.04,56.13),(23.04,24.12,56.81),
              (24.12,25.39,56.87),(25.39,25.98,56.09),(25.98,27.17,56.88),
              (27.17,27.96,56.91),(27.96,28.49,56.15),(28.49,30.18,56.87),
              (30.18,30.89,56.18),(30.89,31.18,56.88),(31.18,32.03,57.72),
              (32.03,32.53,57.13),(32.53,33.46,57.71)]
    for a,b,z in sections:
        bande(parapet,a,b,lambda y:ext(y)-.464,ext,lambda y:zronde(y)-.12,z-.102,M_MOELLON)
        pierres(caps,a,b,lambda y:ext(y)-.49,lambda y:ext(y)+.032,lambda y:z)
    # Les petits contreforts du dessin de Corroyer sont représentés en
    # faible saillie. Leur profondeur n’est pas résolue par le survol.
    for t in (23.19,26.24,29.24):
        x=ext(t)
        for j in range(2):
            h=44.28 if j==0 else 51.32
            z=51.32 if j==0 else 52.43
            def plan(a,d,w):
                return [(ext(t-w),t-w,a),(ext(t-w)+d,t-w,a),
                        (ext(t+w)+d,t+w,a),(ext(t+w),t+w,a)]
            appuis.prisme(plan(h,.55 if j==0 else .42,.363),plan(z,.42 if j==0 else .066,.363),M_MOELLON if j==0 else M_PT)
        bande(caps,t-.394,t+.394,lambda y:ext(y)+.035,lambda y:ext(y)+.455,51.25,51.40,M_PT)
    # Assises discontinues, sans deuxième voile. Les joints laissent
    # apparaître le parement de fond. Les aléas sont reproductibles.
    def assises(a,b,profil_x,signe,bas,haut,fruit=False):
        z=bas
        while z<haut-.05:
            h=min(haut-z,rng.uniform(.16,.29))
            u=a
            while u<b-.04:
                v=min(b,u+rng.uniform(.31,.73))
                if b-v<.17:v=b
                p=rng.uniform(.008,.028)
                def assise(Z,retrait):
                    def coin(y,r):
                        x=profil_x(y)
                        if fruit:x+=.32*min(1.,(33.49-y)/2.6)*(zronde(y)-.09-Z)/(zronde(y)-.09-42.82)
                        return x+r*signe,y,Z
                    return [coin(u+retrait,-.019),coin(u+retrait,p),coin(v-retrait,p),coin(v-retrait,-.019)]
                appareil.prisme(assise(z+.005,.006),assise(z+h-.005,.009),M_MOELLON if rng.random()<.78 else M_TAILLE)
                u=v
            z+=h
    for a,b in [(21.81,24.12),(24.12,25.02),(25.02,27.17),(27.17,30.89),(30.89,33.45)]:
        assises(a,b,cour,-1,51.35,55.26)
        assises(a,b,ext,1,46.94,55.21,True)
    assises(33.45,34.539,lambda y:52.958,1,46.94,55.21)
    assises(34.56,35.43,lambda y:52.328,1,47.02,52.42)
    assises(Y1,33.49,bord,1,51.22,55.29)
    # Parement du limon. Chaque assise s’arrête sous la couvertine.
    z=51.68
    while z<55.49:
        h=rng.uniform(.16,.23)
        a=max(Y0,Y0+(z+h-Z0-.19)*G/H)
        if a<Y1-.15:assises(a,Y1,lambda y:droite(y)+.23,1,z,z+h)
        z+=h
    # Joues visibles du petit degré.
    z=52.07
    while z<55.24:
        h=rng.uniform(.17,.24)
        a=max(Y0,Y0+(z+h-53.74)/.365)
        b=min(Y1,Y0+(z-Z0)*G/H)
        if b>a+.10:assises(a,b,gauche,1,z,z+h)
        z+=h
    # Supports aux deux terminaisons de la corde V42 visible sur le parvis.
    for y,pied in [(25.60,52.047),(27.20,51.946)]:
        def cercle(R,z):
            return [(51.70+R*math.cos(j*math.pi/8),y+R*math.sin(j*math.pi/8),z)for j in range(16)]
        for a,b,h,H1 in ((.126,.083,pied-.085,pied+.031),(.038,.032,pied+.022,52.937),
                         (.051,.051,52.884,52.956),(.051,.019,52.956,52.991)):
            bornes.prisme(cercle(a,h),cercle(b,H1),M_FER)
    assises(31.62,34.49,ouest,-1,50.08,56.67)
    resultats=[]
    for ma in objets:
        ob=ma.objet(collection)
        ob['releve']='IGN LiDAR HD • 21 + 22 • IGN69'
        ob['interpretation']='Corroyer fig. 72 et 82, Gout p. 388-389. Voir Mont-V43.pdf.'
        resultats.append(dict(nom=ob.name,sommets=len(ma.v),faces=len(ma.f)))
    return resultats
