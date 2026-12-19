"""Front du jardin, du talon du contrefort à la souche haute."""
from baies import *
# Percements de la V35. Les traverses, vitrages, chambranles, 31 arcatures
# et les modillons conservés dans la scène complète occupent déjà le nu de façade.
BAIES=[(3.51,75.35,.88,.412),(7.46,75.37,.94,.444),(11.13,75.39,.89,.407),
       (1.84,72.77,1.494,.466),(5.35,72.82,1.485,.459),(12.16,72.84,1.48,.474),
       (1.18,69.66,1.601,.492),(5.93,69.615,1.593,.487),(11.749,69.68,1.54,.477)]
def logis(muraille,pare,appui,jours):
    # La baie nord s'arrête avant le retour des consoles du Châtelet.
    jours35=[rectangle(x,z-.016,w+.042,h+.023)for x,z,h,w in BAIES]
    mur(muraille,L,-.86,13.537,65.938,77.157,jours35,-1.342,-.055)
    L.bloc(muraille,-.91,13.646,-1.207,.184,77.15,77.272,M_MOELLON)
    L.bloc(muraille,-1.226,-.42,-2.67,.491,65.39,77.986,M_MOELLON)
    L.bloc(muraille,13.054,13.764,-2.72,.538,66.441,77.895,M_MOELLON)
    # L'assise basse fait la liaison avec les arasements de V47.
    L.bloc(muraille,-.726,7.474,-1.36,.705,65.734,67.532,M_MOELLON)
    L.bloc(muraille,-.726,7.474,-.294,.718,67.493,lambda u,d:68.074-.731*d,M_MOELLON)
    longrine(appui,L,-.717,7.357,-.012,.793,68.187,67.591,.142,PATINE)
    L.chaperon(pare,-.76,7.291,.571,.845,67.578,.457,.112)
    L.bloc(muraille,9.625,12.956,-.663,.436,66.321,67.244,M_MOELLON)
    longrine(appui,L,9.788,12.965,-.062,.553,67.837,67.313,.155,PATINE)
    L.bloc(muraille,9.648,12.925,-.12,.466,67.215,lambda u,v:67.715-.868*v,M_MOELLON)
    # Un seul contrefort creusé sous le glacis V35, avec deux ouvertures en décalage.
    x=8.72
    mur(muraille,L,7.128,10.565,66.043,73.482,[
        rectangle(x,69.663,.221,1.056),rectangle(8.652,72.795,.395,.65)],-.175,2.019)
    encadrer(pare,L,x,69.663,.221,1.056,2.046,.10)
    L.bloc(jours,x-.126,x+.126,1.803,1.842,69.608,70.736,M_NOIR)
    L.bloc(jours,x-.018,x+.018,1.842,1.89,69.608,70.746,M_FER)
    chainage(pare,L,7.11,2.012,66.389,73.429)
    chainage(pare,L,10.578,2.012,66.389,73.429,-1)
    L.bloc(muraille,7.134,10.552,-.112,2.151,73.412,lambda u,d:min(75.187,73.483+(2.243-d)/.739),M_MOELLON)
    L.bloc(muraille,7.798,10.495,-.113,.963,75.061,lambda u,d:min(76.302,75.156+(1.03-d)/.713),M_MOELLON)
    L.chaperon(pare,7.062,10.638,1.823,2.184,67.284,.576,.189)
    # Rive ouest du jardin vers le pan oblique déjà taillé.
    L.bloc(appui,-2.324,-.616,-.17,2.709,65.401,67.318,M_MOELLON)
    L.chaperon(pare,-2.363,-.553,.471,2.75,67.423,.416,.136)
    L.bloc(appui,-1.106,-.439,-.082,1.059,67.211,71.843,M_MOELLON)
    L.dalle(appui,-1.149,-.393,-.084,1.132,71.809,72.006,PATINE)
    # Retour au-dessus du seuil de la V47. Le degré est entièrement dégagé.
    S.bloc(appui,-.551,5.477,-1.321,-.241,66.372,67.601,M_MOELLON)
    S.chaperon(pare,-.501,5.521,-.613,-.166,67.69,.573,.136)
    S.bloc(appui,-.786,1.176,-1.026,-.132,67.481,69.261,M_MOELLON)
    S.dalle(appui,-.819,1.204,-1.084,-.056,69.179,lambda u,v:69.254-.319*v,PATINE)
    # L'angle, près de l'extrémité du contrefort, rejoint les deux registres.
    S.bloc(appui,-1.751,-.529,1.425,3.517,66.241,67.485,M_MOELLON)
    # Petit jour du retour du Châtelet, dans l'archivolte existante.
    R=Repere((47.707,-.14),(48.699,-.261))
    vitre(jours,R,0,.498,70.881,74.027,74.659,-.099,.194)
