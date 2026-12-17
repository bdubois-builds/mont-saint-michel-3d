"""Trajectoires V36. Positions et visées dans le repère du master, en mètres."""
from math import sin, cos, pi, tan, radians, sqrt
import numpy as np
longueur=60
fps=24
titres=['Versant sud-est','Fleuron E03','Verrières au sud','Logis et corniche']
def prise(numero,t):
    # Travellings avec une légère décélération aux coupes, sans arrêt.
    u=2*(t-.5)-.095*sin(2*pi*t)
    a=np.array
    if numero==1:
        p=a((67.3,-50.91,103.4))+u*a((3.15,3.74,1.48))
        c=a((13.3,1.2,92.07))+u*a((.28,.13,1.07))
        champ=63.
    elif numero==2:
        p=a((23.67,-10.48,112.46))+u*a((.688,.294,.132))
        c=a((22.021,-6.659,112.31))+u*a((.066,.038,-.067))
        champ=43.
    elif numero==3:
        p=a((19.3,-14.5,100.3))+u*a((.915,.188,-.321))
        c=a((14.474,-4.933,100.039))+u*a((.828,.09,-.225))
        champ=57.
    elif numero==4:
        p=a((53,-17,74.03))+u*a((1.67,2.64,1.087))
        c=a((38.50,-8.60,79.222))+u*a((.969,1.638,-.196))
        champ=79.
    else:raise ValueError(numero)
    return p,c,champ
def cadre(i,n=longueur):
    a,b=divmod(i-1,n)
    p,c,f=prise(a+1,b/(n-1))
    z=c-p;z=z/np.linalg.norm(z)
    x=np.cross(z,[0.,0.,1.]);x=x/np.linalg.norm(x)
    y=np.cross(x,z)
    return dict(image=i,plan=a+1,oeil=p.tolist(),cible=c.tolist(),champ=f,base=np.stack((x,y,z)).tolist())
def proj(q,xyz,w,h):
    x,y,z=np.array(q['base'])@(np.array(xyz)-q['oeil'])
    f=w/(2*tan(radians(q['champ']/2)))
    return np.array([w/2+f*x/z-.5,h/2-f*y/z-.5,z])

