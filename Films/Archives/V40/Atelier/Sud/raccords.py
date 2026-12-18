"""Parapets du jardin sud. Une seule ligne de faîte par ouvrage, coupes d'onglet partagées."""
from math import sin,cos,pi,hypot,ceil
import random
import numpy as np
from pierre import Lot, matiere

# u, v dans le repère du jardin. Z en mètres IGN69.
RAMPE=[(-7.76,18.10,36.64),(-4.67,17.68,38.13),(-3.23,17.49,38.41),
       (-2.56,17.39,38.58),(-.18,17.14,40.08),(1.27,17.21,40.17),
       (2.54,17.49,40.27),(5.06,18.39,40.58),(7.24,19.07,40.91),
       (12.5,18.8,41.81),(15.56,18.78,42.30),(19.20,19.12,42.90),
       (24.28,19.10,43.77),(28.4,18.67,44.46),(32.57,18.36,45.02)]
MEDIAN=[(-12.28,21.03,39.13),(-8.24,20.32,39.38),(-5.48,19.78,39.53),
        (-3.,19.37,39.76),(-2.47,19.35,39.81),(-.56,19.48,40.02),
        (1.84,19.51,40.23)]
BALCON=[(-12.53,23.77,39.37),(-12.25,23.16,39.16),(-8.25,22.34,39.38),(-5.56,21.79,39.59),
        (-3.02,21.44,39.8)]
# Le nez semi-circulaire est solidaire du parapet et du plancher du belvédère.
ARC=[(-1.49-1.53*cos(i*pi/14),21.44+1.53*sin(i*pi/14),39.80+.21*i/14) for i in range(15)]
BALCON=BALCON[:-1]+ARC+[(2.52,21.69,40.32),(7.26,21.24,40.94),(12.56,20.88,41.86)]
RETOUR=[(27.75,9.85,37.68),(28.02,-1.93,37.52),(29.20,-1.8,36.98),
        (34.68,-1.16,36.94),(39.47,-.61,37.03),(42.30,-.28,37.06),
        (42.12,6.37,37.35)]
PIGNON=[(42.08,7.58,37.55),(42.0,10.4,37.72)]
RIVE=[(24.44,-2.317,36.09),(25.75,-2.19,36.48),(27.98,-1.93,36.69)]
QUAI=[(42.24,-.286,35.33),(44.89,.132,35.55),(47.66,.35,35.71)]
EPI=[(44.89,.132,35.55),(44.84,3.70,36.62)]
LIGNES={'Mur du quai':(QUAI,.52,32.32),'Épi du quai':(EPI,.54,33.68),'Rampe du pré':(RAMPE,.485,34.95),'Mur médian':(MEDIAN,.486,34.73),
    'Belvédère':(BALCON,.458,33.66),'Clos de la maison':(RETOUR,.44,33.05),
    'Retour du portillon':(PIGNON,.43,35.62),'Raccord de rive':(RIVE,.55,32.63)}

def jonctions(pts):
    vecteurs=[]
    for (a,b,_),(x,y,_) in zip(pts,pts[1:]):
        l=hypot(x-a,y-b)
        vecteurs.append(((b-y)/l,(x-a)/l))
    normals=[vecteurs[0]]
    for a,b in zip(vecteurs,vecteurs[1:]):
        k=1+a[0]*b[0]+a[1]*b[1]
        if k<.5:raise ValueError('Angle trop fermé')
        normals.append(((a[0]+b[0])/k,(a[1]+b[1])/k))
    return normals+[vecteurs[-1]]

def section(p,n,d,b,h,arrondi):
    x,y,z=p;k=arrondi
    return [(x+n[0]*r,y+n[1]*r,z+t) for r,t in
        ((-d+k,b),(d-k,b),(d,b+k),(d,h-k),(d-k,h),(-d+k,h),(-d,h-k),(-d,b+k))]

def fut(g,A,B,key,ferme=True):
    # Anneaux de même ordre. Les normales du ruban pointent vers l'extérieur.
    n=len(A);i=len(g.v);g.v.extend(A+B)
    for j in range(n):
        a=i+j;b=i+(j+1)%n
        g.face((a,b,b+n,a+n),key)
    if ferme:
        g.face(range(i+n-1,i-1,-1),key)
        g.face(range(i+n,i+2*n),key)

