"""Lignes d’enveloppe sans lissage et vue en plan. Les axes sont ceux du master."""
from mesurer import *
rep=D/'Mesures'
rect=(32.,52.,10.,36.)
_,avant=arbre('avant',rect)
_,apres=arbre('apres',rect)
with (rep/'profils.csv').open('w')as f:
    q=csv.writer(f,lineterminator='\n');q.writerow(['profil','x','y','z44','z45'])
    for nom,x1,y1,x2,y2 in [('A',35,19.75,46.8,19.75),('B',35,24.35,46.8,24.35),('C',35,26.25,46.8,26.25)]:
        for t in np.linspace(0,1,1001):
            x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
            q.writerow([nom,r(x),r(y),r(avant(x,y)[0]),r(apres(x,y)[0])])
xx=np.arange(34,49,.025);yy=np.arange(14,34,.025)
def relief(f):return np.array([[f(u,v)[0]for u in xx]for v in yy],dtype='f')
np.savez_compressed(D/'plans.npz',x=xx,y=yy,avant=relief(avant),apres=relief(apres))
