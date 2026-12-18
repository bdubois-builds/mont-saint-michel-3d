"""Lignes d’enveloppe sans lissage et vue en plan. Les axes sont ceux du master."""
from mesurer import *
rep=D/'Mesures'
rect=(22.,48.,9.,31.)
_,avant=arbre('avant',rect)
_,apres=arbre('apres',rect)
with (rep/'profils.csv').open('w')as f:
    q=csv.writer(f,lineterminator='\n');q.writerow(['profil','x','y','z45','z46'])
    for nom,x1,y1,x2,y2 in [('A',23,15.95,46.99,15.95),('B',23,22.85,46.99,22.85),('C',23,26.45,46.99,26.45)]:
        for t in np.linspace(0,1,1001):
            x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
            q.writerow([nom,r(x),r(y),r(avant(x,y)[0]),r(apres(x,y)[0])])
xx=np.arange(23,47,.04);yy=np.arange(10,30,.025)
def relief(f):return np.array([[f(u,v)[0]for u in xx]for v in yy],dtype='f')
np.savez_compressed(D/'plans.npz',x=xx,y=yy,avant=relief(avant),apres=relief(apres))
