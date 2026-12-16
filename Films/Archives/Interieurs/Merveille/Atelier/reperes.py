"""Repère local de la salle des Chevaliers, en mètres. Altitudes de la maquette."""
from math import *
Z=70.35
CELL=-8.56
BAS=CELL+5*.149
AX=-22.108
L=AX-.657
D=AX+.657
SEUIL=1.86
GROUPES=[(-24.875,-23.691,4),(-23.228,-21.452,6)]
VOLEE=(-22.15,-19.54)
R=1.303
NOYAU=.191
CX,CY=-31.04,-2.022
TH=-radians(36)
DELTA=radians(32)
FIN=6*pi-DELTA
N=45
DA=(FIN-DELTA)/(N-1)
DZ=-BAS/N
ROLE='Chevaliers • repère de la Merveille'
PROM='Promenoir • repère de la Merveille'
ANGLE=.27129-atan(.104)
def pm(x,y):
    return (-53.20+cos(ANGLE)*x-sin(ANGLE)*y,-33.12+sin(ANGLE)*x+cos(ANGLE)*y)
def pol(a,r):
    return CX+r*cos(a+TH),CY+r*sin(a+TH)
def droit(u,v):
    return CX+u*cos(TH)-v*sin(TH),CY+u*sin(TH)+v*cos(TH)
def fraction(x):return min(1.,max(0.,x))
def sol(y):
    return sum(n*.186*fraction((y-u+.148)/(v-u)) for u,v,n in GROUPES)
def fond(x):return -19.42+(x+7.94)*.116
def hauteur(q):
    return BAS+DZ*fraction((q-DELTA+DA/2)/(N*DA))*N
def au(x,y):return x+.4644,y-8.2555
