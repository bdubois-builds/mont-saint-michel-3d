"""Montage à 24 i/s. Traitement des images AgX 16 bits avant compression vidéo.
La passe V est la distance au premier plan lisible dans Cycles, en mètres.
"""
import os,sys,json,math,time
from pathlib import Path
import numpy as np, cv2 as cv,OpenEXR
cv.setNumThreads(1)
poses=json.loads(Path('vol.json').read_text())
def lisse(a,b,x):
    u=max(0.,min(1.,(x-a)/(b-a)))
    return u*u*(3-2*u)
def matrice(p):
    w,x,y,z=p['rotation']
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],np.float32)

def obturateur(image,i,z):
    """Intégrer l'exposition de la caméra en tenant compte des variations de profondeur.
    Demi-ouverture centrée, pas d'échantillonnage au-delà d'un changement de plan.
    """
    h,w=image.shape[:2]
    a,b=i-1,i+1
    if i in (0,877,1944,2016):a=i
    if b in (877,1944,2016,2088):b=i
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
    duree=(.33 if i<816 else .26 if i<1750 else .32)/(b-a)
    vx=(xb-xa)*duree;vy=(yb-ya)*duree
    # Limiter les traînées aux bords, notamment au franchissement du portail.
    diam=cv.magnitude(vx,vy)
    maxi=29 if i<816 else 24
    k=1/np.sqrt(1+diam*diam/(maxi*maxi));vx*=k;vy*=k
    n=min(27,2*int(np.max(diam[::12,::12])*.55+.5)+1)
    if n<3:return image
    lin=image*image
    total=lin.copy()
    for j in range(1,n//2+1):
        for u in (-j/n,j/n):
            total+=cv.remap(lin,x+u*vx,y+u*vy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    return np.sqrt(total*(1./n))

def etalon(im,i,z=None):
    h,w=im.shape[:2]
    y,x=np.ogrid[-1.:1.:complex(h),-1.:1.:complex(w)]
    x=x.astype('f');y=y.astype('f')
    aurore=1-lisse(305,524,i)
    nef=lisse(1750,1790,i)*(1-lisse(1944,1945,i))
    couchant=float(i>=2016)
    # Un léger contraste local préserve les plombs, sans bord blanc sur les silhouettes.
    gris=cv.transform(im,np.float32([[.0722,.7152,.2126]]))
    clair=cv.GaussianBlur(gris,(0,0),1.18)
    contour=np.clip(gris-clair,-.034,.034)
    ton=gris+.16*contour
    sat=.946-.055*aurore+.026*nef
    result=cv.addWeighted(im,sat,cv.cvtColor(ton-sat*gris,cv.COLOR_GRAY2BGR),1.,0)
    # Densité de la pierre, ombres froides, hauts tons de fin de journée.
    gain=.27*ton*(1-ton)*(ton-.36)
    gain-=.021*aurore*ton
    t=np.clip(.18+ton*.98,0,1)
    forces=(.026+.046*aurore+.047*nef+.024*couchant)
    jaune=forces*(t*t)
    bleu=.020*(1-t)**2
    result[:,:,0]+=gain+bleu-.94*jaune
    result[:,:,1]+=gain+.18*bleu+.045*jaune
    result[:,:,2]+=gain-.32*bleu+.91*jaune
    if aurore:
        soleil=np.exp(-1.5*((x-.72)**2+(.54*y-.15)**2))*aurore
        result+=((ton*.079+.018)*soleil)[:,:,None]*np.float32((-.20,.42,.98))
    # Diffusion très locale des hautes lumières et voile large plus léger.
    miniature=cv.resize(ton,(w//6,h//6),interpolation=cv.INTER_AREA)
    points=np.maximum(miniature-(.685 if nef else .74),0)**1.45
    mist=cv.GaussianBlur(points,(0,0),2.25)
    fond=cv.GaussianBlur(points,(0,0),15)
    lueur=(.28+.29*nef+.22*couchant)*mist+(.32+.86*nef+.66*couchant)*fond
    diffusion=cv.resize(lueur,(w,h),interpolation=cv.INTER_LINEAR)
    if z is not None:
        distance=np.clip(z,0,4000)
        if 350<=i<1270:
            diffusion+=.034*lisse(350,460,i)*(1-lisse(1180,1270,i))*(1-np.exp(-distance/700))
        if 1750<=i<2016:
            diffusion+=(1-np.exp(-distance/27))*(.025+.014*nef)
    result+=diffusion[:,:,None]*np.float32((.60,.86,1.))
    if z is not None and 1750<=i<1944:
        from faisceau import rais
        fluence=rais(poses[i],matrice(poses[i]),z)
        # La réponse est plus douce près de la voûte, où augmente la diffusion vers l'avant.
        intensite=lisse(1749,1772,i)
        direct=.224*(1.-np.exp(-(6.4-3.6*lisse(1812,1875,i))*fluence))*intensite
        gain=1.-intensite*(.17-.115*ton)
        result*=gain[:,:,None]
        result+=direct[:,:,None]*np.float32((.19,.63,1.))
        result+=diffusion[:,:,None]*intensite*np.float32((-.19,.11,.46))
    # Étaler la disparition du reflet du vitrage sur le passage entre les deux files.
    if 873<=i<884:
        correction=.078*(float(i>=877)-lisse(873,884,i))
        result+=correction*np.float32((1.04,1.,.94))
    # Épaulement doux sur les hautes lumières.
    t=np.maximum(result-.89,0)
    result=result-t+.11*(1-np.exp(-t/.11))
    masque=1.-.079*(.70*x*x+.52*y*y)**1.55
    result*=masque[:,:,None]
    result*=lisse(-3,29,i)*(1-lisse(2073,2087,i))
    return (np.clip(result,0,1)*65535+.5).astype(np.uint16)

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
    if i>=2088:
        a=cv.imread('carton.png')
        gain=lisse(2087,2098,i)*(1.-lisse(2151,2160,i))
        return (a.astype('f')*(257.*gain)+.5).astype(np.uint16)
    if i<324:
        im=source(i,'m')
        z=None
    else:
        im=source(i,'v')
        z=OpenEXR.File(f'zv{i:04d}-0398.exr').channels()['V'].pixels.astype('f')
        assert z.shape==im.shape[:2] and not np.isnan(z).any()
        if i<352:
            t=lisse(324,351,i)
            im=cv.addWeighted(im,t,source(i,'m'),1-t,0.)
        im=obturateur(im,i,z)
    return etalon(im,i,z)

if __name__=='__main__':
    for a in sys.argv[1:]:
        i=int(a)
        t=time.time()
        img=plan(i)
        print(i,time.time()-t,img.mean()/65535,flush=True)
        cv.imwrite(os.getenv('TEMOIN','vu')+'%04d.jpg'%i,cv.resize(img,(1200,503),interpolation=cv.INTER_AREA).astype('f').__truediv__(257).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,95])
