"""Saint-Étienne. Quatre croisées barlongues. Tracé des épures et profils des ogives."""
from tailleur import *
from reperes import L,R
H=3.053
Z=6.13
TR=[0.,3.002,6.236,9.308,L]
# Deux arcs proches du plein cintre, très légèrement brisés aux clefs.
def courbe(t,b=.155):
    return sqrt(max(0.,1-((1-t+b)/(1+b))**2))*((1+b)/sqrt(1+2*b))
def formeret(t,grand):
    return H+((Z-H-.034) if grand else 2.22)*courbe(t,.215 if grand else .36)
def cote(gauche,droite,grand):
    return Polygon([gauche,droite]+[(gauche[0]+(droite[0]-gauche[0])*p,formeret(min(2*p,2-2*p),grand)+.162) for p in progression(1.,0.,64)])
def panneaux(lot,a,b):
    """Deux demi-voûtains réunis sur une ligne de faîte.
    Chaque arête commune monte exactement sur le lit de l'ogive."""
    coins=[V((a,-R)),V((b,-R)),V((b,R)),V((a,R))]
    m=V(((a+b)*.5,0))
    for j in range(4):
        u,v=coins[j],coins[(j+1)%4]
        grand=j%2
        f=[];pts=[]
        N=28
        for i in range(N+1):
            k=N-i
            t=1-cos(.5*pi*i/N)
            index=len(pts)
            for n in range(2*k+1):
                p=n/(2*k) if k else .5
                xy=m.lerp(u.lerp(v,p),1-t)
                h=min(1.,t+(1-t)*(1-abs(p*2-1)))
                mix=t/max(h,1e-12)
                cle=H+(Z-H)*courbe(h,.15)
                rive=formeret(h,grand)
                h=cle+(rive-cle)*(1.-mix)**.82*((1-t)**.64)
                h+=.035*sin(pi*t)*(1.-mix)
                pts.append((*xy,h))
                if n<2*k and k>0:
                    w=index+n;r=w+2*k+1
                    if n<k:
                        f.append((w,w+1,r))
                        if n<k-1:f.append((w+1,r+1,r))
                    else:
                        f.append((w,w+1,r-1))
                        if n>k:f.append((w,r-1,r-2))
        # Coque close à 12 cm de l'intrados. Respect des arêtes partagées.
        compte={}
        for tri in f:
            for x,y in zip(tri,tri[1:]+tri[:1]):
                if (y,x) in compte:del compte[y,x]
                else:compte[x,y]=1
        d=len(pts)
        assert len(compte)==4*N,len(compte)
        lot.piece(pts+[(x,y,z+.123) for x,y,z in pts],f+[tuple(j+d for j in reversed(g)) for g in f]+[(y,x,x+d,y+d) for x,y in compte],'chaux')
# Profil à tore d'amande bordé de deux petits filets. Unités métriques.
DEM=[(0,-.155),(.029,-.15),(.047,-.138),(.057,-.12),(.058,-.103),(.05,-.087),(.039,-.077),(.041,-.064),(.053,-.056),(.063,-.058),(.071,-.071),(.082,-.075),(.093,-.069),(.096,-.056),(.094,-.048),(.083,-.035),(.076,-.022),(.082,-.012),(.111,-.007),(.119,.003),(.119,.127)]
def nervure(m,lit,A,B,h,b=.15,e=1):
    """Demi-arc appareillé du culot à la clef, le long de sa normale."""
    A=V((*A,H));B=V((*B,H));X=B-A;D=X.length;X.normalize()
    Y=V((-X.y,X.x,0));Z0=V((0,0,1))
    a=math.acos(b/(1+b));r=D*(1+b);dz=(h-H)*(1+b)/sqrt(1+2*b)
    def point(t):
        o=A+X*(r*(1-cos(t)))+Z0*(dz*sin(t))
        n=(-X*(dz*cos(t))+Z0*(r*sin(t))).normalized()
        return o,n
    def profil(t,k):
        o,n=point(t)
        return [o+Y*(w*k*e)+n*(d*k*e) for w,d in DEM+[(-w,z) for w,z in DEM[:0:-1]]]
    # Le joint forme une âme continue sous les pierres de taille.
    lit.prisme([profil(t,.952) for t in progression(.0001,a,38)],'joint')
    bornes=pas(0.,a,.386/r,.117)
    for u,v in zip(bornes,bornes[1:]):
        k=uni(.987,1.009)
        m.prisme([profil(t,k) for t in progression(u+.0036/r,v-.0036/r,4)],'arc')
def tournee(m,x,y,prof,mat='arc',n=32):
    m.prisme([[(x+r*cos(t),y+r*sin(t),z) for t in progression(0,tau,n)[:-1]] for z,r in prof],mat)
def batir(B):
    voile=B.lot('Seize voûtains • chaux sur les quatre croisées')
    arc=B.lot('Nervures • tores, gorges et filets')
    fond=B.lot('Mortier des nervures')
    cor=B.lot('Clefs et culs-de-lampe tournés',.0018,1)
    fut=B.lot('Corbeilles et supports du midi',.0033,2)
    for a,b in zip(TR,TR[1:]):
        panneaux(voile,a,b)
        x=(a+b)/2.
        for y in (-R,R):
            for i in (a,b):
                nervure(arc,fond,(i,y),(x,0),Z)
                nervure(arc,fond,(i,y),((a+b)/2,y),H+2.22,.36,.756)
        tournee(cor,x,0,[(Z-.232,.036),(Z-.217,.079),(Z-.188,.113),(Z-.178,.136),(Z-.162,.144),(Z-.134,.135),(Z-.116,.157),(Z+.026,.157)])
        for k in range(8):
            p=k*pi/4
            cor.barre((x+.024*cos(p),.024*sin(p),Z-.227),(x+.097*cos(p),.097*sin(p),Z-.197),.019,'arc',8)
    for i,x in enumerate(TR):
        for s in (-1,1):
            y=s*R
            nervure(arc,fond,(x,y),(x,0),Z-.034,.215,1.071)
            y-=s*.086
            x0=min(L-.082,max(.082,x))
            tournee(cor,x0,y,[(H-.369,.085),(H-.356,.121),(H-.322,.135),(H-.305,.124),(H-.283,.122),(H-.19,.167),(H-.142,.197),(H-.121,.202),(H-.085,.19),(H-.065,.215),(H-.037,.229),(H+.016,.229),(H+.027,.221)])
            tournee(cor,x0,y,[(H-.427,.052),(H-.407,.088),(H-.379,.102),(H-.352,.096)])
            if s<0 and 0<i<4:
                tournee(fut,x,y,[(-.02,.222),(.115,.222),(.165,.175),(.255,.175),(.277,.159),(.31,.157),(.352,.12)],n=8)
                for z,h in zip(progression(.346,H-.297,5),progression(.346,H-.297,5)[1:]):
                    tournee(fut,x,y,[(z,.118),(h-.003,.118)],n=22)
                tournee(fut,x,y,[(H-.382,.119),(H-.353,.14),(H-.332,.14),(H-.324,.122)])
