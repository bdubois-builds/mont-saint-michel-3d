import sys,laspy, numpy as np,hashlib
from pathlib import Path
assert hashlib.file_digest(Path(sys.argv[1]).open("rb"),"sha256").hexdigest()=="c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b"
res=[]
with laspy.open(sys.argv[1]) as f:
 for q in f.chunk_iterator(700000):
  x=np.array(q.x)-367760;y=np.array(q.y)-6846810
  k=(x>44)&(x<54)&(y>25)&(y<34)
  if k.any():res.append(np.column_stack([x[k],y[k],np.array(q.z)[k],np.array(q.classification)[k],np.array(q.return_number)[k],np.array(q.point_source_id)[k],np.array(q.intensity)[k],np.array(q.number_of_returns)[k]]))
np.savetxt('Mesures/cour-intensites.csv',np.vstack(res),delimiter=',',comments='',fmt='%.2f',header='x,y,z,classe,rang,bande,intensite,nombre_de_retours')
