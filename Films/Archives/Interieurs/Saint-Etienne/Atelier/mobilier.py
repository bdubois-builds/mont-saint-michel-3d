"""Mobilier actuel, marches et ferronneries d'après les vues 014 à 021 et wce076 à 272."""
from chapelle import *
from ogives import tournee
def autel(B):
    b=B.lot('Table de l’autel et marche de granit',.0064,3,'Mobilier')
    a=B.lot('Maçonnerie de l’autel',0,1,'Mobilier')
    h=B.lot('Alpha, oméga et croix',.0018,2,'Mobilier')
    c=.196;x=11.236;y=c
    # Emmarchement à trois rangs. La face orientale de la table porte le pied de la croix.
    for j in range(4):
        X=x-1.156+.41*j
        p=[-.665,-.243,.27,.665] if j%2==0 else [-.665,-.442,.019,.47,.665]
        for i,k in zip(p,p[1:]):b.bloc(X,X+.405,c+i+.003,c+k-.002,-.063,.218,'arc')
    a.bloc(x-.362,x+.356,c-.551,c+.551,.201,1.117,'joint')
    for s in [-1,1]:
        assises(a,None,murx(x+s*.357,-s),rect(c-.558,.209,c+.558,1.112),.104,.19,'moellon',jeu=.006,dep=-.012,pente=.004)
        assises(a,None,mury(c+s*.541,-s),rect(x-.348,.204,x+.348,1.136),.106,.171,'moellon',jeu=.006,dep=-.013,pente=.003)
    b.prisme([[(x+w*i,y+r*j,z) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]] for z,w,r in [(1.085,.401,.578),(1.146,.48,.652),(1.242,.48,.652)]],'autel')
    # Signe A et Ω en métal, largeur et traverses reprises sur le gros plan wce247.
    def trait(l):
        for (u,z),(v,Z) in zip(l,l[1:]):
            h.barre((x-.39,c-u,z),(x-.39,c-v,Z),.0125,'bronze',10)
    trait([(-.282,.724),(-.229,.855),(-.112,.855),(-.063,.724)])
    trait([(-.253,.786),(-.094,.786)])
    trait([(-.246,.875),(-.103,.875)])
    trait([(.057,.718),(.127,.718),(.095,.803),(.133,.855),(.229,.855),(.275,.803),(.239,.718),(.306,.718)])
    trait([(.111,.875),(.248,.875)])
    # Croix de chêne à base carrée, portée par la table.
    b.bloc(x+.121,x+.325,c-.112,c+.112,1.241,1.444,'bois')
    h.bloc(x+.163,x+.266,c-.053,c+.053,1.408,3.382,'bois')
    h.bloc(x+.155,x+.272,c-.522,c+.522,2.995,3.09,'bois')
    for z in [1.403,3.042]:h.barre((x+.151,c,z),(x+.145,c,z),.015,'fer')
def garde(B):
    b=B.lot('Garde-corps • trémie ouest',.0036,2,'Mobilier')
    for i in range(3):
        x=.061+1.422*i;y=-1.611
        b.bloc(x-.047,x+.047,y-.048,y+.048,-.144,.892,'brun')
        tournee(b,x,y,[(.865,.067),(.889,.072),(.901,.06),(.916,.046),(.928,.055),(.96,.062),(.987,.058),(1.015,.028),(1.021,.013)],'brun',16)
    def pan(o,u,L,n):
        x,y=o;dx,dy=u
        def horiz(a,b1,h,z,w):
            b.bloc(x+dx*a-dy*w,x+dx*b1+dy*w,y+dy*a-dx*w,y+dy*b1+dx*w,h,z,'brun')
        for z,bh,w in [(.051,.12,.048),(.432,.094,.042),(.768,.101,.046),(.853,.032,.06)]:horiz(0,L,z,z+bh,w)
        for i in range(1,n):
            q=L*i/n;horiz(q-.021,q+.021,.154,.793,.022)
    pan((.04,-1.611),(1,0),2.861,24);pan((2.907,-2.612),(0,1),1.,8)
    # Portillon du passage sur le palier. La vue sur les rayons reste libre.
    d=B.lot('Portillon bas • palier du poulain',.0021,2,'Mobilier')
    for y in (SEUIL-.571,SEUIL+.573):
        d.bloc(L+.766,L+.839,y-.044,y+.044,NIVEAU,NIVEAU+.985,'brun')
        tournee(d,L+.802,y,[(NIVEAU+.975,.06),(NIVEAU+1.0,.058),(NIVEAU+1.031,.027)],'brun',14)
    for z in (.154,.774):d.bloc(L+.778,L+.828,SEUIL-.555,SEUIL+.56,NIVEAU+z,NIVEAU+z+.056,'brun')
    for i in range(-4,5):
        y=SEUIL+i*.113
        d.bloc(L+.789,L+.816,y-.015,y+.015,NIVEAU+.141,NIVEAU+.812,'brun')
def console(B):
    b=B.lot('Console de chêne • tablette et consoles forgées',.0028,2,'Mobilier')
    fer=B.lot('Deux porte-cierges en fer et coupelles',.001,2,'Métal')
    x=NICHE
    for u,v,z,Z in [(.284,.343,1.148,1.179),(.326,.384,1.174,1.213),(.356,.401,1.214,1.235),(.353,.418,1.233,1.265)]:
        b.bloc(x-u,x+u,R+.299-v,R+.347,z,Z,'bois')
    for s in (-1,1):
        dx=x+s*.224
        b.bloc(dx-.024,dx+.024,R+.029,R+.355,1.115,1.16,'brun')
        b.bloc(dx-.019,dx+.019,R+.278,R+.331,1.039,1.16,'fer')
        x0=x+s*.603;y=R+.003
        fer.bloc(x0-.032,x0+.032,R+.287,R+.355,1.203,1.275,'fer')
        fer.barre((x0,R+.322,1.243),(x0,R+.12,1.21),.0083,'fer')
        fer.barre((x0,R+.125,1.21),(x0,y-.037,1.232),.011,'fer')
        tournee(fer,x0,y,[(1.222,.016),(1.24,.022),(1.246,.049),(1.263,.062),(1.282,.07),(1.285,.062),(1.27,.048),(1.258,.034)],'fer')
        tournee(fer,x0,y,[(1.268,.044),(1.549,.045),(1.576,.045),(1.583,.038),(1.565,.029),(1.556,.006)],'cire')
        fer.barre((x0,y,1.556),(x0+.002,y,1.581),.0028,'noir')
def poser(B):
    autel(B);garde(B);console(B)
    import pieta
    pieta.tailler(B)
