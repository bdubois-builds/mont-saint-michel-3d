"""Rotation et échelle uniques, mesurées au-dessus du transept sans les cryptes ni les sols."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize
def source(src,k):
    with Image.open(src/(k+'.jpg')) as im:
        if k in ('G341','C18'): im=im.transpose(Image.Transpose.ROTATE_270)
        return np.array(im.convert('L'),dtype=float)
def reg(t,g,region=(1320,1050,1740,1202)):
    l,y,r,b=region
    Y,X=np.mgrid[y:b,l:r]
    X=X-1522;Y=Y-1223.5
    p=np.array([2053.,1122.,115.,-2.])
    # Fenêtre de recherche centrée sur les silhouettes de la croisée.
    for sig in (3.,1.1):
        ref=gaussian_filter(t,sig)[y:b,l:r]
        ref=ref-ref.mean();ref/=np.linalg.norm(ref)
        cible=gaussian_filter(g,sig*1.15)
        def perte(p):
            u,v,a,b=p
            Q=map_coordinates(cible,[v+(b*X+a*Y)/100,u+(a*X-b*Y)/100],order=1)
            Q-=Q.mean()
            return 1-(ref*Q).sum()/np.linalg.norm(Q)
        opt=minimize(perte,p,method='Powell',bounds=[(2035,2070),(1100,1140),(105,125),(-6,3)],options={'xtol':1e-4,'ftol':1e-8})
        p=opt.x
    return p,float(1-opt.fun)
def transf(p,x,y):
    u,v,a,b=p
    return (u+(a*(x-1522)-b*(y-1223.5))/100,v+(b*(x-1522)+a*(y-1223.5))/100)
zones={'Ensemble':(1320,1050,1740,1202),'Sans le nord':(1450,1050,1740,1202),'Sans le sud':(1320,1050,1600,1202),'Partie haute':(1320,1050,1740,1148),'Partie basse':(1320,1110,1740,1202)}
def echelle(p):
    return np.hypot(*p[2:])/100*323/30
if __name__=='__main__':
    import sys
    src=Path(sys.argv[1])
    t,g=[source(src,k) for k in ['T478','G341']]
    for region in zones.values():
        p,c=reg(t,g,region)
        print(p,round(c,4),'px/m',echelle(p),'H',np.round(np.array([90,101,11,13,14])/echelle(p),3))
        print(np.round([transf(p,*xy) for xy in [(1364,1223.5),(1673,1223.5),(1364,1302.5),(1673,1310.5)]],1).tolist())
