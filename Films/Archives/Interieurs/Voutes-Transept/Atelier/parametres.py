"""Restitution verticale à partir de T478, vue transverse. Toutes les unités sont en mètres."""
from commun import *
PX=30/323
Z=80.610
SOL_N, SOL_S = Z-79*PX,Z-87*PX
HAUSSE=SOL_S-71.05
DN,DS=1.9818,2.0914
DZ0=.700+8*PX
DZ=SOL_N-70.35
assert abs(DZ0+HAUSSE-DZ)<1e-8
# Bord du premier trait franc. On conserve le rayon, pas la hauteur des piédroits.
CIBLE_N,CIBLE_S=(1302.5-1234.5)*PX,(1310.5-1235.5)*PX
RN,RS=6.395-CIBLE_N,7.87-CIBLE_S
N=17
H=DZ/N
nez=np.linspace(2.53,6.21,N)
pas=nez[1]-nez[0]
TC='TC • Repère de la colonne'
SM='V • SM • Repère du transept sud'
CR='CR • Repère de Saint-Martin'
ESC='V • Neuf marches entre vestibule et Trente-Cierges'
DALLE='Croisée et deux bras du transept'
def avant(j):return scene(0).objects[TC if j==28 else CR]
def lisse(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2.*t)
def centre(x):return 1.27+(.591+DN-1.27)*lisse((x-2.42)/4.08)
def pente(x,l,r,h,d=.28):
    def pli(v):return np.where(v<-d,0.,np.where(v<d,(v+d)**2/(4*d),v))
    return (pli(x-l)-pli(x-r))*h/(r-l)
def rampe(x):return pente(x,nez[0]-pas/2,nez[-1]+pas/2,DZ,.19)
def ancien(x):return pente(x,2.96,5.93,DZ0)
def retrait(z,nord):
    if nord:return RN*np.interp(z,[.48,3.005],[0.,1.])
    return RS*np.interp(z,[.20,1.48,3.30],[0.,.49,1.])
def position(o):return (ref()@fixe(o)).translation
def enveloppe(n):
    return ('V • TC • Deux travées','V • TC • Pénétrations','V • TC • Arc en plein','V • TC • Badigeon','V • TC • Piles et') if n=='TC' else ('V • SM • Petit appareil','V • SM • Claveaux','V • CR • SM •')
