"""Diffusion additionnelle du jour entre les lancettes du sud et le premier obstacle.
L'éclairage direct des surfaces et la réponse du verre sont rendus par Cycles.
"""
import json,math
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np

@lru_cache(1)
def visibilite():
    spec=json.loads(Path('sud.json').read_text())
    M=np.float32(spec['matrice'])
    d=np.float32(spec['direction'])
    def preparer(g):
        # Diffusion latérale de la pénombre à trois distances de la baie.
        couches=[]
        for q,sigma in [(1.,.016),(5.,.038),(9.,.077)]:
            a=np.clip((g-q)*.63+.5,0.,1.)
            if q==1:a=np.clip((g-1.5)*.84+.5,0.,1.)
            a=np.pad(a,24)
            couches.append(cv.GaussianBlur(a,(0,0),sigma*47/.372,sigmaY=sigma*191/3.521))
        return cv.merge(couches)
    return M,d,[(fen,preparer(g))for fen,g in zip(spec['ouvertures'],np.load('sud.npy')) if g.max()>1.8]

def rai(p,rotation,z):
    M,v,baies=visibilite()
    H,W=z.shape
    h,w=H//4,W//4
    f=w*p['lens']/36
    x=(np.arange(w,dtype='f')[None,:]+.5-.5*w)/f
    y=(.5*h-np.arange(h,dtype='f')[:,None]-.5)/f
    inv=1./np.sqrt(1+x*x+y*y)
    dx,dy,dz=[(a*x+b*y-c)*inv for a,b,c in M[:3,:3].T@rotation]
    ex,ey,ez=M[:3,:3].T@(np.float32(p['eye'])-M[:3,3])
    fin=cv.resize(np.minimum(z,47.),(w,h),interpolation=cv.INTER_NEAREST)
    q0=(ey+3.101)/v[1]
    q1=dy/v[1]
    u1=dx-q1*v[0]
    v1=dz-q1*v[2]
    total=np.zeros((h,w),'f')
    for (X,Y,a0,b0,c0,L),trans in baies:
        u0=ex-X-v[0]*q0
        t0=ez-a0-v[2]*q0
        a=np.zeros_like(fin);b=fin.copy()
        for base,pente,lo,hi in [(q0,q1,.02,10.1),(u0,u1,-L/2-.15,L/2+.15),(t0,v1,-.13,c0-a0+.13)]:
            invp=1./np.where(abs(pente)<1.e-7,1.e-7,pente)
            m=(lo-base)*invp;n=(hi-base)*invp
            a=np.maximum(a,np.minimum(m,n));b=np.minimum(b,np.maximum(m,n))
        pts=np.where(a<b)
        if not len(pts[0]):continue
        deb=a[pts];pas=(b[pts]-deb)/28.
        us=u1[pts];ts=v1[pts];qs=q1[pts]
        fourni=np.zeros_like(deb)
        for k in range(28):
            t=deb+pas*(k+.5)
            q=q0+qs*t
            U=(u0+us*t)*(47./L)+47.5
            V=(t0+ts*t)*(191./(c0-a0))+24
            dim=((U.size+255)//256,256)
            p0,p1,p2=cv.remap(trans,np.resize(U,dim),np.resize(V,dim),cv.INTER_LINEAR).reshape(-1,3)[:U.size].T
            flux=p0+np.clip((q-1)*.25,0,1)*(p1-p0)+np.clip((q-5)*.25,0,1)*(p2-p1)
            fourni+=flux*np.clip((10.-q)*.9,0.,1.)
        total[pts]+=fourni*pas
    g=.32
    phase=(1-g*g)/np.maximum(.1,1+g*g+2*g*(dx*v[0]+dy*v[1]+dz*v[2]))**1.5
    coeff=phase*total
    return cv.resize(cv.GaussianBlur(coeff,(0,0),.85),(W,H),interpolation=cv.INTER_LINEAR)
