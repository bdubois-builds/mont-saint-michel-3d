"""Planche technique à partir des seuls triangles V55, avec une couleur par métier."""
import json,ctypes as ct
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from repere import D

raster=ct.CDLL(str(D/'relief.so')).projet
raster.argtypes=[ct.c_int]*5+[ct.c_void_p]*6;raster.restype=None
s=json.load(open('secteur-apres.json'))
a=np.load('secteur-apres.npz')
v=[];t=[];idx=[];n=0
for id,d in s.items():
    if d[0].startswith('V55 • '):
        q=a[id+'v'];f=a[id+'t']
        v.append(q);t.append(f+n);n+=len(q)
        i=int(d[0].split()[2])
        idx.extend([i]*len(f))
p=np.ascontiguousarray(np.vstack(v),'f');t=np.ascontiguousarray(np.vstack(t),'i')
idx=np.array(idx)
assert len(set(idx))==26
k=(p[t,0]>-54).all(1)
t=t[k];idx=idx[k]
u,t=np.unique(t,return_inverse=True)
p=np.ascontiguousarray(p[u]);t=np.ascontiguousarray(t.reshape(-1,3),'i')
codes=np.arange(len(t),dtype='I')+1
triangles=p[t]
norm=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
norm/=np.maximum(1.e-9,np.linalg.norm(norm,axis=1)[:,None])
def vue(angle,ele,nom):
    u,v=np.radians([angle,ele])
    s,c=np.sin(u),np.cos(u)
    rep=np.array([[-c,s,0],[s*np.sin(v),c*np.sin(v),-np.cos(v)],[s*np.cos(v),c*np.cos(v),np.sin(v)]])
    x=p@rep.T
    k=min((2310-96)/np.ptp(x[:,0]),(2860-96)/np.ptp(x[:,1]));w=round(np.ptp(x[:,0])*k+96)
    h=round(np.ptp(x[:,1])*k+96)
    r=rep.copy();r[:2]*=k
    cam=np.ascontiguousarray(np.c_[r,[48-x[:,0].min()*k,48-x[:,1].min()*k,0]],'f')
    z=np.full((h,w),-600.,'f');ids=np.zeros((h,w),'I')
    raster(len(p),len(t),1,w,h,*(a.ctypes.data for a in (cam,p,t,codes,z,ids)))
    sel=ids>0
    soleil=np.array([-.77,.11,.724]);soleil/=np.linalg.norm(soleil)
    lum=.66+.31*np.maximum(0,norm@soleil)+.091*norm[:,2]
    rgb=np.tile([220,197,161],(len(t),1))
    rgb[np.isin(idx,[2,3,7,13,15,16])]=[233,216,184]
    rgb[np.isin(idx,[9,10,18,19,20])]=[118,156,159]
    rgb[np.isin(idx,[4,5,6,14,17])]=[53,86,93]
    rgb[idx>=22]=[86,128,65]
    # Relief et ombre de contact, indépendants de la teinte de contrôle.
    q=np.where(sel,z,0.)
    ao=np.zeros_like(z)
    for rayon,coef in [(1,.15),(4,.13),(13,.15),(30,.11)]:
        moyen=gaussian_filter(q,rayon)/np.maximum(.00001,gaussian_filter(sel.astype('f'),rayon))
        ao+=coef*np.clip((moyen-q)*k/rayon,0.,1.)
    result=np.zeros((h,w,3),'B');result[:]=[249,247,239]
    result[sel]=np.clip((lum[:,None]*rgb)[ids[sel]-1]*(1.-ao[sel,None]),0,255)
    Image.fromarray(result).resize((round(w*2/3),round(h*2/3)),Image.Resampling.LANCZOS).save(D/'Images'/('Axo-'+nom+'.jpg'),quality=96)
    print(nom,h,len(t))
vue(215,26,'Ouest')
vue(159,42,'Mur')
