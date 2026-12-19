"""Abbatiale, chapelles rayonnantes.
Les centres des jours sont ceux des verrières du projet. Les appuis proviennent des corbeaux et des arcs-boutants modélisés.
L’épaisseur, les fruitages et les retraits intermédiaires sont restitués."""
from taille import *
import json
cotes=json.loads((D/'Mesures/baies.json').read_text())
def faces():
    r=[]
    for j in range(1498,1507):
        for x,y,a,b,w,d,l,u in cotes[str(j)][::-1]:
            e=np.array([a,b]);n=np.array([-b,a])
            c=np.array([x,y])+e*d
            r.append((c+n*l,c+n*u,e,c,w,j))
    return r
def cadre(a,b):
    p,L=repere(a,b)
    return (lambda q:monde(p(q))),L
def profil(t,z,bords,m):
    # Larmier à cavet et cornet. bords = (hauteur, largeur, épaisseur, déport).
    t.anneaux([[(x,y,z+h)for x,y in [(-u,-p),(u,-p),(u,d),(-u,d)]]for h,u,p,d in bords],m)
def blond():
    return R.choice(['ter3','ter3','ter1','ter1','ter4','ter4','ter7','ter7'])
def ceinture(lots):
    limites=faces()
    # Du nu extérieur de la crypte à la naissance des allèges.
    # Entre deux facettes, le chanfrein est un pan entier, indépendant des baies.
    for i,(a,b,e,c,w,j)in enumerate(limites):
        def socle(a,b,jour,intervalle=False):
            p,L=cadre(a,b)
            o=Lot();l=Lot()
            # Côté chapelles, le mur existant commence à 80,04. Le cordon porte sur l’allège de la fenêtre.
            parement(o,L,75.091,80.076,h=.283,pas=.608,ep=.705,mat=blond,nu=.026)
            if intervalle:parement(o,L,80.066,89.961,h=.287,pas=.593,ep=.49,mat=blond,nu=.025)
            else:
                h=80.073
                for k in range(5):
                    t=80.073+(k+1)*.242
                    o.rang(0,L,h,t,-.028,.024,.58,blond,.004)
                    h=t
            for z,Z,dep,mat in [(75.064,75.233,.07,rive),(77.44,77.666,.102,rive),(81.211,81.34,.076,blond),(81.334,81.424,.171,rive),(81.423,81.496,.135,blond),(82.591,82.679,.064,rive),(89.49,89.607,.121,blond),(89.603,89.741,.174,rive),(89.742,89.919,.217,blond)]:
                for r,t in coupe(-.019,L+.019,.719):
                    l.bloc(r+.002,t-.002,z,Z,-.079,dep,mat(),.008,.008)
            for k in range(max(1,round(L/.35))):
                x=(k+.5)*L/max(1,round(L/.35))
                l.bloc(x-.06,x+.06,89.383,89.505,-.025,.083,blond(),.012,.006)
            if jour:
                centre=np.linalg.norm(c-a)
                g=centre-w/2-.027;d=centre+w/2+.027
                # Appui et larmier sur le registre inférieur de la baie.
                l.bloc(g-.053,d+.053,82.688,82.793,-.16,.082,blond(),.012,.003)
            lots.ajouter('Chevet • Assises entre crypte et chapelles',o,p)
            lots.ajouter('Chevet • Appuis, cordons et modillons',l,p)
        socle(a,b,True)
        if i<len(limites)-1:
            f=limites[i+1][1]
            if np.linalg.norm(a-f)>.034:socle(f,a,False,True)
    # Les extrémités sont tournées vers le transept.
    for a,b in [(limites[0][1],np.array([9.48,13.017])),(np.array([9.468,-13.774]),limites[-1][0])]:
        p,L=cadre(a,b);o=Lot()
        parement(o,L,75.091,89.961,ep=.44,h=.294,pas=.578,mat=blond)
        lots.ajouter('Chevet • Assises entre crypte et chapelles',o,p)

