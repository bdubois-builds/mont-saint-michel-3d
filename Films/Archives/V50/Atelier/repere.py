"""Coordonnées locales, même origine et même orientation que les joues V27."""
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
O=np.array([-28.026,-8.314])
T=np.array([[-.9634,-.268],[-.268,.9634]])/np.hypot(.9634,.268)
def local(p):return (np.asarray(p)[...,:2]-O)@T
def monde(q):return np.asarray(q)[...,:2]@T+O
def points(p):return np.column_stack([local(p),p[:,2]])
def nuage():
    q=np.load(D/'ign.npz')
    p=points(q['xyz']*.01);cl,ret,bande=q['feat'].T
    u,v,h=p.T
    mask=(u>-2)&(u<37)&(v>-12)&(v<22)&(h>78)&(h<81.5)&(ret==1)
    return p[mask],cl[mask],bande[mask]