def continu(g,anneaux,key):
    # Arêtes communes, y compris au sommet du coude et au changement de pente.
    k=len(g.v);n=len(anneaux[0])
    g.face(range(k+n-1,k-1,-1),key)
    for j,a in enumerate(anneaux):
        i=len(g.v);g.v.extend(a)
        if not j:continue
        for v in range(n):
            x=i+v;y=i+(v+1)%n
            g.face((x-n,y-n,y,x),key)
    g.face(range(i,i+n),key)

def maconner(g,c,points,width,sol,rng):
    n=jonctions(points)
    # Le lit plein de mortier monte jusqu'au fond de chaque joint, sans jour.
    continu(g,[section(p,k,width*.5-.015,sol-p[2],-.091,.009)for p,k in zip(points,n)],'joint')
    total=0;longueur=0
    for i,(a,b) in enumerate(zip(points,points[1:])):
        def plan(t):
            return [x+(y-x)*t for x,y in zip(a,b)], [x+(y-x)*t for x,y in zip(n[i],n[i+1])]
        l=hypot(b[0]-a[0],b[1]-a[1]);longueur+=l
        q=max(1,round(l/.63));deco=[0]+[(i+rng.uniform(-.14,.14))/q for i in range(1,q)]+[1]
        for t,u in zip(deco,deco[1:]):
            # Les coupes de chaque extrémité sont coplanaires sur toute la largeur.
            d=width*.5+.011
            fut(c,section(*plan(t),d,-.118,0,.012),section(*plan(u),d,-.118,0,.012),rng.choice([1,2,3,4,4]))
            total+=1
        # Assises d'épaisseur irrégulière sur les parements, sans découper le noyau.
        z=-.119
        while min(a[2],b[2])+z>sol+.027:
            haut=rng.uniform(.146,.219)
            count=max(1,round(l/rng.uniform(.32,.50)))
            p=[0]+[(j+rng.uniform(-.23,.23))/count for j in range(1,count)]+[1]
            for ta,tb in zip(p,p[1:]):
                aa,na=plan(ta+.005/l);bb,nb=plan(tb-.005/l)
                d=width*.5+rng.uniform(-.009,.004)
                # Prismes à quatre arêtes, le creux du joint est fermé par le noyau.
                def flanc(P,N):
                    x,y,H=P
                    return [(x+N[0]*r,y+N[1]*r,H+v) for r,v in
                        [(-d,z-haut+.011),(d,z-haut+.011),(d,z),(-d,z)]]
                fut(g,flanc(aa,na),flanc(bb,nb),rng.randrange(6))
            z-=haut
    return {'dalles':total,'longueur_m':round(longueur,3)}

def cales(g,a,b,key,ep=.28):
    # Semelle horizontale sous les pavés de la V39. Les surfaces en pierre restent lisibles.
    def boucle(p):
        x,y,v,z=p
        return [(x,y,z-ep),(x,v,z-ep),(x,v,z),(x,y,z)]
    fut(g,boucle(a),boucle(b),key)

