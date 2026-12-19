"""Arcades sous le parvis occidental. Cotes des archivoltes reprises des études du projet."""
from baies import *
FOND=Repere((-48.65,-24.79),(-47.65,-24.53))
OUV=[(-1.925,2.244,64.545,66.793),(3.531,1.865,65.216,67.104),(6.776,.515,64.427,64.702)]
def galerie(muraille,sol,arcs,serrurerie):
    # Le bloc est évidé sur toute l'épaisseur. La clef et les piédroits d'origine sont conservés.
    vides=[voute(x,r+.055,61.92,s,h+.055,52)for x,r,s,h in OUV]
    mur(muraille,B,-5.01,8.998,62.355,69.076,vides,-3.072,.01)
    # Dos et retours. Le mur du fond existant reste derrière le banc de fondation.
    B.bloc(muraille,-4.397,7.912,-3.414,-2.955,66.608,69.04,M_MOELLON)
    # Aux deux extrémités, les retours sont obliques par rapport aux berceaux.
    # Le plan ouest suit d = 0,36 - 0,175 u, lu sur les assises au-dessus.
    B.volume(muraille,[(-8.946,-3.238),(-4.441,-3.238),(-4.441,1.15),(-8.946,1.927)],62.562,70.314,M_MOELLON)
    B.volume(muraille,[(-4.588,-1.675),(-3.448,-1.675),(-3.448,.181),(-4.588,1.177)],68.233,70.238,M_MOELLON)
    B.bloc(muraille,-4.02,8.983,-1.747,.073,69.039,69.298,M_MOELLON)
    B.bloc(muraille,7.353,9.262,-3.458,.269,62.39,69.352,M_MOELLON)
    B.bloc(muraille,6.263,9.184,-2.246,.127,68.714,69.502,M_MOELLON)
    # Les lits des berceaux repartent de l'arrière des claveaux déjà modélisés.
    for x,r,s,h in OUV:
        n=22 if r>1 else 10
        for j in range(n):
            def point(k,R):
                a=k*pi/n
                return x+(r+R)*cos(a),s+(h-s+R)*sin(a)
            p=Polygon([point(j+.008,.004),point(j+.008,.127),point(j+.992,.127),point(j+.992,.004)])
            for i in range(4):
                a=-.237-.694*i
                paroi(arcs,B,p,a-.687,a,un([M_MOELLON,M_MOELLON,PATINE,TAILLE]))
        for sign in (-1,1):
            y=x+sign*r;Y=y+sign*.136
            B.bloc(arcs,min(y,Y),max(y,Y),-3.053,-.214,62.59,s,M_MOELLON)
        # Le sol rejoint le dallage incliné de la V47, sans second plancher.
        def hsol(u,d):
            # Le sommier ancien à 63,20 m passe sous les deux travées.
            uo,v=O.uv(*B(u,d,0)[:2])
            return max(63.219,63.362-.0295*uo-.015*v)
        B.bloc(sol,x-r-.004,x+r+.004,-3.098,.012,62.776,lambda u,v:hsol(u,v)-.024,M_PAVE)
        for j in range(5):
            a=-.102-.569*j
            for t,T in [(x-r,x+.18),(x+.18,x+r)]:
                B.dalle(sol,t+.004,T-.004,a-.562,a,lambda u,v:hsol(u,v)-.067,hsol,un(PIERRES),.007)
    # L'ancien relevé conserve l'empreinte d'une porte décentrée dans l'arc de droite.
    # Il n'établit pas que ce passage soit encore traversant.
    x=2.708;r=.655;b=62.933;s=64.754
    sommier(arcs,B,x,r,b,s,-2.756,.182)
    cintre(arcs,B,x,r,s,.215,-2.756,.181,11)
    paroi(serrurerie,B,voute(x,r,b,s,s+.216),-2.963,-2.931,M_NOIR)
    for i in range(10):
        t=x-r+i*2*r/10;v=t+.2*r
        B.bloc(serrurerie,t,v-.006,-2.934,-2.886,b,lambda u,d:s+.213*sqrt(max(0,1-((u-x)/r)**2)),M_BOIS)
    for h in [63.28,64.404]:
        B.bloc(serrurerie,x-r,x+.36,-2.89,-2.855,h,h+.057,M_FER)
        for y in [x-r+.057,x-.30,x+.22]:
            B.baguette(serrurerie,(y,-2.881,h+.027),(y,-2.833,h+.027),.016,.021)
    B.bloc(serrurerie,x+.404,x+.495,-2.904,-2.831,63.671,63.919,M_FER)
    # Jours de retrait dans le haut de la façade, au nu arrière des petits claveaux.
    for F,x,r,b,s,h,d in [(V,.052,.491,72.32,73.944,74.337,-.051),
         (J,-.667,.327,70.275,71.065,71.302,-.084),(J,.814,.282,70.50,71.137,71.334,-.041),
         (FOND,-.145,.703,72.403,74.471,75.213,-.039),(FOND,5.414,.732,72.572,74.616,75.374,.912)]:
        vitre(serrurerie,F,x,r+.018,b-.038,s,h+.028,d,.137)
    # La baie basse reste aveugle, avec barreaudage en retrait.
    x=6.776
    paroi(serrurerie,B,voute(x,.521,62.804,64.43,64.73),-1.368,-1.312,M_NOIR)
    for i in range(6):
        y=x-.406+i*.1624
        B.baguette(serrurerie,(y,-1.254,62.799),(y,-1.254,64.699),.012,.012)
    for h in [63.489,64.283]:
        B.bloc(serrurerie,x-.521,x+.521,-1.254,-1.23,h,h+.037,M_FER)
    # Couverture du contrefort occidental au profil incliné de l'élévation.
    # Le retour est sous l'arase V47. Le joint est lisible depuis le parvis.
    B.volume(muraille,[(-8.996,-.638),(-4.408,-.638),(-4.408,1.172),(-8.996,1.986)],70.266,70.404,TAILLE)
    chainage(arcs,B,-4.439,1.161,63.195,70.261,-1)

