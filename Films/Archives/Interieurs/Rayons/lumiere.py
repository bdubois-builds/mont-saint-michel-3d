"""Montage à 24 i/s. Traitement des images AgX 16 bits avant compression vidéo.
La passe V est la distance au premier plan lisible dans Cycles, en mètres.
"""
import os,sys,json,math,time
from pathlib import Path
import numpy as np, cv2 as cv,OpenEXR
cv.setNumThreads(1)
poses=json.loads(Path('parcours.json').read_text())
def matrice(p):
    w,x,y,z=p['rotation']
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],np.float32)

def obturateur(image,i,z):
    """Intégrer l'exposition de la caméra en tenant compte des variations de profondeur.
    Exposition centrée sur 36 % de la durée d’une image, pas d'échantillonnage au-delà d'un changement de plan.
    """
    h,w=image.shape[:2]
    a,b=i-1,i+1
    if i==0 or poses[i].get("plan")!=poses[i-1].get("plan"):a=i
    if b==len(poses) or poses[i].get("plan")!=poses[b].get("plan"):b=i
    p=poses[i];fx=w*p['lens']/36.
    x=np.arange(w,dtype='f')[None,:];y=np.arange(h,dtype='f')[:,None]
    dx=(x+.5-w*.5)/fx;dy=-(y+.5-h*.5)/fx
    iz=np.sqrt(1+dx*dx+dy*dy)/np.maximum(z,.12)
    def project(q):
        r=matrice(q).T
        M=r@matrice(p)
        t=r@np.array(np.subtract(p['eye'],q['eye']),'f')
        def comp(j):
            return M[j,0]*dx+M[j,1]*dy-M[j,2]+t[j]*iz
        f=w*q['lens']/36./np.maximum(-comp(2),.25)
        return f*comp(0),-f*comp(1)
    xa,ya=project(poses[a]);xb,yb=project(poses[b])
    duree=(.36)/(b-a)
    vx=(xb-xa)*duree;vy=(yb-ya)*duree
    # Limiter les traînées aux bords, près des colonnettes et des piliers.
    diam=cv.magnitude(vx,vy)
    maxi=26
    k=1/np.sqrt(1+diam*diam/(maxi*maxi));vx*=k;vy*=k
    n=min(27,2*int(np.max(diam[::12,::12])*.55+.5)+1)
    if n<3:return image
    lin=image*image
    total=lin.copy()
    for j in range(1,n//2+1):
        for u in (-j/n,j/n):
            total+=cv.remap(lin,x+u*vx,y+u*vy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    return np.sqrt(total*(1./n))

def etalon(im,i,z,pose=None):
    from atmosphere import rai
    pose=pose or poses[i]
    ref=pose['shot']=='refectoire'
    h,w=im.shape[:2]
    gris=cv.transform(im,np.float32([[.0722,.7152,.2126]]))
    contour=np.clip(gris-cv.GaussianBlur(gris,(0,0),1.05),-.058,.058)
    ton=gris+.23*contour
    sat=.936 if ref else .92
    result=cv.addWeighted(im,sat,cv.cvtColor(ton-sat*gris,cv.COLOR_GRAY2BGR),1.,0)
    # Conserver le modelé dans la pierre et séparer la pénombre du jour.
    gain=.39*ton*(1-ton)*(ton-.46)
    t=np.clip(ton,0,1)
    result[:,:,0]+=gain+.029*(1-t)**3-.019*t*t
    result[:,:,1]+=gain+.006*(1-t)**2
    result[:,:,2]+=gain+.022*t*t
    miniature=cv.resize(ton,(w//6,h//6),interpolation=cv.INTER_AREA)
    points=np.maximum(miniature-.705,0)**1.5
    lumi=cv.GaussianBlur(points,(0,0),2.2)*.49+cv.GaussianBlur(points,(0,0),12)*.48
    diffusion=cv.resize(lumi,(w,h),interpolation=cv.INTER_LINEAR)
    diffusion+=.024*(1-np.exp(-np.minimum(z,120.)/24.))
    result+=diffusion[:,:,None]*np.float32((.75,.90,1.))
    if ref and pose['plan']!='La grisaille':
        passage=rai(pose,matrice(pose),z)
        force=float(os.getenv('DIFFUSION','.144' if pose['plan']=='La chaire du lecteur' else '.109'))
        intensite=1.-np.exp(-force*passage)
        result+=((.98-result)*intensite[:,:,None])*np.float32((.58,.84,1.))
    y,x=np.ogrid[-1.:1.:complex(h),-1.:1.:complex(w)]
    result*=(1.-.073*(.63*x*x+.49*y*y)**1.55).astype('f')[:,:,None]
    return (np.clip(result,0.,1.)*65535+.5).astype(np.uint16)

def source(i,name):
    p=Path(f'{name}{i:04d}.png')
    for e in range(600):
        if p.with_suffix('.ok').exists():break
        time.sleep(2)
    else:raise RuntimeError(p)
    a=cv.imread(str(p),-1)
    assert a.dtype==np.uint16 and a.shape==(1072,2560,3),p
    return a.astype('f')*(1./65535)


def plan(i):
    prefix='v'
    im=source(i,prefix)
    z=OpenEXR.File(f'z{prefix}{i:04d}-0398.exr').channels()['V'].pixels.astype('f')
    assert z.shape==im.shape[:2] and not np.isnan(z).any()
    im=obturateur(im,i,z)
    return etalon(im,i,z)
