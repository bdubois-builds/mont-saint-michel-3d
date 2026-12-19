"""Anciennes infirmeries • versant bombé, lucarne surbaissée et solins en rive."""
from ardoise import *
from bisect import bisect_right

X0,X1=-41.721,-29.046
DORMANT=-32.142
# Abscisses de coupe corrigées du léger biais du faîte (en mètres).
COUPE=[(15.309,89.92),(15.55,89.422),(15.8,89.117),(16.05,88.923),
       (16.45,88.715),(16.87,88.502),(17.24,88.292),(17.56,88.054),
       (17.88,87.765),(18.10,87.484),(18.34,87.151),(18.56,86.812),
       (18.76,86.359),(18.895,85.907),(19.005,85.639),(19.277,85.518)]
def biais(x):return -.0151*(x+35.40)
def profil_sud(x,d):
    i=max(0,min(len(COUPE)-2,bisect_right(COUPE,(d,100.))-1))
    a,h=COUPE[i];b,j=COUPE[i+1]
    return (x,h+(d-a)*(j-h)/(b-a),d+biais(x))
def infirmeries(fond,ardoise,plomb,baie):
    # Sections solides, posées sur l'ancien mur. Le profil nord demeure intact.
    for (s,_),(t,_) in zip(COUPE,COUPE[1:]):
        ring=[(X0,t),(X1,t),(X1,s),(X0,s)]
        fond.anneaux([[(x,85.28,d+biais(x))for x,d in ring],[profil_sud(x,d)for x,d in ring]],'schiste2')
        for a,b in [(X0-.025,X0+.093),(X1-.097,X1+.034)]:
            ring=[(a,t),(b,t),(b,s),(a,s)]
            plomb.anneaux([[(x,profil_sud(x,d)[1]+h,d+biais(x))for x,d in ring]for h in [-.019,.061]],'solin')
    # Densité adaptée au développement de chaque partie de la demi-voûte.
    for a,b,n in [(19.05,18.545,10),(18.545,17.855,9),(17.855,15.811,17),(15.811,15.355,7)]:
        recouvrement(ardoise,profil_sud,X0+.042,X1-.043,a,b,n,.182)
    face=lambda x,z:19.086+biais(x)
    fond.bloc(X0,X1,84.603,85.346,17.58,decal(face,-.023),'mortier')
    for j in range(4):
        l=84.59+j*.19
        fond.rang(X0,X1,l,l+.19,decal(face,-.08),face,.355,ton,.005)
    for z,Z,q,larg in [(85.16,85.29,.081,.74),(85.285,85.451,.18,.845)]:
        fond.rang(X0-.024,X1+.018,z,Z,decal(face,-.44),decal(face,q),larg,rive,.004)
    # Chéneau à développement court et rubans de zinc, gueule ouverte.
    for i in range(15):
        a=X0+i*(X1-X0)/15;b=X0+(i+1)*(X1-X0)/15
        for z,Z,p,q in [(85.446,85.482,18.956,19.318),(85.48,85.57,19.288,19.318)]:
            plomb.bloc(a+.0005,b-.0005,z,Z,lambda x,z:p+biais(x),lambda x,z:q+biais(x),'zinc',.003)
        plomb.tube((a,85.568,19.304+biais(a)),(b,85.568,19.304+biais(b)),.018,'zinc')
        plomb.bloc(a-.016,a+.016,85.31,85.538,decal(face,.125),decal(face,.243),'fer',.006)
    # Lucarne • la croupe et la position des baies ont guidé le placement.
    c=DORMANT
    depart=len(baie.v);debut=len(ardoise.v)

    def galbe(t):return 86.886-.328*(t/.806)**2
    for sign in (-1,1):
        a,b=sorted([c+.376*sign,c+.739*sign])
        baie.bloc(a,b,85.42,86.577,18.52,19.455,'mortier')
        for j in range(7):
            l=85.27+j*.189
            baie.moellon(a,b,l,l+.189,18.93,19.48,ton(),.0047)
    baie.bloc(c-.78,c+.78,85.293,85.495,18.57,19.556,'rive3',.008,.012)
    baie.bloc(c-.52,c+.52,85.451,85.58,19.01,19.585,'ter3',.008,.009)
    baie.bloc(c-.427,c+.427,85.53,86.592,18.649,19.279,'fer')
    for i in range(2):
        for j in range(3):
            a=c-.325+i*.332;l=85.594+.288*j
            baie.bloc(a,a+.315,l,l+.273,19.251,19.33,'verre')
    for a in (c-.36,c,c+.36):
        baie.bloc(a-.029,a+.029,85.549,86.526,19.298,19.361,'chene',.004)
    for z in (85.606,85.89,86.183,86.474):
        baie.bloc(c-.361,c+.361,z-.015,z+.015,19.318,19.356,'chene',.002)
    for j in range(12):
        a=-.814+j*1.628/12;b=a+1.628/12
        l=lambda u:max(86.447,galbe(u)-.227)
        baie.panneau([(c+a,l(a)),(c+b,l(b)),(c+b,galbe(b)),(c+a,galbe(a))],18.37,19.528,ton(),.005)
        if abs((a+b)/2)<.56:
            baie.panneau([(c+a,86.462),(c+b,86.462),(c+b,max(86.477,l(b)+.038)),(c+a,max(86.477,l(a)+.038))],18.57,19.409,'chene')
        for i in range(8):
            v=19.66-.16*i
            def haut(u,d):return galbe(u)+.035+.10*(19.66-d)
            ring=[(a,v),(b,v),(b,v-.166),(a,v-.166)]
            ardoise.anneaux([[(c+u,haut(u,d)+h,d)for u,d in ring]for h in [-.051,.008]],'schiste'+str(R.choice((1,2,3,4))))
    for lot,k in ((baie,depart),(ardoise,debut)):
        for i in range(k,len(lot.v)):
            x,z,d=lot.v[i];lot.v[i]=(c+(x-c)*.865,z+.316,18.878+(d-19.542)*.545)
    # Souche du pignon sur la photographie, coiffe en deux débords.
    a=-28.767
    for j in range(11):
        l=88.473+j*.17
        baie.rang(a-.241,a+.241,l,l+.17,14.873,15.88,.31,rive,.004)
    for l,z,w in [(90.321,90.437,.284),(90.432,90.523,.312)]:
        baie.bloc(a-w,a+w,l,z,14.809,15.944,rive(),.01,.007)

    # Saillie à l'ouest de la lucarne, avec dessus en pente.
    c=-34.22
    for j in range(11):
        l=84.608+.196*j
        baie.moellon(c-.617,c+.617,l,l+.196,18.49,19.546,ton(),.0035)
    baie.bloc(c-.664,c+.664,86.737,86.894,18.469,19.604,rive(),.008,.007)
    baie.anneaux([[(c+u,v,d) for u,v in [(-.689,86.88),(.689,86.88),(.689,86.967),(0.,87.044),(-.689,86.967)]] for d in (18.43,19.627)],'rive3')
