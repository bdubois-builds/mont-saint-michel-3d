"""Lire la dalle de référence sans modifier le fichier original."""
import sys,json,hashlib,laspy,numpy as np
from pathlib import Path
path=Path(sys.argv[1])
with path.open('rb')as src:h=hashlib.file_digest(src,'sha256').hexdigest()
assert h=='c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b'
n=0;ret=[]
with laspy.open(path)as cloud:
    for p in cloud.chunk_iterator(800000):
        x=np.rint((np.asarray(p.x)-367760)*100).astype(int)
        y=np.rint((np.asarray(p.y)-6846810)*100).astype(int)
        keep=(x>=-19000)&(x<19000)&(y>=-19000)&(y<19000)
        n+=len(x)
        ret.append(np.column_stack([x[keep],y[keep],np.rint(np.array(p.z)[keep]*100),
                                  np.array(p.classification)[keep],np.array(p.return_number)[keep],np.array(p.point_source_id)[keep]]).astype(np.int32))
    assert n==cloud.header.point_count
a=np.concatenate(ret)
def compte(t):
 return {int(k):int(v) for k,v in zip(*np.unique(t,return_counts=True))}
d=dict(source=path.name,sha256=h,origine=[367760,6846810,0],dalle=n,carre_380m=len(a),classes=compte(a[:,3]),bandes=compte(a[:,5]),premiers=int(sum(a[:,4]==1)))
print(d)
Path('dalle.json').write_text(json.dumps(d,indent=2)+'\n')
a=a[(a[:,4]==1)&np.isin(a[:,3],[2,6,67,1])&(a[:,2]>=600)&(np.abs(a[:,0])<15800)&(np.abs(a[:,1])<14800)]
print(a.shape,a.max(axis=0))
np.savez_compressed('ign.npz',xyz=a[:,:3].astype('int16'),cl=a[:,3].astype('uint8'),bande=a[:,5].astype('uint16'))