def appuis(col,mats):
    g=Lot()
    # Altitudes prises sur les deux bords du chemin d'origine.
    bande=[(-12.27,21.,23.19,38.286),(-8.24,20.32,22.35,38.518),
        (-5.48,19.76,21.80,38.686),(-3.02,19.37,21.47,38.896),
        (-2.40,19.35,21.53,39.033),(-.60,19.45,21.67,39.161),
        (1.87,19.48,21.68,39.354),(2.19,17.40,21.71,39.389),
        (2.56,17.47,21.7,39.433),(5.06,18.38,21.44,39.718),
        (7.24,19.04,21.21,40.032),(12.56,18.79,20.6,40.866),
        (13.9,18.77,20.61,41.118),(15.6,18.77,20.7,41.399),(19.20,19.10,21.34,42.002),
        (24.3,19.07,21.3,42.89),(28.43,18.65,20.69,43.53),(32.58,18.34,20.23,44.08)]
    for a,b in zip(bande,bande[1:]):cales(g,a,b,'sable_joint',.44)
    for a,b in zip(ARC,ARC[1:]):
        def pt(t):return (t[0],21.036,t[1],39.245+.058*t[0])
        cales(g,pt(a),pt(b),'sable_joint',.52)
    # Sous les marches vers le pré, un massif continu reprend les débords des nez.
    pente=[(-7.8,18.10,20.33,35.69),(-4.68,17.67,19.66,37.27),
         (-3.26,17.45,19.38,37.51),(-2.62,17.36,19.39,37.47),
         (-.12,17.13,19.54,38.962),(.25,17.14,19.56,39.208),(1.29,17.17,19.55,39.353),
         (2.25,17.38,19.78,39.4)]
    for a,b in zip(pente,pente[1:]):cales(g,a,b,'sable_joint',.55)
    # Rives du deuxième escalier. Bord du dallage extérieur à l'aval.
    for i in range(1,13):
        def pt(x):
            return (x,21.51-.08*x,21.93-.070*x,40.80+.51*(x-13))
        cales(g,pt(i),pt(i+1),'sable_joint',.42)
    # Rang de raccord au nez du muret séparateur. Bordures ajustées au profil du sol.
    for i in range(5):
        def joint(x):
            return (x,19.05+.049*(x-1.84),20.02-.086*(x-1.84),39.466+.092*(x-1.84))
        cales(g,joint(1.76+i*.251),joint(2.011+i*.251),'sable_joint',.29)
    # Le limon suit les nez de marche. Il couvre le retrait du bord de la volée
    # devant le mur médian et recouvre la rive de pierre sans discontinuité.
    limon=[(-2.69,19.13,37.758),(-2.30,19.086,37.96),(-1.92,19.046,38.211),
           (-1.45,19.012,38.551),(-1.02,18.997,38.865),(-.58,18.972,39.186),
           (-.20,19.018,39.418),(.032,19.067,39.426),(.31,19.126,39.317)]
    anneaux=[]
    for x,y,z in limon:
        anneaux.append(section((x,y+.186,z),(0,1),.186,-.59,0,.014))
    continu(g,anneaux,2)
    g.poser(col,'Sous-face des paliers et de la volée',mats)

def poser_murs(col,mats):
    rng=random.Random(88167)
    murs=Lot();caps=Lot();stats={}
    mats['sable_joint']=matiere('Lit de pose des paliers',(.18,.164,.147),(.38,.34,.302),4,54,.93,.008,.6)
    for nom,(ligne,l,sol) in LIGNES.items():
        stats[nom]=maconner(murs,caps,ligne,l,sol,rng)
    murs.poser(col,'Murs du palier et enclos en moellons',mats)
    caps.poser(col,'Chaperons à coupe commune',mats)
    appuis(col,mats)
    return stats

def talus(col,mats):
    """Ourlet de terre entre le pied du talus et l'allée, en retrait des marches."""
    from plantations import feuille
    from pierre import niveau
    g=Lot()
    rng=random.Random(846)
    lignes=np.array(RAMPE)
    def pied(u):return np.interp(u,lignes[:,0],lignes[:,1])
    for i in range(103):
        x=3.4+i*.139
        v=pied(x)-.206
        l=(.07+min(1,(x-3.4)/3,(17.58-x)/1.1)*(.62+.60*(x-3.4)/14))*(1+.10*sin(2*x))
        y=v-l
        for k in range(6):
            r=k/5
            b=y+r*l
            z=niveau(x,b)+.072+.13*sin(r*pi)
            g.v.append((x,b,z))
            a=len(g.v)-1
            if i and k:g.face((a-7,a-1,a,a-6),'humus')
        if l<.22:continue
        for _ in range(8):
            u=x+rng.uniform(-.082,.082)
            r=rng.uniform(.065,.88)
            b=y+r*l
            h=.6+.67*sin(x*1.87)**4
            z=niveau(x,b)+.024+.129*sin(r*pi)
            for j in range(9):
                t=rng.random()*2*pi
                feuille(g,u,b,z,t,rng.uniform(.067,.195)*h,.021*h,rng.uniform(.061,.288)*h,('feuille',rng.randrange(5)))
    g.poser(col,'Fougères en pied du talus',mats)
