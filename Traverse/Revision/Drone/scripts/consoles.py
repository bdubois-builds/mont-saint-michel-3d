"""Niches, consoles et oriel au pied du Grand Degré, d'après la vue 072."""
from math import cos, sin, pi, sqrt

import bpy
import numpy as np

from portail import Mur, ROT, ORIGINE

MUR = 'Murs nord • chapelles, transept et escalier'
PONT = 'Pont fortifié • mâchicoulis et culées'
NOM = 'Reprise • arcs et consoles face à Belle-Chaise'
# Extrémités de la première paroi de Construction/degre_nav.py.
A = np.array([54.36,-12.54])
B = np.array([59.27,-8.97])
T = (B-A)/np.linalg.norm(B-A)
REPERE = np.array([T,(-T[1],T[0])])


def arcade(m,x,l,h,r,ep=.154,d=.215):
    """Piédroits et claveaux d'un arc en plein cintre, creux devant le mur existant."""
    for s in (-1,1):
        a,b = sorted((x+s*r,x+s*(r+ep)))
        n = round((h-l)/.32)
        for i in range(n):
            z,w = l+(h-l)*i/n,l+(h-l)*(i+1)/n
            m.bloc(a,b,z+.003,w-.003,-.024,d+m.alea.uniform(-.006,.006),0)
        m.bloc(a-.017,b+.017,h-.056,h+.013,.001,d+.024,3)
    for i in range(15):
        a,b = (i+.019)*pi/15,(i+.981)*pi/15
        porte = ep+.032 if i==7 else ep
        m.taille([(x+q*cos(u),h+q*sin(u)) for q,u in ((r,a),(r,b),(r+porte,b),(r+porte,a))],
                 -.018,d+(.025 if i==7 else 0),0)
    m.bloc(x-r-ep-.014,x+r+ep+.014,l-.108,l,-.035,d+.034,3)


def grillage(m,x,l,h,r,d):
    """Fils de fer à claire-voie. Les fonds de niche restent maçonnés."""
    for k in (-1,1):
        # Diagonales coupées par le cintre et les piédroits.
        for b in np.arange(l-r+.032,h+1.414*r,.095):
            demi = sqrt(max(0.,2*r*r-(b-h)**2))
            a = max(-r,l-b)
            v = r
            if b-h>-r:
                v = .5*(h-b+demi)
            if b-h>r:
                a = .5*(h-b-demi)
            if v-a<.035:
                continue
            q = d+.0035*k
            m.taille([(x+k*u,b+u+e) for u,e in ((a,-.0023),(v,-.0023),(v,.0023),(a,.0023))],
                     q-.002,q+.002,6)


def console(m,x,z):
    """Assise engagée, quart-de-rond en encorbellement et tablette."""
    n = 8
    for i in range(n):
        a,b = i*pi/(2*n),(i+1)*pi/(2*n)
        def haut(k):
            return z-.087-.274*cos(k)
        def sortie(k):
            return .18+.298*sin(k)
        l,h = haut(a),haut(b)
        m.bloc(x-.125,x+.125,l,h,.006,
               lambda w: sortie(a)+(w-l)*(sortie(b)-sortie(a))/(h-l),3)
    m.bloc(x-.154,x+.154,z-.09,z+.031,-.015,.495,0)
    m.bloc(x-.166,x+.166,z+.029,z+.071,-.018,.513,11)


def moellons(m,u,v,l,h,d=.109):
    """Petit appareil irrégulier à joints décalés dans les parties aveugles."""
    n = round((h-l)/.142)
    assises = [m.alea.uniform(.72,1.29) for _ in range(n)]
    dz = (h-l)/sum(assises)
    m.bloc(u,v,l,h,-.028,d-.037,3)
    for assise in assises:
        w = l+dz*assise
        decoupes = [m.alea.uniform(.65,1.35) for _ in range(round((v-u)/.29))]
        dx = (v-u)/sum(decoupes)
        a = u
        for largeur in decoupes:
            b = a+largeur*dx
            e = m.alea.uniform(-.014,.014)
            q = m.alea.uniform(-.004,.004)
            m.taille([(a+.005,l+.006),(b-.005,l+.005),(b-.007,w-.007-q),(a+.007,w-.007+q)],
                     d-.048,d+e,1 if m.alea.random()>.20 else 3)
            a = b
        l = w


