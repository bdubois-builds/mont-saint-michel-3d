from mesurer import *
from cours import xy
tree,h=arbre('apres',(32.,39.,21.,26.))
# Tête et première ligne d'assise de la marche, joint et chant de la dalle.
with (D/'Mesures/joint.csv').open('w')as f:
    w=csv.writer(f);w.writerow(['u','d','altitude','objet'])
    G=[]
    for u in np.arange(4.189,4.284,.001):
        for d in np.arange(-9.465,-9.064,.004):
            z,n=h(*xy(u,d),68.12)
            w.writerow([r(u),r(d),r(z),n]);G.append(z)
    print('joint',len(G),min(G),max(G))
    assert np.isfinite(G).all() and min(G)>67.665 and max(G)<67.723

