"""Partition du parvis en plan. U pointe vers la baie et N vers la Merveille."""
from niveaux import *
from shapely.geometry import box,Polygon,Point,MultiPolygon
from shapely import union_all, get_parts, set_precision, orient_polygons
from collections import OrderedDict
# Implantation interprétée sur les deux bandes, avec les vues 002, 005, 034 et 049.
S,N=-2.10,.99
G0,G1,G2=17.47,17.01,16.55
A0,A1,A2,A3=6.79,7.15,7.51,7.87
L=22.93
def socle(x,y):return ailes(x,y)+max(0,15.5-x)*.0091
def h_nef(x,y):
    # Retour au chant de la dernière pierre du Grand Degré, conservée à 80,08 m.
    return nef(x,y)
def lateral(j):
    return lambda x,y:bas(x,A0)+(nord(x,A3)-bas(x,A0))*j/4
def axial(j):
    return lambda x,y:bas(G0,y)+(nef(G2,y)-bas(G0,y))*j/3
def trace(coque):
    P=Polygon(coque)
    assert P.is_valid
    sud=Polygon([(15.56,-11),(22.96,-11),(22.96,-4.045),(21.83,-4.045),
       (21.83,-4.365),(17.30,-4.365),(17.30,S),(15.685,S)])
    nord_haut=Polygon([(15.78,N),(17.38,N),(17.38,2.895),(21.985,2.895),(21.985,2.60),
        (23.35,2.60),(23.35,4.41),(L,4.41),(L,9.69),(15.96,9.61)])
    # Bande haute au droit des traces de l’ancienne nef, saillies côté nord.
    file=union_all([box(-2,8.11,16.18,9.525),box(4.0,9.46,5.79,10.62),
       box(9.31,9.42,11.24,10.53),box(15.095,9.33,17.96,11.04),nord_haut])
    principal=[box(G1,S,G0,N),box(G2,S,G1,N)]
    passage=[box(L,v,24.78,w)for v,w in zip([A0,A1,A2],[A1,A2,A3])]
    bas_nord=union_all([box(-2,9.525,26,20),box(L,A3,26,11)])
    cour=union_all([box(-2,-12,16.34,9.525),box(16.30,S,G2,N)])
    # La réservation en creux commence au nu des deux retours.
    reste=set_precision(P,.0001)
    zones=OrderedDict()
    def place(n,poly,alt):
        nonlocal reste
        part=reste.intersection(set_precision(poly,.0001))
        part=union_all([g for g in get_parts(part)if g.area>.00005]).simplify(.00019)
        assert part.is_valid and part.area>.01,(n,part)
        reste=reste.difference(part)
        zones[n]=(orient_polygons(part),alt)
    place('S',sud,ailes);place('N',file,socle)
    for i,g in enumerate(principal,1):place('D'+str(i),g,axial(i))
    for i,g in enumerate(passage,1):place('M'+str(i),g,lateral(i))
    place('C',bas_nord,nord)
    place('P',cour,h_nef)
    place('B',P,bas)
    assert abs(sum(p.area for p,h in zones.values())-P.area)<.001 and reste.area<.001
    return zones
def contour(p,q):
    # Deux polygones d'origine, sans les anciens décrochements entre les volées.
    assert np.allclose(p[0,:2],[24.78,18.843],atol=.00003) and len(q)==59
    assert np.allclose(q[-6,:2],[22.79,-9.537],atol=.00003)
    return np.vstack([p[0,:2],p[1,:2],q[1:-5,:2],p[8:,:2]]).round(4)

