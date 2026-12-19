"""Contrôle des rayons du parapet de Gabriel sur son arc nord."""
import numpy as np,csv
from altitude import tableau
with np.load('ign.npz')as a:
    (x,y,z),(c,r,b)=(a['xyz']*.01).T,a['feat'].T
X,Y=-114.037,-49.005
rayon=np.hypot(x-X,y-Y)
phi=np.degrees(np.arctan2(y-Y,x-X))%360
k=(rayon>6.5)&(rayon<11)&(phi>0)&(phi<360)&(z>5)
rho=np.arange(6.5,12,.033)
liste=[]
def appui(z,M):
    return float(np.round(rho[np.nonzero((z>=M))[0][-1]],2)) if np.any(z>=M)else None
def limite(a,sel,how):
    if not np.any(sel):return None
    return round(float(how(a[sel])),3)
ph=np.arange(0.,360,2)
u=np.radians(ph)
i,j=(1820+(X+np.outer(np.cos(u),rho))*10).astype(int),(1750-(Y+np.outer(np.sin(u),rho))*10).astype(int)
alt=[np.load(t+'.npz')['z'][j,i] for t in ('avant-z','cmn','apres-z')]
for n,a in enumerate(ph):
    m=k&(abs(phi-a)<1)
    sol=m&(z<8.1)&(c==2)
    haut=m&(z>16.1)&(z<20.5)
    liste.append([a,sol.sum(),limite(rayon,sol,np.min),haut.sum(),limite(rayon,haut,np.max),limite(z,haut,np.max)]+[appui(f[n],16.1)for f in alt])
tableau('rayons-gabriel.csv','angle_deg,n_sol,r_min_sol_m,n_haut,r_max_haut_m,z_max_haut_m,r_v56_m,r_cmn_m,r_v57_m',liste)
for l in liste:
    if 68<=l[0]<=116:print(' '.join(str(v)for v in l))
