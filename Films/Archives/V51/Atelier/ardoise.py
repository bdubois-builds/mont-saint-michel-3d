"""Schiste des deux versants sud avec coyau, décalage des joints et solin de plomb."""
from nef import *

def profil(x,d):
    # Respecter les 10 points de profil déjà présents sous le pureau, près de la voûte.
    k=min(8,max(0,int((5.12-d)*9/5.12)))
    f=(5.12-d)*9/5.12-k
    axe=-.6226+.04498*(x+14.29)
    def lit(j):
        g=-5.12+j*5.12/9
        toit=102.5745-.00061*(x+14.29)+g*1.1867
        a=g+axe-(-.317+.008*(x+28.78))
        w=4.455+.10*max(0,min(1.,(-x-27.5)/.9))
        dos=96.464+2.94*sqrt(max(0.,1.-(a/w)**2))
        return max(96.73,.5*(dos+toit+math.hypot(dos-toit,.1)))
    return lit(k)*(1-f)+lit(k+1)*f

def pente(x,d):return (x,profil(x,d),d+.6226-.04498*(x+14.29))
def retour(x,d):
    return (x,89.0161-.003355*(x+14.)+.66986*d,rive_basse(x)-d)
def recouvrement(m,form,a,b,depart,fin,n,larg):
    couleurs=['schiste'+str(i) for i in [1,1,2,2,2,2,2,3,3,3,3,4,4,5]]
    pas=(fin-depart)/n
    for j in range(n):
        t=depart+j*pas
        p=a;w=larg*R.uniform(.99,1.01)
        # La dernière ardoise de rive ne doit pas devenir une languette.
        rang=R.choice([None,None,None,1,2,3,4])
        while p<b-.0001:
            u=min(b,p+(w*.52 if p==a and j%2 else w*R.uniform(.968,1.031)))
            if b-u<w*.36:u=b
            c=p+.0009;e=u-.0009;fact=.75 if form==retour else 1.
            trait=R.uniform(.006,.02)
            bas=t+pas*R.uniform(-.021,.021);sommet=t+pas*1.026
            coins=[(c,bas+trait*pas*5,.07),(c+trait,bas,0),(e-trait*.73,bas,0),(e,bas+trait*pas*4,.06),(e,sommet,1),(c,sommet,1)]
            # x croissant, puis montée, donc normale vers le sud. Épaisseur au nez de l’ardoise.
            v=R.uniform(-.0023,.0023)
            sections=[[],[]]
            for x,d,u0 in coins:
                x,z,prof=form(x,d)
                hauteur=(.026-u0*.011)*fact+v
                sections[0].append((x,z+hauteur-.011*fact,prof))
                sections[1].append((x,z+hauteur,prof))
            mat=R.choice(couleurs) if rang is None or R.random()>.28 else 'schiste'+str(rang)
            m.anneaux(sections,mat)
            p=u

def toitures(comble,bas,plomb):
    recouvrement(comble,pente,-28.84,-6.301,5.11,.092,56,.224)
    recouvrement(bas,retour,-28.575,-6.055,.21,3.304,27,.218)
    # Couvre-joints sur le replat supérieur, dans la pente du plomb rabattue.
    def relever(x,d,z):
        r0=(91.298-89.0161+.003355*(x+14.))/.66986
        r=3.275+(rive_basse(x)-profondeur(x)-3.25)*d
        return (x,91.298+min(0.,r-r0)*.66986+z,rive_basse(x)-r)
    for i in range(27):
        a=-28.605+i*22.56/27
        b=a+22.56/27
        X=sorted(set([a,b]+[a+(b-a)*j/4 for j in range(1,4)]))
        for l,u in zip(X,X[1:]):
            def lignes(x):
                dr=(91.298-89.0161+.003355*(x+14.))/.66986
                return [0,(dr-3.275)/(rive_basse(x)-profondeur(x)-3.25),1]
            for j in range(2):
                ring=[(l,lignes(l)[j]),(u,lignes(u)[j]),(u,lignes(u)[j+1]),(l,lignes(l)[j+1])]
                plomb.anneaux([[relever(x,v,h)for x,v in ring]for h in [.007,.018]],'solin')
        plomb.bloc(a+.0005,b-.0005,91.307,91.394,decal(profondeur,-.02),decal(profondeur,.037),'solin',.003)
        for s,t in zip((0,.17),(.17,1)):
            plomb.tube(relever(a,s,.017),relever(a,t,.017),.015,'zinc',7)
    # Les anciennes couvertures et les chéneaux servent de support permanent.

