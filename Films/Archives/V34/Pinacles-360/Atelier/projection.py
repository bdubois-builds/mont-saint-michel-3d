"""Lecture rectilinéaire d'une sphère sans recadrer ni corriger les fichiers maître."""
import math,json,os,sys,io,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
cfg=json.loads((root/'Mesures/reglages.json').read_text())
poses=cfg['postes']
def sortie():return Path(os.getenv('DOSSIER',root))
def fichier(p,mode):
    return root / ('Diffus' if mode else 'Photos') / (p['id']+'.jpg')
def dispo(p):return all(fichier(p,m).exists() for m in (0,1))
def lire(p,mode):
    with Image.open(fichier(p,mode))as image:
        assert image.size==((3072,1536)if mode else(6144,3072))
        assert b'GPano:ProjectionType="equirectangular"' in image.info['xmp']
        return np.asarray(image.convert('RGB'))
def rayons(w,h,pitch,yaw,fov):
    x=((np.arange(w,dtype=np.float32)+.5)*2/w-1)*math.tan(math.radians(fov/2))
    y=((h-(np.arange(h,dtype=np.float32)+.5)*2)/w*math.tan(math.radians(fov/2)))[:,None]
    a=math.radians(pitch)
    z=math.cos(a)-math.sin(a)*y
    t=math.sin(a)+math.cos(a)*y
    return (np.arctan2(x,z)/(2*math.pi)+.5+yaw/360)%1,.5-np.arctan2(t,np.hypot(x,z))/math.pi
def viser(img,p,w,h,yaw=0,pitch=None,fov=None):
    u,v=rayons(w,h,p['pitch'] if pitch is None else pitch,yaw,fov or p['fov'])
    H,W=img.shape[:2]
    x=u*W-.5
    y=(v*H-.5).clip(0,H-1)
    i=np.floor(x).astype('i')
    j=np.floor(y).astype('i')
    k=(i+1)%W
    l=np.minimum(j+1,H-1)
    dx=(x-i).astype('f')[:,:,None]
    dy=(y-j).astype('f')[:,:,None]
    return np.rint((1.-dy)*((1.-dx)*img[j,i]+dx*img[j,k])+dy*((1.-dx)*img[l,i]+dx*img[l,k])).astype('uint8')
def jpeg(m,q=93):
    f=io.BytesIO()
    Image.fromarray(m).save(f,format='JPEG',quality=q,subsampling=0,optimize=True)
    return f.getvalue()
if __name__=='__main__':
    x=poses[int(sys.argv[1])-1]
    w=int(sys.argv[2])
    h=round(w*9/16)
    views=[viser(lire(x,m),x,w,h) for m in [0,1]]
    sys.stdout.buffer.write(jpeg(np.vstack(views),88))
