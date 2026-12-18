"""Surfaces de parement comparées aux mêmes points du LiDAR HD. Une case mesure quatre centimètres."""
import numpy as np,json
from pathlib import Path
from releve import projeter,local
D=Path(__file__).resolve().parents[1]
def triangles(o):
    m=o.data;m.calc_loop_triangles()
    v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
    f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
    t=np.array(o.matrix_world)
    return local(v@t[:3,:3].T+t[:3,3])[f].astype('f')
def bilan(bas,haut,baies):
    data=np.load(D/'Mesures/Fanils.npz')
    x,y,z=local(data['cm']*.01).T
    ok=(x>-11.06)&(x<19.18)&(y>2.75)&(y<3.67)&(z>10.84)&((z<17.78)|((x>6.28)&(z<21.18)))
    for n,u,w,h,H in baies:
        if n!='Retour':ok&=~((abs(x-u)<w/2+.10)&(z>h-.11)&(z<H+.1))
    x,y,z=x[ok],y[ok],z[ok]
    J=((x+20)*25).astype(int);I=((z-3)*25).astype(int)
    a=projeter(bas)[I,J];b=projeter(haut)[I,J]
    m=np.isfinite(a)&np.isfinite(b)
    def mesures(t):
        return dict(points=int(t.sum()),avant=[round(v,4)for v in np.percentile(abs(a[t]-y[t]),[50,90])],apres=[round(v,4)for v in np.percentile(abs(b[t]-y[t]),[50,90])])
    r=dict(selection=len(x),total=mesures(m),aile=mesures(m&(x<6.08)),pavillon=mesures(m&(x>=6.08)),profils=[])
    for i in range(-11,19):
        t=m&(x>=i)&(x<i+1)
        if not t.any():continue
        r['profils'].append([i+.5]+[round(float(np.median(k[t])),4) for k in (y,a,b)])
    print('Mesure',r['total'],r['aile'],r['pavillon'])
    return r
