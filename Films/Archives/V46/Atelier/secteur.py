import numpy as np
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
def geometrie(nom='avant'):
 a=np.load(D/(nom+'.npz'))
 for i,n in enumerate(a['noms']):
    k=str(i);yield i,str(n),a[k+'v'],a[k+'f'],a[k+'i'],a[k+'m']
def laser():
 a=np.load(D/'lidar46.npz');x,y,z=a['xyz'].T*.01;c,num,b=a['feat'].T
 return x,y,z,c,num,b
