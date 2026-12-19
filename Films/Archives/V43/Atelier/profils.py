"""Lignes d’enveloppe sans lissage et vue en plan. Les axes sont ceux du master."""
from mesurer import *
rep=D/'Mesures'
rect=(39.,57.,19.,39.)
_,avant=arbre('avant',rect)
_,apres=arbre('apres',rect)
with (rep/'profils.csv').open('w')as f:
    q=csv.writer(f,lineterminator='\n');q.writerow(['profil','x','y','z42','z43'])
    for nom,x1,y1,x2,y2 in [('A',42.3,32.28,54.1,32.28),('B',44.83,26.49,46.62,30.78),('C',52.4,22,52.4,34.4)]:
        for t in np.linspace(0,1,1001):
            x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
            q.writerow([nom,r(x),r(y),r(avant(x,y)[0]),r(apres(x,y)[0])])
xx=np.arange(41,56,.025);yy=np.arange(20,36,.025)
def relief(f):return np.array([[f(u,v)[0]for u in xx]for v in yy],dtype='f')
np.savez_compressed(D/'plans.npz',x=xx,y=yy,avant=relief(avant),apres=relief(apres))
