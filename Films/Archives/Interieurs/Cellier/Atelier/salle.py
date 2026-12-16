"""Cellier de la Merveille. Sol, parements, seuils et serrurerie."""
from tailleur import *
from reperes import *
import jours,coques
class Ensemble:
    def __init__(self):self.liste=[]
    def lot(self,nom,bev=0,n=2,grp='Architecture'):
        a=Pierres(nom);self.liste.append((a,bev,n,grp));return a
def sol_et_murs(b):
    sols=b.lot('Dallage • bandes longitudinales',.0045,2,'Sol')
    forme=b.lot('Forme du dallage et extrados',grp='Sol')
    forme.bloc(O-.254,E+.21,S-.057,N+.085,-.125,-.013,'sable')
    forme.bloc(O-.06,E+.067,S-.04,N+.036,CLE+.19,CLE+.272,'joint')
    # Dalles rectangulaires visibles sur le cliché de René-Jacques (1952).
    y=pas(S-.032,N+.037,.533,.108)
    for i,(v,V) in enumerate(zip(y,y[1:])):
        x=pas(O-.074,E+.061,uni(.781,1.017),.206)
        for u,U in zip(x,x[1:]):
            h=uni(-.004,.003)
            sols.bloc(u+.003,U-.003,v+.003,V-.003,-.069,h,'pave')
    for nom,mp,u,v,face in [('Jardins',murx(O,-1),S-.026,N+.036,'O'),('Aumônerie',murx(E),S-.026,N+.036,'E'),
                            ('Nord',mury(N),O-.06,E+.064,'N'),('Midi',mury(S,-1),O-.053,E+.049,'S')]:
        a=b.lot(nom+' • mur enduit')
        p=b.lot(nom+' • arase',.002,2)
        surface=rect(u,-.06,v,CLE+.253)
        if face=='N':
            for c in JOURS:surface=surface-jours.ouverture(c)
            for c in [NICHES-.55,NICHES+.55]:
                surface=surface-rect(c-.35,.423,c+.35,2.587)
        if face=='O':
            surface=surface-ouest()-cintre(-3.654,2.142,.574)
        if face=='E':
            surface=surface-est()-cintre(-10.283,1.685,.545)
        a.extrusion(surface,mp,0,.073 if face in 'NE' else .26,'mur')
        # Plinthe et traces du cordon visible sur les vues anciennes.
        assises(p,None,mp,surface.intersection(rect(u,-.042,v,.351)),h=.429,w=.755,mat='base',jeu=.003,dep=-.027,pente=.002)
        if face in 'EO':
            p.extrusion(rect(u,3.922,v,4.027),mp,-.048,.018,'encad')
        for x,X in [(u,u+.487),(v-.487,v)]:
            for z,Z in zip(progression(0,H,14),progression(0,H,14)[1:]):
                p.extrusion(rect(x,z+.003,X,Z-.003),mp,uni(-.017,-.007),.041,'encad')
        if face=='S':
            for c in [AXES[1],AXES[3]]:
                for j in range(13):
                    p.extrusion(rect(c-.298,.334+j*.326,c+.298,.657+j*.326),mp,-.029,.041,'encad')
    for c in [NICHES-.55,NICHES+.55]:
        p=b.lot('Nord • placard en retrait',.005,2,'Passages')
        p.bloc(c-.371,c+.371,N+.674,N+.736,.39,2.61,'embr')
        for side in [-1,1]:
            x=c+side*.407
            p.bloc(x-.062,x+.062,N-.016,N+.691,.381,2.629,'encad')
        for z in [.362,2.587]:
            p.bloc(c-.467,c+.467,N-.046,N+.689,z,z+.079,'base')
def segment(c,r,h,f):
    return Polygon([(c-r,-.1),(c+r,-.1)]+[(c+r*q,h+f*(1-q*q)) for q in progression(1,-1,32)])
def ouest():return segment(PORTAIL,1.165,2.844,.407)
def est():return segment(AUM,.926,2.414,.335)
def arc(p,mp,c,r,h,f,d):
    for i in range(15):
        def a(t):
            z=h+f*(1-t*t)
            return [mp(c+t*(r+k),z+k*.972,u) for k,u in [(0,-.043),(.252,-.043),(.252,d),(0,d)]]
        p.prisme([a(t) for t in progression(-1+i*2/15+.001, -1+(i+1)*2/15-.001,4)],'arc')
    for sign in [-1,1]:
        zs=pas(-.053,h,.357)
        for z,Z in zip(zs,zs[1:]):
            p.prisme([[mp(c+sign*u,w,q) for u,q in [(r,-.038),(r+.251,-.038),(r+.251,d),(r,d)]] for w in (z+.002,Z-.002)],'encad')
    p.extrusion(segment(c,r+.207,h+.201,f)-segment(c,r,h,f),mp,.012,d+.002,'joint')
