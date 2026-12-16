"""Voûtes d'arêtes ogivales. Les cylindres se rencontrent sur les diagonales.
Chaque quartier reprend la même courbe d'arête normalisée, y compris pour une
travée légèrement oblongue. Il n'y a pas de nervure appliquée sous l'arête.
"""
from tailleur import *
from reperes import AXES,R,H,CLE
def quartier(lot,x0,x1,y0,y1,direction):
    u=(x1-x0)*.5;v=(y1-y0)*.5
    z=CLE-H
    demi=R/2
    dec=(z*z-demi*demi)/(2*demi)
    rayon=demi+dec
    angle=math.acos(dec/rayon)
    # Densité plus élevée près de la naissance presque verticale.
    verts=[];faces=[]
    def coord(a,b,h,diagonale):
        for _ in range(direction):a,b=-b,a
        # Les naissances ont la largeur d'un sommier, et non d'un point.
        # L'intrados au droit des murs reste aligné sur le culot.
        if diagonale or direction%2==0:a*=1-(.428 if 0 < (x0 if a<0 else x1) < AXES[-1] else .186)/u
        if diagonale or direction%2==1:b*=1-(.428 if (y0 if b<0 else y1)==0 else .189)/v
        return x0+u*(1+a),y0+v*(1+b),h
    lignes=[]
    for j in range(-32,33):
        t=angle*(1-abs(j)/32)
        a=(rayon*cos(t)-dec)/demi
        if not j:a=0.
        h=H+rayon*sin(t)
        if abs(j)==32:a=1.
        row=[]
        for k,b in enumerate([a,1.]):
            row.append(len(verts));verts.append(coord(-a if j<0 else a,b,h,k==0))
        lignes.append(row)
    n=len(verts)
    verts+= [(x,y,z+.203) for x,y,z in verts]
    for l,r in zip(lignes,lignes[1:]):
        f=l+r[::-1];faces.extend([f,[i+n for i in reversed(f)]])
    tour=[l[0] for l in lignes]+[l[1] for l in reversed(lignes[1:-1])]
    for a,b in zip(tour,tour[1:]+tour[:1]):faces.append((a,b,b+n,a+n))
    lot.piece(verts,faces,'chaux' ,(1.,1.,1.,1.))
def voutes(b):
    for i,(x,X) in enumerate(zip(AXES,AXES[1:])):
        p=b.lot('Travée %d • quartiers d’arêtes'%(i+1),grp='Voûtes')
        for y in [-R,0.]:
            for k in range(4):quartier(p,x,X,y,y+R,k)
def cercle(x,y,z,r,n=64,q=0):
    # q=1 donne le tracé carré du tailloir, q=0 le fût circulaire.
    return [(x+r*cos(t)/(1-q+q*max(abs(sin(t)),abs(cos(t)))),
             y+r*sin(t)/(1-q+q*max(abs(sin(t)),abs(cos(t)))),z) for t in progression(0,tau,n)[:-1]]
def profil(p,x,y,profil,mat):
    p.prisme([cercle(x,y,z,r,64,q) for z,r,q in profil],mat)
def appuis(b):
    p=b.lot('Culs-de-lampe • retombées',.004,3,grp='Supports')
    for i,x in enumerate(AXES[1:-1]):
        s=b.lot('Pile %d • plinthe et socle'%(i+1),.007,3,grp='Supports')
        a=b.lot('Pile %d • tambours et chapiteau'%(i+1),.0027,2,grp='Supports')
        s.bloc(x-.608,x+.608,-.608,.608,-.072,.288,'granit')
        profil(s,x,0,[(.283,.601,1),(.385,.601,1),(.479,.493,1)],'base')
        profil(s,x,0,[(.476,.494,1),(.573,.494,1),(.589,.482,1)],'base')
        profil(a,x,0,[(.584,.438,0),(.601,.461,0),(.626,.481,0),(.657,.483,0),(.7,.455,0),(.72,.407,0),
                       (.74,.407,0),(.755,.425,0),(.78,.426,0),(.793,.394,0)],'base')
        a.barre((x,0,.773),(x,0,3.361),.387,'joint',64)
        niveaux=progression(.79,3.329,6)
        for j,(z,Z) in enumerate(zip(niveaux,niveaux[1:])):
            r=.396+uni(-.002,.002)
            profil(a,x,0,[(z+.002,r-.002,0),(z+.006,r,0),(Z-.006,r,0),(Z-.002,r-.002,0)],'fut')
        profil(a,x,0,[(3.326,.392,0),(3.342,.425,0),(3.363,.427,0),(3.381,.398,0),
                       (3.43,.4,0),(3.49,.405,.09),(3.55,.423,.37),(3.61,.454,.73),
                       (3.659,.477,.969),(3.675,.484,1)],'chap')
        profil(a,x,0,[(3.67,.492,1),(3.728,.492,1),(3.795,.551,1),(H+.006,.551,1)],'chap')
        for sign in [-1,1]:
            # Les demi-tailloirs au mur s'amortissent sur un culot concave.
            for z,w,d in [(3.493,.297,.056),(3.578,.319,.071),(3.662,.379,.121),(3.736,.445,.202),(3.795,.49,.24),(H,.49,.24)]:
                if z==3.493:lits=[]
                lits.append([(x+i*w,sign*(R-j),z) for i,j in [(-1,-.04),(1,-.04),(1,d),(-1,d)]])
            p.prisme(lits,'chap')
            for z,w,d,h in [(3.657,.399,.141,.041),(3.784,.504,.259,.072)]:
                p.bloc(x-w,x+w,min(sign*(R-d),sign*(R+.012)),max(sign*(R-d),sign*(R+.012)),z,z+h,'chap')
    for x,dir in [(0,1),(AXES[-1],-1)]:
        p.prisme([[(x+j*dir,i*w,z) for i,j in [(-1,-.033),(1,-.033),(1,d),(-1,d)]]
                  for z,w,d in [(3.46,.335,.021),(3.59,.353,.069),(3.716,.435,.185),(3.775,.509,.253),(H,.509,.253)]],'chap')

