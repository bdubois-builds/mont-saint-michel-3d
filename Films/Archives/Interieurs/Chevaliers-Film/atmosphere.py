"""Diffusion légère dans l'air le long des rayons passant par la grande baie.
Calcul en repère de la salle, avec l'ombre des montants et des piles de la scène.
"""
import numpy as np
import cv2 as cv
from functools import lru_cache
@lru_cache(1)
def grille():
    a=np.load('ombre.npy')
    v=np.float32((1.,-.214,-.382))
    v/=np.linalg.norm(v)
    couches=[]
    for i in range(16):
        q=1.+i
        penombre=.0095+.0054*q
        couche=np.clip(a-q+.5,0.,1.)
        couches.append(cv.GaussianBlur(couche,(0,0),100*penombre))
    # Atlas d'ombres à intervalles d'un mètre le long de la direction incidente.
    return v,np.vstack([np.pad(c,22) for c in couches]+[np.zeros((525,475),'f')])

def rai(p,R,z):
    v,atlas=grille()
    H,W=z.shape
    h,w=H//4,W//4
    f=w*p['lens']/36
    x=(np.arange(w,dtype='f')[None,:]+.5-.5*w)/f
    y=(.5*h-np.arange(h,dtype='f')[:,None]-.5)/f
    inv=1./np.sqrt(1+x*x+y*y)
    dx,dy,dz=[(a*x+b*y-c)*inv for a,b,c in R]
    ex,ey,ez=p['eye']
    # Réduction de la passe de distance au pixel central de chaque bloc.
    fin=np.minimum(z[2::4,2::4],46.)
    q0=(ex+28.324)/v[0];q1=dx/v[0]
    u0=ey+10.665-q0*v[1];u1=dy-q1*v[1]
    t0=ez-1.86-q0*v[2];t1=dz-q1*v[2]
    a=np.zeros_like(fin);b=fin.copy()
    for base,pente,lo,hi in [(q0,q1,1.12,17.),(u0,u1,-.12,4.42),(t0,t1,-.12,4.92)]:
        invp=1./np.where(abs(pente)<1.e-7,1.e-7,pente)
        m=(lo-base)*invp;n=(hi-base)*invp
        a=np.maximum(a,np.minimum(m,n));b=np.minimum(b,np.maximum(m,n))
    pts=np.where(a<b)
    if not len(pts[0]):return np.zeros((H,W),'f')
    n=40
    debut=a[pts];pas=(b[pts]-debut)/n
    us=u1[pts];ts=t1[pts];qs=q1[pts]
    total=np.zeros_like(debut)
    def consulter(U,T):
        # Remplir la dernière ligne en dehors de l'image.
        return cv.remap(atlas,np.resize(U,dim),np.resize(T,dim),cv.INTER_LINEAR).reshape(-1)[:U.size]
    dim=((debut.size+255)//256,256)
    for k in range(n):
        t=debut+pas*(k+.5)
        q=q0+qs*t
        etage=np.minimum(np.floor(q),16.)
        U=(u0+us*t)*100+22
        T=(t0+ts*t)*100+22+525*(etage-1.)
        j=consulter(U,T)
        flux=j+(consulter(U,T+525.)-j)*(q-etage)
        total+=flux*np.clip((q-1.12)*1.45,0,1)
    g=.264
    phase=(1.-g*g)/(1.+g*g+2*g*(dx*v[0]+dy*v[1]+dz*v[2]))**1.5
    coeff=np.zeros_like(fin);coeff[pts]=total*pas*phase[pts]
    return cv.resize(cv.GaussianBlur(coeff,(0,0),.74),(W,H),interpolation=cv.INTER_LINEAR)
