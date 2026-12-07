"""Sols praticables du village, en mètres, dans le repère de la scène d’origine."""
from pathlib import Path
import numpy as np

here=Path(__file__).resolve().parent
with np.load(here/'bourg.npz'if(here/'bourg.npz').exists()else here.parent/'bourg.npz')as fd:
    pas,x0,y0,W,H,N=fd['schema'].tolist()
    W,H,N=int(W),int(H),int(N)
    tiles,blocks=fd['tiles'],fd['blocks']
    labels=fd['labels'].tolist()
    INDOOR=set(labels[i]for i in fd['rooms'].tolist())
    POINTS={int(i):(x,y,z)for i,x,y,z in fd['points'].tolist()}
    CHEMIN=list(map(tuple,fd['path'].tolist()))
    _plan=list(map(tuple,fd['plan'].tolist()))

def plan():
    """Rectangles du plan pour une carte à petite échelle."""
    return _plan

def sol(x,y,z):
    """Renvoie l’altitude du sol et le lieu, ou None si le pas est bloqué."""
    if z>65.6 or z<5.5:return None
    i=round((y-y0)/pas);j=round((x-x0)/pas)
    if not (0<=i<H and 0<=j<W):return None
    if abs(x-48.06)<4.2 and abs(y-19.36)<2 and 52<z<55:
        # Prendre le relais de la grille de l’escalier au milieu du seuil.
        t=(x-48.06)*.086-(y-19.36)*.9963
        transverse=(x-48.06)*.9963+(y-19.36)*.086
        if t>.10 or (t>-.48 and abs(transverse)>.60):return None
    tile=int(tiles[i//N,j//N])
    if not tile:return None
    for k in (0,1):
        n=int(blocks[tile,k,i%N,j%N])
        if not n:continue
        height=(n&65535)*.001
        if abs(height-z)<.235:return height,labels[n>>16]
    return None

def interieur(x,y,z):
    """Nom de l’intérieur si le visiteur a franchi le seuil."""
    q=sol(x,y,z)
    return q[1] if q and q[1] in INDOOR else None
