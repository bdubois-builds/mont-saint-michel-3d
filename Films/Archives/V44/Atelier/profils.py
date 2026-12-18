"""Lignes d’enveloppe sans lissage et vue en plan. Les axes sont ceux du master."""
from mesurer import *
rep=D/'Mesures'
rect=(39.,57.,10.,35.)
_,avant=arbre('avant',rect)
_,apres=arbre('apres',rect)
with (rep/'profils.csv').open('w')as f:
    q=csv.writer(f,lineterminator='\n');q.writerow(['profil','x','y','z43','z44'])
    for nom,x1,y1,x2,y2 in [('A',42.3,18.75,53.4,18.75),('B',49.77,12.1,49.77,21.21),('C',45.4,29.5,52.6,29.5)]:
        for t in np.linspace(0,1,1001):
            x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
            q.writerow([nom,r(x),r(y),r(avant(x,y)[0]),r(apres(x,y)[0])])
xx=np.arange(41,56,.025);yy=np.arange(12,32,.025)
def relief(f):return np.array([[f(u,v)[0]for u in xx]for v in yy],dtype='f')
np.savez_compressed(D/'plans.npz',x=xx,y=yy,avant=relief(avant),apres=relief(apres))
