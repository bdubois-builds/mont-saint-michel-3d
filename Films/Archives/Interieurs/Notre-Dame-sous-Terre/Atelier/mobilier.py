from appareil import *
from reperes import *
def autels(b):
    for i,(nom,c,X) in enumerate([('nord',CN,18.191),('sud',CS,18.536)]):
        p=b.lot('Autel '+nom,'Autels',.003)
        x=E+(.924 if i==0 else .989)
        p.bloc(x-.33,x+.33,c-.393,c+.393,.131,.241,'base')
        if i==0:
            # Assises plus massives, légèrement décalées, sous la table nord.
            p.bloc(x-.284,x+.278,c-.343,c+.343,.233,1.062,'joint')
            zs=pas(.242,1.052,.158,.068)
            for j,(z,Z) in enumerate(zip(zs,zs[1:])):
                xs=pas(c-.35,c+.35,.442,.221)
                for u,v in zip(xs,xs[1:]):
                    p.bloc(x-.29+uni(-.008,.004),x+.286,u+.004,v-.004,z+.005,Z-.004,'granit')
        else:
            # Les lits de pierre gris-bleu du sud sont noyés dans le mortier
            # et se poursuivent sur les retours, avec arêtes et joints décalés.
            p.bloc(x-.304,x+.304,c-.351,c+.351,.233,1.061,'joint')
            zs=pas(.245,1.052,.055,.21)
            for j,(z,Z) in enumerate(zip(zs,zs[1:])):
                for s in (-1,1):
                    for mp,a,bord in [(murx(x+s*.304,-s),c,.351),(mury(c+s*.351,-s),x,.299)]:
                        xs=pas(a-bord,a+bord,uni(.173,.369),.342)
                        for u,v in zip(xs,xs[1:]):
                            q=Polygon([(u+.003,z+.004),(v-.023,z+.004),(v-.005,z+.013),
                                       (v-.012,Z-.007),(u+.025,Z-.005),(u+.008,Z-.014)])
                            pierre(p,q,mp,uni(-.006,.002),'schiste',.006)
        p.bloc(x-.412,x+.417,c-.596,c+.596,1.049,1.136,'table')
        if not i:
            p.bloc(X-.093,X-.039,c-.514,c+.514,1.325,3.403,'bois')
            v=b.lot('Image peinte du chœur nord','Autels')
            v.piece([(X-.097,c+.508,1.331),(X-.097,c-.508,1.331),(X-.097,c-.508,3.399),(X-.097,c+.508,3.399)],[(0,1,2,3)],'peint',(1,1,1,1))
def uv(ob):
    # Vu depuis l’ouest le nord est à gauche du cadre.
    points=[(164,501),(263,496),(254,268),(158,266)]
    ma=ob.data
    uv=ma.uv_layers.new(name='Peinture sur le mur nord')
    for loop in ma.loops:
        x,y=points[loop.vertex_index];uv.data[loop.index].uv=x/505,1-y/759
def mobilier(b):
    autels(b)
    for tag,x,c,r,z,h in [('Sortie ouest',-.706,-1.874,1.176,0.,2.223),('Tribune nord',18.127,CN+.46,.471,4.069,5.212),
                           ('Tribune sud',18.462,CS+.516,.478,4.069,5.144)]:
        p=b.lot(tag+' • menuiserie','Bois et ferrures',.002)
        m=murx(x,-1 if x<0 else 1)
        if x<0:
            p.extrusion(cintre(c,h,1.231,z-.032),m,.084,.18,'granit')
            p.extrusion(rect(c-.865,z-.021,c+.865,z+2.388),m,.002,.095,'noir')
            mur(p,m,rect(c-1.29,-.041,c+1.29,3.56)-rect(c-.864,-.053,c+.864,2.386),.23,.38,'granit',.001,.18)
            r=.864;surf=rect(c-r,z,c+r,z+2.385)
        else:
            surf=cintre(c,h,r,z)
            voussure(p,m,c,h,r,.152,.07,'arc',-.046)
            p.extrusion(surf.buffer(.024),m,.002,.067,'noir')
        ys=progression(c-r,c+r,16 if x<0 else 8)
        for i,(a,B) in enumerate(zip(ys,ys[1:])):
            p.extrusion(rect(a+.003,z,B-.003,h+r+.019)&surf,m,-.044,.016,'bois')
        for hauteur in ([.367,1.269,2.114] if x<0 else [.283,.942]):
            for s in [1,-1]:
                u=c+s*.49*r
                p.extrusion(rect(u-.462*r,z+hauteur-.028,u+.462*r,z+hauteur+.028),m,-.068,-.043,'fer')
                for y in progression(u-.391*r,u+.391*r,4):
                    p.barre(m(y,z+hauteur,-.077),m(y,z+hauteur,-.057),.011,'fer')
                if abs(hauteur-1.269)<.04:
                    p.tore(m(c+s*.149,z+1.349,-.095),(0,1,0),(0,0,1),.072,.079,.012,'fer')
                    p.barre(m(c+s*.149,z+1.28,-.105),m(c+s*.149,z+1.28,-.018),.017,'fer')
    p=b.lot('Bancs bas de la nef sud','Bois et ferrures',.009)
    for x in [5.643,6.413,7.183,7.953,8.723]:
        p.bloc(x-.143,x+.143,-3.604,-1.319,.424,.487,'brun')
        for y in [-3.267,-1.636]:
            p.bloc(x-.102,x+.102,y-.035,y+.035,-.005,.431,'bois')
            p.bloc(x-.168,x+.168,y-.061,y+.061,-.002,.058,'brun')
        p.bloc(x-.021,x+.022,-3.268,-1.633,.216,.31,'bois')
    p=b.lot('Banquettes de l’entrée','Bois et ferrures',.007)
    for y in [-4.251,4.113]:
        p.bloc(.415,4.412,y-.182,y+.182,.397,.463,'brun')
        for x in [.642,2.465,4.159]:p.bloc(x-.142,x+.142,y-.146,y+.146,-.04,.412,'granit')
def sols(b):
    p=b.lot('Lit de pose du pavement','Sol')
    p.bloc(-.876,18.883,-5.045,4.791,-.154,-.013,'sable')
    for nom,u,v,l,r,z,k in [('Avant-nef',-.83,T,-4.542,4.4,0,.29),('Nef nord',T,E,.01,4.363,0,.164),('Nef sud',T,E,-4.416,.01,0,.157),('Chœur nord',E,18.22,1.24,3.51,.139,.123),('Chœur sud',E,18.563,-3.59,-1.24,.139,.117)]:
        p=b.lot(nom+' • pavement','Sol')
        ys=pas(l,r,k,.146)
        for y,Y in zip(ys,ys[1:]):
            xs=pas(u,v,(Y-y)*uni(1.201,1.69),.22)
            for x,X in zip(xs,xs[1:]):
                if u==T and x<D-.04 and y>-.664 and Y<2.347:continue
                h=z+uni(-.004,.004)
                # Les petits pavés ont des arêtes émoussées et des retraits inégaux.
                q=uni(.004,.019);a=uni(-.003,.003);w=uni(.003,.009)
                p.prisme([[(f,g,t) for f,g in [(x+i+q,y+i),(X-i-q,y+i),(X-i,y+i+q),(X-i,Y-i-q),(X-i-q,Y-i),(x+i+q,Y-i),(x+i,Y-i-q),(x+i,y+i+q)]] for i,t in [(.002,z-.043),(.003,h-.005),(w,h)]],'pave')
