"""Cotes exprimées dans le repère du promenoir. Les longueurs intermédiaires sont interprétées."""
from math import pi,cos,sin
O=-4.824
E=-1.756
C=(O+E)/2
R=(E-O)/2
S=-25.621
N=3.37
J=-24.199
D=.858
BAS=-3.297
SE=-1.607
SEUIL=SE+.302
X0=-.88
X1=2.72
HAUT=0
# Les deux paliers de référence sont ceux du modèle antérieur.
# Départ Y, fin Y, nombre de hauteurs. Le palier long suit les 3 premiers degrés.
GROUPES=[(-19.81,-18.712,3),(-16.311,-14.836,4),(-14.45,-10.244,11),(-9.602,-7.335,6)]
def plie(x):return min(1.,max(x,0.))
def vol(x,a,b):return plie((x-a)/(b-a))
def plan(x,y):
    if x>E and y<-22:return BAS+(SEUIL-BAS)*vol(x,X0-.15,X1-.15)
    return BAS+sum(n*vol(y,a-(b-a)/n/2,b-(b-a)/n/2) for a,b,n in GROUPES)*(-BAS/24.)
def voute(y):
    # La courbe reste haute au-dessus du pied du grand escalier.
    s=vol(y,S,N)
    return 2.41-.331*s+.101*sin(2*pi*s)
def petite(x):
    return -.419+1.342*vol(x,-.863,3.708)

