import sys;sys.path.insert(0,'/workspace/msm-lidar')
from common import *
from scipy.optimize import least_squares
import json
P=sel(-2,40,-24,26)
H=P[(P[:,2]>104.3)&(P[:,2]<114)]
# grid 0.25 max z
res=0.25
x0,y0=-2,-24
nx=int(42/res);ny=int(50/res)
g=np.full((ny,nx),np.nan)
ix=((H[:,0]-x0)/res).astype(int);iy=((H[:,1]-y0)/res).astype(int)
o=np.argsort(H[:,2]);g[iy[o],ix[o]]=H[o,2]
from scipy.ndimage import label, maximum_filter
m=~np.isnan(g)
m=np.pad(m,1)[1:-1,1:-1]
from scipy.ndimage import binary_dilation
md=binary_dilation(m,iterations=1)
lab,n=label(md)
print('blobs',n)
out=[]
for k in range(1,n+1):
    sel_=(lab==k)&m
    if sel_.sum()<2: continue
    yy,xx=np.nonzero(sel_)
    zz=g[yy,xx]
    j=np.argmax(zz)
    out.append(dict(k=k,n=int(sel_.sum()),cx=float(x0+(xx.mean()+.5)*res),cy=float(y0+(yy.mean()+.5)*res),zmax=float(zz.max()),xz=float(x0+(xx[j]+.5)*res),yz=float(y0+(yy[j]+.5)*res),ext=float(max(xx.max()-xx.min(),yy.max()-yy.min())*res)))
out.sort(key=lambda d:-d['zmax'])
for d in out[:60]: print({a:(round(b,2) if isinstance(b,float) else b) for a,b in d.items()})
json.dump(out,open('blobs.json','w'))
