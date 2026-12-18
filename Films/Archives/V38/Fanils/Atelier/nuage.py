"""Coupe locale du nuage LiDAR HD de l’IGN. Lambert-93 et IGN69, origine du projet (367760,6846810)."""
from pathlib import Path
import sys, hashlib, numpy as np, laspy
D=Path(__file__).resolve().parents[1]
f=Path(sys.argv[1])
with f.open('rb')as r:assert hashlib.file_digest(r,'sha256').hexdigest()=='c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b'
p=[]
with laspy.open(f) as r:
    for g in r.chunk_iterator(500000):
        x=np.asarray(g.x)-367760;y=np.asarray(g.y)-6846810
        mask=(x>-128)&(x<-41)&(y>-122)&(y<-39)
        p.append(np.column_stack((np.rint(100*np.column_stack((x[mask],y[mask],np.asarray(g.z)[mask]))),g.classification[mask],g.point_source_id[mask])).astype('i4'))
a=np.vstack(p)
print(a.shape,np.unique(a[:,3],return_counts=True))
np.savez_compressed(D/'Mesures'/'Fanils.npz',cm=a[:,:3].astype('i2'),classe=a[:,3].astype('u1'),bande=a[:,4].astype('u2'))

