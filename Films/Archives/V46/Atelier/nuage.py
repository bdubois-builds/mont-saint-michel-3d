import sys,hashlib,laspy,numpy as np
from pathlib import Path
src=Path(sys.argv[1])
assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()=='c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b'
R=[]
with laspy.open(src)as f:
 for q in f.chunk_iterator(600000):
    x=np.array(q.x)-367760;y=np.array(q.y)-6846810
    k=((x>91)&(x<156)&(y>-110)&(y<55))|((x>15)&(x<95)&(y>4)&(y<62))|((x>-108)&(x< -58)&(y> -104)&(y< -60))
    if k.any():R.append(np.column_stack([x[k],y[k],np.array(q.z)[k],np.array(q.classification)[k],np.array(q.return_number)[k],np.array(q.point_source_id)[k]]))
r=np.vstack(R)
print(r.shape)
np.savez_compressed('lidar46.npz',xyz=np.rint(r[:,:3]*100).astype('int16'),feat=r[:,3:].astype('uint8'))
