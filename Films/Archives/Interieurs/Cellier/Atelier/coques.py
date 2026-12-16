"""Voûtes d'arêtes ogivales. Les cylindres se rencontrent sur les diagonales.
Chaque quartier reprend la même courbe d'arête normalisée, y compris pour une
travée légèrement oblongue. Il n'y a pas de nervure appliquée sous l'arête.
"""
from tailleur import *
from reperes import *
def quartier(lot,x0,x1,y0,y1,direction):
    u=(x1-x0)*.5;v=(y1-y0)*.5
    z=CLE-H
    demi=2.215
    dec=(z*z-demi*demi)/(2*demi)
    rayon=demi+dec
    angle=math.acos(dec/rayon)
    # Densité plus élevée près de la naissance presque verticale.
    verts=[];faces=[]
    def coord(a,b,h,diagonale):
        for _ in range(direction):a,b=-b,a
        # Les naissances ont la largeur d'un sommier, et non d'un point.
        # L'intrados au droit des murs reste aligné sur le culot.
        if diagonale or direction%2==0:a*=1-(.422 if O < (x0 if a<0 else x1) < E else .184)/u
        if diagonale or direction%2==1:b*=1-(.432 if S < (y0 if b<0 else y1) < N else .184)/v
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
        for y,Y in zip(RANGS,RANGS[1:]):
            for k in range(4):quartier(p,x,X,y,Y,k)
def carre(p,x,y,etages,m):
    p.prisme([[(x+dx*r,y+dy*r,z) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,r in etages],m)
def pilier(b,x,y,i,j):
    # Plinthe à un ressaut, chanfrein de dégagement et sommier très simple.
    p=b.lot('Pile %s %d • plinthe et assises'%(('sud','nord')[j],i),.0036,3,'Supports')
    carre(p,x,y,[(-.06,.619),(.271,.619),(.329,.605),(.405,.527),(.423,.506)],'base')
    carre(p,x,y,[(.414,.511),(.488,.511),(.547,.466)],'granit')
    p.bloc(x-.448,x+.448,y-.448,y+.448,.516,.45+4.19,'joint')
    # Répartition des joints en lits alternés, visibles sous le badigeon.
    niveaux=progression(.543,H-.136,11)
    for k,(z,Z) in enumerate(zip(niveaux,niveaux[1:])):
        w=.468+uni(-.002,.003);a=uni(-.099,.114)
        if k%4==1 or k%4==3:
            for g,d in [(-w,a-.002),(a+.002,w)]:
                r=(g,d,-w,w) if k%4==1 else (-w,w,g,d)
                p.bloc(x+r[0],x+r[1],y+r[2],y+r[3],z+.0019,Z-.0021,'fut')
        else:
            carre(p,x,y,[(z+.002,w),(Z-.002,w)],'fut' if k>0 else 'base')
    carre(p,x,y,[(H-.143,.478),(H-.111,.494),(H-.076,.546),(H-.016,.546),(H+.006,.525)],'chap')
    # Ligne du renfort ancien, conservée sobrement dans le traitement des pierres.
    carre(p,x,y,[(H-.984,.472),(H-.967,.48),(H-.918,.48),(H-.909,.472)],'bande')
def culot(p,mp,c):
    p.prisme([[mp(c+u,d,w) for u,w in [(-a,-.028),(a,-.028),(a,r),(-a,r)]] for d,a,r in
        [(H-.451,.28,.004),(H-.341,.306,.034),(H-.199,.407,.123),(H-.108,.455,.193),(H-.071,.491,.225),(H+.009,.491,.225)]],'chap')
def appuis(b):
    p=b.lot('Naissances • consoles des murs',.005,2,'Supports')
    for i,x in enumerate(AXES[1:-1],1):
        for j,y in enumerate(RANGS[1:-1]):pilier(b,x,y,i,j)
        for mp in [mury(S),mury(N,-1)]:culot(p,mp,x)
    for y in RANGS[1:-1]:
        for mp in [murx(O),murx(E,-1)]:culot(p,mp,y)