def couverture(toit,plomb,souche):
    # L'égout sud se glisse sous le bandeau des modillons, le rampant opposé
    # s'arrête au nu de la cour. Vient ensuite le faîtage continu au mortier.
    x0=-1.149;x1=13.787
    from schiste import palette
    nuances=palette()
    bleu=nuances[1]
    R=Random(48342)
    for j,(egout,hauteur) in enumerate([(-.296,77.336),(-6.983,77.33)]):
        d=-3.682;haut=81.173
        longrine(toit,L,x0,x1,egout,d,hauteur,haut,.245,bleu)
        n=34
        for i in range(n):
            t,y=i/n,(i+1.)/n
            q=egout+t*(d-egout);Q=egout+y*(d-egout)
            h=hauteur+t*(haut-hauteur);H=hauteur+y*(haut-hauteur)
            # Pureau de 15 cm, joints en quinconce. Légère variation du nez au marteau.
            pas=(x1-x0)/69
            for k in range(69+i%2):
                a=x0+(k-.5*(i%2))*pas
                b=min(a+pas,x1)
                a=max(a,x0)
                if a>=9.31 and b<=10.27 and -4.1<min(q,Q) and max(q,Q)<-2.08:continue
                longrine(toit,L,a+.0012,b-.0012,q,Q,h+.033+R.uniform(-.0025,.003),H+.018,.036,R.choice(nuances))
        longrine(plomb,L,x0-.061,x1+.05,egout-.09,egout+.07,hauteur+.06,hauteur+.069,.165,M_PLOMB)
        for x in [x0+.103,x1-.123]:
            longrine(plomb,L,x-.049,x+.052,egout,d,hauteur+.071,haut+.05,.112,M_PLOMB)
    # Bavette sous la rencontre du versant voisin et continuité du lit de pose.
    for gout,h in [(-.273,77.35),(-6.991,77.337)]:
        longrine(toit,L,x1-.097,x1+.624,gout,-3.68,h-.117,81.122,.427,bleu)
        longrine(plomb,L,x1-.012,x1+.208,gout,-3.682,h+.023,81.169,.182,M_PLOMB)
    # Fermeture des deux pignons et lit d'ancrage sous la couverture.
    for x in (x0,x1-.232):
        L.bloc(toit,x,x+.232,-6.896,-3.682,76.892,lambda u,v:81.13+1.156*(v+3.682),M_MOELLON)
        L.bloc(toit,x,x+.232,-3.682,-.309,76.892,lambda u,v:81.13-1.124*(v+3.682),M_MOELLON)
    L.bloc(toit,x0,x1,-6.923,-.298,76.946,77.239,M_MOELLON)
    L.baguette(plomb,(x0,-3.685,81.152),(x1,-3.685,81.152),.126,.123,M_PLOMB)
    # Souche unique avec un épaulement en glacis et une vraie bouche sombre.
    a=9.307;b=10.272
    L.bloc(souche,a,b,-4.122,-2.074,78.949,82.178,M_MOELLON)
    L.bloc(souche,a,b,-4.122,-3.192,82.172,84.658,M_MOELLON)
    L.bloc(souche,a,b,-3.197,-2.074,82.121,lambda u,d:82.192-.832*(d+2.074),M_MOELLON)
    longrine(souche,L,a-.053,b+.053,-3.189,-1.996,83.216,82.24,.158,PATINE)
    for z,h0,v in [(82.073,82.253,-2.012),(83.372,83.513,-3.148),(84.487,84.672,-3.102)]:
        L.dalle(souche,a-.067,b+.067,-4.192,v,z,h0,TAILLE,.014)
    for i in range(3):
        d=.054 if i!=1 else 0
        z=84.668+i*.124
        for u,U,v,V in [(a-d,b+d,-4.14-d,-3.939),(a-d,b+d,-3.39,-3.153+d),
                         (a-d,a+.215,-3.939,-3.39),(b-.215,b+d,-3.939,-3.39)]:
            L.dalle(souche,u,U,v,V,z,z+.122,un(PIERRES),.011)
    L.bloc(plomb,a+.12,b-.112,-4.09,-3.257,84.639,84.688,M_NOIR)
    for d,h in [(-4.175,80.684),(-2.042,79.293)]:
        L.dalle(plomb,a-.098,b+.09,d-.085,d+.082,h-.12,h+.223,M_PLOMB)

