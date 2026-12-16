"""Aumônerie. Enveloppe, portails et échappées."""
from tailleur import *
from reperes import *
import jours,coques
class Ensemble:
    def __init__(self):self.liste=[]
    def lot(self,nom,bev=0,n=2,grp='Architecture'):
        a=Pierres(nom);self.liste.append((a,bev,n,grp));return a
def parement(b):
    sols=b.lot('Dallage • calepinage en bandes',.0038,2,'Sol')
    lits=b.lot('Forme du dallage',grp='Sol')
    lits.bloc(-1.92,L+.19,-R-.155,R+.116,-.113,-.011,'sable')
    rng=random.Random(128)
    ys=pas(-R-.075,R+.075,.577,.172)
    for y,Y in zip(ys,ys[1:]):
        xs=pas(-.093,L+.08,uni(.688,.92),.259)
        for x,X in zip(xs,xs[1:]):
            z=rng.uniform(-.004,.002)
            sols.bloc(x+.003,X-.003,y+.003,Y-.003,-.071,z,'pave')
    for titre,mp,u,v,face in [('Nord',mury(R),-.11,L+.083,'N'),('Pignon oriental',murx(L),-R-.049,R+.102,'E'),
                              ('Sud',mury(-R,-1),-.09,L+.081,'S'),('Vers le Cellier',murx(0,-1),-R-.05,R+.04,'O')]:
        a=b.lot(titre+' • enduit sur moellons')
        area=rect(u,-.12,v,7.228)
        for f in FENETRES:
            if face==f[0]:area=area-jours.ouverture(f)
        if face=='S':area=area-cintre(ENTREE,2.122,.852)
        if face=='O':
            area=area-cintre(CELLIER,2.202,1.116)-cintre(3.866,3.119,.599)-cintre(2.932,4.416,.291,3.46)
        # Dernière travée aveugle du côté de l'escalier, repoussée à la 3e
        # travée dans le master, au droit du contrefort plein.
        a.extrusion(area,mp,0,.045 if face in 'NE' else .232,'mur')
        if face in 'SO':
            plinthe=b.lot(titre+' • arase au pied du mur',.002)
            zone=area.intersection(rect(u,-.028,v,.302))
            assises(plinthe,None,mp,zone,h=.326,w=.706,mat='base',dep=-.023,jeu=.004,pente=.003)
        if face=='S':
            # Arase longitudinale sur le cliché ND 138.
            l=b.lot('Cordon du mur méridional',.004,2)
            for x,X in zip(AXES,AXES[1:]):
                l.bloc(x+.002,X-.002,-R-.055,-R+.061,3.066,3.144,'encad')
    # Le plafond structurel est au-dessus des arêtes, sous le niveau des Hôtes.
    lits.bloc(-.111,L+.069,-R-.091,R+.06,CLE+.194,CLE+.287,'joint')
def fermeture(b,mp,c,w,z,r,d,nom,double):
    lot=b.lot(nom+' • arc et tableaux',.004,2,'Passages')
    p=b.lot(nom+' • vantaux',.003,3,'Menuiserie')
    f=b.lot(nom+' • ferrures',.0015,2,'Menuiserie')
    cle=cintre(c,z,r)
    claveaux(lot,mp,c,z,r,.284,-.056,d+.04,15,'encad',.002,0)
    lot.extrusion(cintre(c,z,r+.234)-cle,mp,.015,d+.042,'joint')
    # Dormants, double feuillure et seuil.
    for i in range(2):
        rr=r-.092-i*.073
        claveaux(lot,mp,c,z,rr,.115,d-.461+i*.244,d-.178+i*.22,13,'arc',.002,0)
        lot.extrusion(cintre(c,z,rr+.105)-cintre(c,z,rr),mp,d-.435+i*.244,d-.173+i*.22,'joint')
    lot.extrusion(rect(c-r,-.072,c+r,.048),mp,-.085,d+.315,'base')
    lot.extrusion(cintre(c,z,r+.042),mp,d+.036,d+.153,'noir')
    def planche(l,x,X,h,H,q,Q,mat):
        geom=cintre(c,z,r-.121,0).intersection(rect(c+x,h,c+X,H))
        l.extrusion(geom,mp,d+q,d+Q,mat)
    for i in range(12):
        x,X=[(k/6-1)*w for k in (i,i+1)]
        for h,H in ([(.056,1.358),(1.37,3.38)] if double else [(.049,3.15)]):
            planche(p,x+.003,X-.003,h,H,-.069,.04,'bois')
    for h in ([.298,1.134,1.612,2.39] if double else [.323,1.08,1.951]):
        for cote in [-1,1]:
            x0=(w-.078)*cote
            x1=(w*.317)*cote
            planche(f,min(x0,x1)-.085,max(x0,x1)+.085,h-.035,h+.035,-.092,-.064,'fer')
            f.barre(mp(c+x0,h-.095,d-.092),mp(c+x0,h+.095,d-.092),.027,'fer')
            for j in range(4):
                xx=c+x0+(x1-x0)*j/3
                f.barre(mp(xx,h,d-.087),mp(xx,h,d-.105),.014,'fer',8)
    if double:
        for h in [.74,1.969]:
            lot.extrusion(rect(c-w-.211,h-.14,c+w+.211,h+.14),mp,d-.477,d-.471,'noir')
            p.extrusion(rect(c-w-.218,h-.082,c+w+.218,h+.087),mp,d-.532,d-.364,'brun')
            for e in [-1,1]:
                X=c+e*.654
                f.extrusion(rect(X-.032,h-.12,X+.032,h+.12),mp,d-.547,d-.523,'fer')
    else:
        for x in [-.345,.345]:
            f.tore(mp(c+x,1.336,d-.099),V(mp(1,0,0))-V(mp(0,0,0)),(0,0,1),.081,.091,.012,'fer',32)
            f.barre(mp(c+x,1.425,d-.132),mp(c+x,1.425,d-.053),.029,'fer')
        planche(p,-.025,.025,.038,2.956,-.082,-.052,'brun')
def passages(b):
    fermeture(b,murx(0,-1),CELLIER,.963,2.202,1.116,1.472,'Cellier',True)
    fermeture(b,mury(-R,-1),ENTREE,.708,2.122,.852,1.093,'Porche sud',False)
    e=b.lot('Départ du degré nord-ouest',.005,3,'Passages')
    mp=murx(0,-1)
    claveaux(e,mp,3.866,3.119,.599,.216,-.044,1.68,11,'encad',.002,0)
    e.extrusion(cintre(3.866,3.119,.786)-cintre(3.866,3.119,.599),mp,.02,1.827,'joint')
    for j in range(9):
        x=.906-.285*j
        e.bloc(x-.294,x+.015,3.272,4.459,-.032,(j+1)*.164,'base')
        e.bloc(x-.281,x+.034,3.27,4.461,(j+1)*.164-.055,(j+1)*.164+.003,'fut')
    e.extrusion(cintre(3.866,3.119,.668,.025),mp,1.607,1.721,'mur')
    e.extrusion(rect(3.091,1.44,4.656,1.474),mp,1.339,1.674,'fut')
    claveaux(e,mp,2.932,4.416,.291,.154,-.026,.648,9,'encad',.002,3.46)
    e.extrusion(cintre(2.932,4.416,.399,3.456),mp,.603,.712,'brun')
    for x in [2.77,2.93,3.09]:e.barre(mp(x,3.444,.116),mp(x,4.69,.116),.011,'fer')
def dresser(b):
    parement(b);coques.voutes(b);coques.appuis(b);jours.jours(b);passages(b)
