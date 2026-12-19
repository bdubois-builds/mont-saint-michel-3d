"""Vérifie chaque solide sur les sommets relus dans le fichier autonome."""
import numpy as np
import csv
from repere import D

def controle(o,m):
    # Les anneaux d’une pièce utilisent un intervalle contigu d’indices.
    # Une coupure valide n’est traversée par aucune arête.
    n=len(m.vertices)
    a=np.empty(2*len(m.edges),np.int32);m.edges.foreach_get('vertices',a)
    a=np.sort(a.reshape(-1,2),axis=1)
    fin=np.arange(n)
    np.maximum.at(fin,a[:,0],a[:,1])
    idx=np.r_[0,np.cumsum((np.maximum.accumulate(fin)==np.arange(n))[:-1])]
    nombre=idx[-1]+1
    assert nombre==o['nombre_pieces'],(o.name,nombre)
    assert (idx[a[:,0]]==idx[a[:,1]]).all()
    tri=np.empty(3*len(m.loop_triangles),np.int32);m.loop_triangles.foreach_get('vertices',tri)
    tri=tri.reshape(-1,3)
    v=np.empty(3*n,np.float32);m.vertices.foreach_get('co',v)
    # Origine propre à chaque pièce pour éviter les pertes de précision.
    q=v.astype(np.float64).reshape(-1,3)
    deb=np.flatnonzero(np.r_[True,idx[1:]!=idx[:-1]])
    u=(q-q[deb[idx]])[tri]
    vol=np.bincount(idx[tri[:,0]],np.einsum('ij,ij->i',u[:,0],np.cross(u[:,1],u[:,2]))/6)
    assert (vol>0).all(),(o.name,vol.min())
    return [o.name,nombre,len(tri),float(vol.min()),float(vol.max())]

def ecrire(lignes):
    with (D/'Mesures/volumes.csv').open('w',newline='')as f:
        w=csv.writer(f);w.writerow(['ouvrage','pièces','triangles','volume_min_m3','volume_max_m3'])
        w.writerows(sorted(lignes))