def piliers(lots):
    # Numérotation des facettes du nord au sud. Le départ est le joint entre deux jours.
    f=faces()
    def joint(i):
        if i==-1:return f[0][1]
        if i==len(f)-1:return f[-1][0]
        return (f[i][0]+f[i+1][1])/2
    def norm(i):
        if i<0:return f[0][2]
        if i>=len(f)-1:return f[-1][2]
        v=f[i][2]+f[i+1][2];return v/np.linalg.norm(v)
    def axe(i):return np.stack((joint(i),norm(i)))
    # 9 culées sur le parcours, les autres appuis s’accrochent aux angles des chapelles.
    # Indices : 0-1 nord, 2 pan nord-est, 3-7,8-12,13-17,18-22 pans rayonnants, 23-24 sud.
    principaux={0:24,1:23,2:17,3:12,4:7,5:2,6:1,7:0,8:-1}
    petits={0:20,1:19,2:15,3:13,4:11,5:10,6:9,7:8,8:5,9:3}
    def support(i,grand,cap):
        ancr,n=axe(i)
        t=np.array([n[1],-n[0]])
        pieds=Lot();gorges=Lot()
        dest=cap[:,:2].mean(0)
        data=cap[:,:2]-ancr
        largeur=.478 if grand else .241
        # Une culée éloignée du mur garde sa face extérieure alignée avec son appui en tête.
        prof=max(.494,min(1.965,(data@n).max()-.132)) if grand else max(.402,min(1.378,(data@n).max()-.142))
        eloign=(dest-ancr)@t
        def anneau(z,bord=.0,ep=.0,chan=.049):
            # Reprendre le défaut d’aplomb du modèle dans les derniers claveaux sous corniche.
            f=max(0,min(1,(z-88.667)/1.13))
            l=largeur+bord;av=prof+ep
            dos=.183+.2*(1-f)
            cor=chan
            q=np.array([(-l,-dos),(l,-dos),(l,av-cor),(l-cor,av),(-l+cor,av),(-l,av-cor)])
            r=ancr+q[:,:1]*t+q[:,1:]*n
            if f>0:
                # Le volume est rejoint à la hauteur réelle des appuis, en gardant le nu derrière le larmier.
                r+=min(.25,max(-.25,eloign))*f*t
            return [(x,y,z)for x,y in r]
        z0=71.858 if grand else 77.295
        haut=89.902 if grand else 89.822
        bas=81.397 if grand else 80.763
        # Deux retraits, soubassement plus large. Les joints sont fermés par le noyau.
        for low,high,w,d in [(z0,bas,.062,.079),(bas,haut,0.,0.)]:
            pieds.anneaux([anneau(low,w-.018,d-.023),anneau(min(88.667,high),w-.018,d-.023)]+([anneau(high,w-.018,d-.023)]if high>88.667 else []),'mortier')
            nb=round((high-low)/(.37 if grand else .321))
            for k in range(nb):
                a=low+(high-low)*k/nb+.003;b=low+(high-low)*(k+1)/nb-.003
                e=d+R.uniform(-.003,.004)
                pieds.anneaux([anneau(a,w-.009,e-.01),anneau(a+.013,w,e),anneau(b-.013,w,e),anneau(b,w-.009,e-.01)],blond())
        for z,r in [(bas,.129),(82.265,.076),(88.977,.067),(haut-.168,.121)]:
            gorges.anneaux([anneau(z-.124,r*.41,r*.5),anneau(z-.088,r,r+.006),anneau(z-.018,r,r+.009),anneau(z+.03,r*.67,r*.71),anneau(z+.083,.004,.011)],rive())
        if not grand:
            # Arrêt inférieur par trois retraits. Le dernier lit s’encastre dans le mur.
            tmp=[]
            for z,w,d in [(76.521,-.084,-prof+.085),(76.741,-.059,-prof*.653),(76.823,-.048,-prof*.595),(76.91,.007,-prof*.517),(77.271,.054,.011),(77.318,.061,.078)]:
                tmp.append(anneau(z,w,d,.032))
            gorges.anneaux(tmp,blond())
            # Moulure du fût dans la partie haute.
            for signe in [-1,1]:
                c=ancr+(prof-.026)*n+signe*(largeur-.055)*t
                gorges.tube((*c,82.246),(*c,88.956),.041,'ter3',10)
        lots.ajouter('Chevet • '+('Contreforts des culées' if grand else 'Éperons des chapelles'),pieds,monde)
        lots.ajouter('Chevet • Larmiers et tores',gorges,monde)
    for ref,ensemble in [(584,principaux),(585,petits)]:
        for index,i in ensemble.items():
            support(i,ref==584,np.array(cotes[str(ref)][index]))
    for i in (4,6,14,16,18,21,22):
        # Joints sans pinacle, moins saillants.
        a,n=axe(i);t=np.array([n[1],-n[0]])
        cap=np.array([[*(a+.391*n+.154*s*t),89.8]for s in (-1,1)])
        support(i,False,cap)

