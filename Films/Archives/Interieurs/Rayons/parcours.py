"""Caméras animées de la Merveille et de la crypte. Indices cinéma à partir de zéro."""
import math,json
from math import sin,cos,pi,atan2,hypot
from pathlib import Path
A=.102257745
# Intitulé, durée en images, début/fin des yeux, début/fin des cibles, focale, EV.
plans=[
('Le berceau de chêne',144,(24.12,3.50,1.37),(30.33,3.50,1.56),(50.75,3.50,6.35),(50.75,3.50,4.01),17.3,.96),
('La grisaille',96,(32.36,5.98,1.95),(33.90,5.95,2.48),(33.33,10.101,3.93),(33.69,10.101,4.02),33,.43),
('La chaire du lecteur',120,(41.64,6.59,1.19),(44.68,6.15,1.61),(45.55,-1.71,1.25),(46.27,-1.74,2.60),19.8,.61),
('Le déambulatoire',120,(15.5894,2.3337,72.93),(17.405,3.2808,73.29),(17.1974,8.2594,73.53),(17.1974,8.2594,74.57),18.2,.20),
('Les Gros Piliers',120,(25.7555,7.260,72.84),(23.7477,6.7167,73.61),(16.9714,4.8832,73.97),(16.9714,4.8832,76.02),17.7,.01),
]
def monde(q):
    x,y,z=q
    return (-14+cos(A)*x-sin(A)*y,26.96+sin(A)*x+cos(A)*y,78.36+z)
def interp(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def calcul():
    poses=[]
    for j,(nom,n,d,f,ca,cb,focale,ev) in enumerate(plans):
        for i in range(n):
            t=i/(n-1);u=.53*t+.47*t*t*(3-2*t)
            oeil=interp(d,f,u);cible=interp(ca,cb,u*u*(1.26-.26*u) if j==2 else u)
            salle=j<3
            if salle:oeil=monde(oeil);cible=monde(cible)
            x,y,z=(a-b for a,b in zip(cible,oeil))
            az=(atan2(y,x)-pi*.5)*.5;el=(pi*.5+atan2(z,hypot(x,y)))*.5
            quat=[cos(az)*cos(el),cos(az)*sin(el),sin(az)*sin(el),sin(az)*cos(el)]
            poses.append(dict(frame=len(poses),eye=oeil,rotation=quat,lens=focale,expo=ev,plan=nom,focus=hypot(x,y,z),shot='refectoire' if salle else 'crypte',near=.04,shift_y=0))
    return poses
if __name__=='__main__':Path('parcours.json').write_text(json.dumps(calcul(),ensure_ascii=False,indent=1))
