import numpy as np
with np.load('ign.npz') as a:
    p,c,r,b=a['xyz']*.01,*a['feat'].T
x,y,z=p.T
k=(x>46.38)&(x<51.537)&(y>-43.019)&(y<-36.58)&(z>40.765)&(z<42.4)&(c==6)
w=p[k];x,y,z=w.T;u=(x-y-87)*.7071;d=(x+y-9)*.7071
a=np.c_[u,d,np.ones_like(x)]
g=np.random.default_rng(77)
pool=np.ones(len(u),bool)
for _ in range(3):
 best=0
 if sum(pool)<3:break
 for j in range(1000):
    k=g.choice(np.flatnonzero(pool),3,replace=False)
    try:f=np.linalg.solve(a[k],z[k])
    except:continue
    sel=(abs(a@f-z)<.079)&pool
    if sel.sum()>best:best=sel.sum();q=sel
 if best<5:break
 f=np.linalg.lstsq(a[q],z[q],rcond=None)[0]
 print(f,best,np.round(np.percentile(np.c_[u[q],d[q],z[q]],[0,100],axis=0),2))
 pool[q]=False
a=(x-y-87)*np.sqrt(.5);y=(x+y-9)*np.sqrt(.5)+.5016+.10864*a
e=41.945+.01084*a+np.minimum(-.82439*y,.91626*y)-z
print(len(e),'résidus absolus sous 8 cm',sum(abs(e)<.08),np.percentile(abs(e),[50,90]))
