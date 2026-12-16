"""Les cinq fenêtres en ogive du Cellier."""
from tailleur import *
from reperes import *

def courbe(r,h,t):
    # Arc brisé tangent aux deux piédroits, hauteur h au-dessus de la naissance
    k=(h*h-r*r)/(2*r)
    a=math.acos(k/(k+r))*(1-abs(t))
    return math.copysign(max(0,(r+k)*cos(a)-k),t),(r+k)*sin(a)
def arcade(c,r,base,s,h):
    return Polygon([(c-r,base),(c+r,base)]+[(c+x,s+z) for x,z in [courbe(r,h,t) for t in progression(1,-1,32)]])
def contour(lot,mp,c,r,base,s,h,p,d,w,m):
    for signe in (-1,1):
        zs=pas(base,s,.36,.11)
        for z,Z in zip(zs,zs[1:]):
            a=uni(.025,.143)
            lot.prisme([[mp(c+signe*e,z1,u) for e,u in [(r,p),(r+w+a,p),(r+w+a,d),(r,d)]] for z1 in (z+.002,Z-.002)],m)
        for i in range(7):
            def g(t,r1,h1,k):
                x,z=courbe(r1,h1,t);return mp(c+x*signe,s+z,k)
            q=w+uni(.002,.044)
            lot.prisme([[g(t,R,H,u) for R,H,u in [(r,h,p),(r+q,h+q,p),(r+q,h+q,d),(r,h,d)]]
                        for t in progression(i/7+.0009,(i+1)/7-.0009,5)],m)
def verre(v,p,mp,r,d):
    # Résille de petits carreaux posés en losange, sans plan émissif.
    espace=arcade(0,r,2.508,6.092,.506)
    k=d-.159
    for i in range(-3,4):
        for j in range(28):
            x=i*.246+(j%2)*.123;z=2.456+j*.171
            vitre=shp.intersection(espace,Polygon([(x+.123,z),(x,z+.171),(x-.123,z),(x,z-.171)]),grid_size=.00001)
            if vitre.area<.00007:continue
            v.extrusion(vitre,mp,k-.0025,k+.0025,'v'+str(alea.choice((0,1,1,2,3))))
            p.extrusion(vitre.difference(vitre.buffer(-.0036,join_style='mitre')),mp,k-.006,k+.006,'plomb')
    for i in range(1,7):
        z=2.508+i*.595
        p.extrusion(rect(-r-.02,z-.015,r+.02,z+.015),mp,k-.027,k+.025,'fer')
    for x in [-r+.018,r-.018]:
        p.extrusion(rect(x-.018,2.496,x+.018,6.117),mp,k-.019,k+.019,'fer')
def ouverture(x):
    return arcade(x,1.148,1.368,5.182,1.932)
def fenetre(b,x,num,v,p):
    # Linteaux et piédroits du tableau extérieur au nu du mur existant.
    d=-N;r=.325
    mp=lambda u,z,k:(x+u,N+k,z)
    a=b.lot('Jour %d • archivolte et ébrasement'%num,.0024,2,'Fenêtres')
    contour(a,mp,0,1.148,1.368,5.182,1.932,-.021,.043,.135,'encad')
    def paroi(u,z,k,j=0):
        q=k/(d-.288)
        return mp(u*(1.148-.695*q+j),1.368+q*1.14+z*(3.814-.23*q),k)
    for signe in [-1,1]:
        for z,Z in zip(progression(0,1,12),progression(0,1,12)[1:]):
            a.prisme([[paroi(signe,y,k,j) for j,y in [(0,z+.0005),(.211,z+.0005),(.211,Z-.0005),(0,Z-.0005)]] for k in [0.,d-.288]],'embr')
        a.prisme([[paroi(signe,y,k,j) for j,y in [(.011,-.01),(.271,-.01),(.271,1.005),(.011,1.005)]] for k in [0.,d-.288]],'joint')
    for t,T in zip(progression(-1,1,14),progression(-1,1,14)[1:]):
        def pt(t,k,j):
            q=k/(d-.288)
            u,z=courbe(1.148-.695*q+j,1.932-1.27*q+j,t)
            return mp(u,5.182+.91*q+z,k)
        a.prisme([[pt(g,k,j) for k,j in [(0,0),(0,.19),(d-.288,.19),(d-.288,0)]] for g in progression(t,T,5)],'embr')
    # Appui montant vers la baie.
    a.prisme([[mp(u*w,z+h,k) for u,h in [(-1,0),(1,0),(1,-.174),(-1,-.174)]]
              for k,w,z in [(-.075,1.228,1.368),(.005,1.228,1.368),(d-.261,.489,2.527)]],'base')
    area=rect(-.804,2.209,.804,6.901)-arcade(0,r,2.508,6.092,.506)
    a.extrusion(area,mp,d-.294,d-.061,'embr')
    contour(a,mp,0,r,2.508,6.092,.506,d-.077,d+.063,.093,'arc')
    a.extrusion(rect(-.485,2.397,.485,2.521),mp,d-.287,d+.088,'arc')
    verre(v,p,mp,r,d)
def jours(b):
    v=b.lot('Vitrages • cinq lancettes',grp='Verre')
    p=b.lot('Plombs et barlotières',grp='Verre')
    for i,x in enumerate(JOURS,1):fenetre(b,x,i,v,p)
