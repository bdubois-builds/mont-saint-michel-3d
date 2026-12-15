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

def etalon(im,i,z,pose=None):
    from atmosphere import rai
    pose=pose or poses[i]
    h,w=im.shape[:2]
    gris=cv.transform(im,np.float32([[.0722,.7152,.2126]]))
    contour=np.clip(gris-cv.GaussianBlur(gris,(0,0),1.05),-.058,.058)
    ton=gris+.23*contour
    sat=.943
    result=cv.addWeighted(im,sat,cv.cvtColor(ton-sat*gris,cv.COLOR_GRAY2BGR),1.,0)
    # Conserver le modelé dans la pierre et séparer la pénombre du jour.
    gain=.28*ton*(1-ton)*(ton-.46)
    t=np.clip(ton,0,1)
    result[:,:,0]+=gain+.022*(1-t)**3-.006*t*t
    result[:,:,1]+=gain+.006*(1-t)**2
    result[:,:,2]+=gain+.009*t*t
    miniature=cv.resize(ton,(w//6,h//6),interpolation=cv.INTER_AREA)
    points=np.maximum(miniature-.749,0)**1.5
    lumi=cv.GaussianBlur(points,(0,0),2.2)*.251+cv.GaussianBlur(points,(0,0),12)*.38
    diffusion=cv.resize(lumi,(w,h),interpolation=cv.INTER_LINEAR)
    diffusion+=.019*(1-np.exp(-np.minimum(z,26.)/23.))
    result+=diffusion[:,:,None]*np.float32((.75,.90,1.))
    if pose['plan']!=1:
        passage=rai(pose,matrice(pose),z)
        force=float(os.getenv('DIFFUSION','.0109'))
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
    prefix='c'
    im=source(i,prefix)
    z=OpenEXR.File(f'z{i:04d}.exr').channels()['V'].pixels.astype('f')
    assert z.shape==im.shape[:2] and not np.isnan(z).any()
    return etalon(im,i,z)