def oriel(m):
    """Petit volume en surplomb à la jonction des deux parois."""
    centre = 5.31
    # Prismes polygonaux à rayon variable, ancrés de 4 cm dans le mur.
    def niveau(l,h,r,R,k):
        i = len(m.p)
        for z,rayon in ((l,r),(h,R)):
            for j in range(12):
                angle = (j+.5)*pi/6
                m.p.append((centre+rayon*cos(angle),.043+rayon*sin(angle),z))
        m.faces.extend([list(range(i+11,i-1,-1)),list(range(i+12,i+24))])
        for j in range(12):
            a,b = i+j,i+(j+1)%12
            m.faces.append([a,b,b+12,a+12])
        m.indices.extend([k]*14)
        m.tons.extend([m.nuances.uniform(.22,.75)]*24)

    for i in range(5):
        d = .15+i*.07
        z = 68.706+.145*i
        niveau(z,z+.105,d,d+.075,0)
        niveau(z+.105,z+.145,d+.082,d+.082,3)
    for i in range(23):
        z = 69.431+i*.265
        niveau(z,z+.265,.461,.461,0 if i%3 else 1)
    for z in (69.48,72.19,75.38):
        niveau(z,z+.104,.473,.523,3)
        niveau(z+.104,z+.181,.525,.525,0)
    niveau(75.561,76.63,.565,.037,10)
    # Feuillure, volet de fond et fer plat d'un petit jour.
    debut = len(m.p)
    a,b = centre-.185,centre+.185
    m.bloc(a,b,72.545,73.46,.377,.426,7)
    for u in (a-.068,b):
        m.bloc(u,u+.068,72.543,73.466,.291,.46,0)
    for z in (72.461,73.452):
        m.bloc(a-.079,b+.079,z,z+.087,.29,.488,0)
    m.bloc(centre-.012,centre+.012,72.543,73.458,.416,.445,6)
    for z in (72.844,73.144):
        m.bloc(a,b,z,z+.021,.42,.444,6)
    # La petite baie regarde les marches, à 60 degrés du nu du mur.
    u,v = cos(pi/3),sin(pi/3)
    for i in range(debut,len(m.p)):
        x,y,z = m.p[i]
        m.p[i] = (centre+(x-centre)*u+(y-.043)*v,.043+(y-.043)*u-(x-centre)*v,z)


def appliquer():
    objets = bpy.context.scene.objects
    if objets.get(NOM):
        return {}
    mur = objets[MUR]
    m = Mur()
    moellons(m,1.16,5.78,65.311,68.08)
    moellons(m,2.72,5.78,68.08,70.303)
    moellons(m,4.135,5.81,70.47,75.524)
    moellons(m,2.621,4.127,70.588,72.008,.076)
    # Les deux niches du premier plan s'appuient sur le bandeau existant.
    for x,l,h,r in ((1.94,68.181,69.444,.599),(1.854,70.565,72.373,.51)):
        arcade(m,x,l,h,r)
        grillage(m,x,l,h,r,.104)
    # Arc repris en sous-œuvre et grand arc de décharge du jour existant.
    arcade(m,3.664,68.244,69.391,.704,.156,.256)
    arcade(m,3.316,70.577,74.144,.617,.168,.218)
    for x in (2.562,4.401):
        for z in (69.58,72.78):
            console(m,x,z)
    oriel(m)
    # Retour au repère de la nef utilisé pour les UV métriques de Mur.
    points = np.asarray(m.p)
    points[:,:2] = points[:,:2] @ REPERE + A + (np.array([-28.026,-8.314])-ORIGINE[:2]) @ ROT[:2,:2]
    m.p = points
    mats = list(mur.data.materials)
    mats[3] = objets[PONT].data.materials[3]
    bilan = m.construire(NOM,mur,mats)
    bilan.update(arcades=4,consoles=4,niches_grillées=2,oriel=1)
    return bilan