def huis(b):
    a=b.lot('Tableaux des deux portes',.0032,2,'Passages')
    arc(a,murx(E),AUM,.926,2.414,.335,.421)
    arc(a,murx(O,-1),PORTAIL,1.165,2.844,.407,.684)
    a.extrusion(rect(AUM-1.012,-.071,AUM+1.012,.042),murx(E),-.04,.633,'base')
    a.extrusion(rect(PORTAIL-1.175,-.053,PORTAIL+1.175,.075),murx(O,-1),-.081,.761,'base')
    mp=murx(O,-1)
    p=b.lot('Jardins • deux vantaux de chêne',.003,2,'Menuiserie')
    f=b.lot('Jardins • pentures et verrous',.0018,2,'Menuiserie')
    p.extrusion(segment(PORTAIL,1.19,2.859,.42),mp,.573,.7,'noir')
    for i in range(14):
        x=PORTAIL-1.16+i*2.32/14
        p.extrusion(ouest()&rect(x+.003,.072,x+2.32/14-.003,3.261),mp,.488,.612,'bois')
    for s in [-1,1]:
        c=PORTAIL+s*.578
        for z in [.486,1.883,2.589]:
            p.extrusion(rect(c-.562,z-.067,c+.561,z+.067),mp,.432,.492,'brun')
            f.extrusion(rect(c-.486,z-.034,c+.486,z+.034),mp,.417,.435,'fer')
            for x in progression(c-.461,c+.458,5):
                f.barre(mp(x,z,.402),mp(x,z,.425),.014,'fer')
        u=c-s*.387
        f.extrusion(rect(u-.08,1.105,u+.08,1.402),mp,.461,.499,'fer')
        f.tore(mp(u,1.213,.428),(0,1,0),(0,0,1),.082,.096,.013,'fer',24)
        f.barre(mp(u,1.307,.421),mp(u,1.307,.486),.018,'fer')
    # Retour des deux vantaux superposés, utilisé uniquement dans les scènes
    # du Mont qui conservent la porte de l'Aumônerie fermée.
    ferme=b.lot('Retour des vantaux de l’Aumônerie',.002,2,'Porte fermée')
    for i in range(11):
        y=AUM-1.+i*2/11
        for z,Z in [(.036,1.358),(1.368,2.892)]:
            ferme.extrusion(rect(y+.003,z,y+.179,Z),murx(E),.254,.301,'bois')
    for z in [.421,1.04,1.773,2.214]:
        ferme.extrusion(rect(AUM-.911,z-.042,AUM+.911,z+.042),murx(E),.222,.26,'fer')
    # Baie aveugle au revers de l'ancienne liaison et départ de l'escalier.
    for fonction,c,mp,h,r,d in [('Niche orientale',-10.283,murx(E),1.685,.545,.402),
                              ('Vers les Chevaliers',-3.654,murx(O,-1),2.142,.574,1.368)]:
        g=b.lot(fonction,.0035,2,'Passages')
        claveaux(g,mp,c,h,r,.166,-.027,d,11,'encad',.002,0)
        g.extrusion(cintre(c,h,r+.147)-cintre(c,h,r),mp,.012,d+.01,'joint')
        g.extrusion(cintre(c,h,r+.059),mp,d-.034,d+.055,'embr')
        if c<-8:
            g.extrusion(rect(c-r-.036,-.043,c+r+.036,.218),mp,-.069,d,'base')
        else:
            for j in range(5):
                t=-.032+j*.265
                g.extrusion(rect(c-r,-.101,c+r,(j+1)*.149),mp,t,t+.286,'granit')
                g.extrusion(rect(c-r,(j+1)*.149-.055,c+r,(j+1)*.149+.002),mp,t-.031,t+.246,'fut')
    # Reprise verticale visible sur les clichés vers l'Aumônerie.
    for j in range(17):
        u=-8.535
        a.extrusion(rect(u-.391,.348+j*.348,u+.391,.692+j*.348),murx(E),-.056,.018,'encad')
def luminaires(b):
    lot=b.lot('Trois suspensions • fer bruni',.002,2,'Menuiserie')
    for x in FOYERS:
        y=-8.515;z=7.105
        lot.bloc(x-.46,x+.46,y-.38,y+.38,z,z+.088,'fer')
        for s in (-1,1):
            for t in (-1,1):
                u=x+s*.383;v=y+t*.322
                lot.barre((u,v,z+.068),(u,v,7.994),.008,'fer',8)
                lot.barre((u,v,z-.052),(u,v,z+.053),.078,'fer',20)
                lot.barre((u,v,z-.057),(u,v,z),.064,'verrine',20)
def dresser(b):
    sol_et_murs(b);coques.voutes(b);coques.appuis(b);jours.jours(b);huis(b);luminaires(b)
