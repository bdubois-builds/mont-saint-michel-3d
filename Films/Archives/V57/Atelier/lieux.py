from pathlib import Path
import json,numpy as np
from repere import local
from collections import Counter
model=json.load(open('zone-avant.json'));q=np.load('zone-avant.npz')
def get(j,rep=lambda x:x,r=''):
    a=str(j)+r
    v=rep(q[a+'v'].astype(float));t=q[a+'t'];m=q[a+'m']
    return v,t,m
def laser():
    with np.load('ign.npz')as f:return f['xyz']*.01,*f['feat'].T
def fan(v):
    x,y,z=v.T;R=.5**.5
    return np.stack([(x-y)*R,(x+y)*R+124,z],axis=-1)
def sec(v,t,m,cond):
    inds=cond(*v.T)
    sel=inds[t].any(1);print('nb',sel.sum())
    for i in np.unique(m[sel]):
        u=v[t[sel&(m==i)]].reshape(-1,3)
        print(i,*np.round(np.r_[u.min(0),u.max(0)],2),Counter(u[:,2].round(2)).most_common(3))
def table(q,rect,step=1,zmin=0):
    a,b,c,d=rect;x,y,z=q.T
    k=(x>=a)&(x<b)&(y>=c)&(y<d)&(z>=zmin)
    x,y,z=x[k],y[k],z[k]
    print('  y\\x',''.join('%4.0f'%l for l in np.arange(a,b,step)))
    for l in np.arange(c,d,step)[::-1]:
        t=(y>=l)&(y<l+step)
        print('%5.1f'%l,''.join('%4.0f'%(np.median(v)*10)if len(v:=z[t&(x>=i)&(x<i+step)])else'   ·'for i in np.arange(a,b,step)))

