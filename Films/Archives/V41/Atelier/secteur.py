import numpy as np
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
def geometrie(nom='avant'):
 a=np.load(D/(nom+'.npz'))
 for i,n in enumerate(a['noms']):
    k=str(i);yield i,str(n),a[k+'v'],a[k+'f'],a[k+'i'],a[k+'m']
def laser():
 a=np.load(D/'lidar.npz');x,y,z=a['xyz'].T*.01;c,num,b=a['feat'].T
 return x,y,z,c,num,b
def X1(y):return 133.90+.172*(y+35)
if __name__=='__main__':
 for i,n,v,f,p,m in geometrie():
    x,y,z=v.T;k=(x>X1(y)-.8)&(y>-44)&(y< -24.8)&(z>7)
    if k.any():
        w=v[k];print(i,n,len(w),np.round(w.min(0),2),np.round(w.max(0),2),len(np.unique(p[k[f].any(1)])))
