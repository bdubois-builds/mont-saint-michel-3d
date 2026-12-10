import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
A=np.load('/workspace/msm-lidar/mont_pts.npy',mmap_mode='r')
X,Y,Z,C=A[:,0],A[:,1],A[:,2],A[:,3]
CLS={1:'non classe',2:'sol',3:'veg. basse',4:'veg. moyenne',5:'veg. haute',6:'bati',9:'eau',17:'pont',67:'virtuel'}
def sel(x0,x1,y0,y1,z0=-1e9,z1=1e9):
    m=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)&(Z>=z0)&(Z<=z1)
    return np.asarray(A[m])
def topdown(P,x0,x1,y0,y1,res=0.25,mode='max'):
    nx=int((x1-x0)/res);ny=int((y1-y0)/res)
    ix=np.clip(((P[:,0]-x0)/res).astype(int),0,nx-1);iy=np.clip(((P[:,1]-y0)/res).astype(int),0,ny-1)
    g=np.full((ny,nx),np.nan,np.float32)
    o=np.argsort(P[:,2]) if mode=='max' else np.argsort(-P[:,2])
    g[iy[o],ix[o]]=P[o,2]
    return g
def shade(g,res,ax,extent,cmap='terrain',vmin=None,vmax=None):
    gg=np.where(np.isnan(g),np.nanmin(g) if np.isfinite(g).any() else 0,g)
    ls=LightSource(azdeg=315,altdeg=40)
    rgb=ls.shade(gg,plt.get_cmap(cmap),vert_exag=1.5,dx=res,dy=res,blend_mode='overlay',vmin=vmin,vmax=vmax)
    rgb[np.isnan(g)]=(0.1,0.1,0.1,1)
    ax.imshow(rgb,origin='lower',extent=extent,interpolation='nearest')
def elevation(P,hax,hmin,hmax,zmin,zmax,depthax,view_sign,res=0.2):
    """vue en elevation : abscisse=hax, ordonnee=z ; couleur=profondeur selon depthax ; on garde le point le plus proche de l'observateur (view_sign=+1 : observateur du cote +depthax)."""
    nx=int((hmax-hmin)/res);nz=int((zmax-zmin)/res)
    h=P[:,hax];d=P[:,depthax]*view_sign
    ix=((h-hmin)/res).astype(int);iz=((P[:,2]-zmin)/res).astype(int)
    m=(ix>=0)&(ix<nx)&(iz>=0)&(iz<nz)
    ix,iz,d=ix[m],iz[m],d[m]
    img=np.full((nz,nx),np.nan,np.float32);cnt=np.zeros((nz,nx),np.int32)
    o=np.argsort(d)
    img[iz[o],ix[o]]=d[o]
    np.add.at(cnt,(iz,ix),1)
    return img,cnt
