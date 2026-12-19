"""Caler le rocher entre le Poulain et les logis. Le terrain existant est déformé en place."""
import numpy as np,sys
from scipy.spatial import cKDTree
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def main():
 a=np.load(D/'ign.npz')
 x,y,z=a['xyz'].T*.01;cl,n,b=a['feat'].T
 # Ignorer les bâtiments, le feuillage et les points du traîneau. Sol conservé aux limites.
 p=(cl==2)&(x>-77)&(x< -2)&(y>-57)&(y< -12)
 nuage=np.c_[x[p],y[p],z[p]]
 pts=np.load(D/'assises.npz')['70v'].astype(float)
 u,v,h=pts.T
 k=((u>-17)&(u< -5.75)&(v>-45)&(v< -28))|((u>-71)&(u< -62.1)&(v>-39)&(v< -18))
 u,v,h=pts[k].T;d,i=cKDTree(nuage[:,:2]).query(np.c_[u,v],8)
 def bord(q):return np.clip(q,0,1)
 poids=1/np.maximum(.21,d)**2
 laser=(poids*nuage[i,2]).sum(axis=1)/poids.sum(axis=1)
 correction=np.clip(laser-h,0,5.3)*bord((2.4-d[:,0])/.97)
 limite=np.where(u>-33,bord((u+17)/1.08)*bord(-5.75-u)*bord((v+45)/2)*bord(-28-v),bord((u+71)/2)*bord((-62.1-u)/1.3)*bord(v+39)*bord(-18-v))
 nouveau=correction*limite
 pts[k,2]+=nouveau
 # Coordonnées mondiales de la surface évaluée, résolution native. Les sommets fixes restent fixes.
 np.savez_compressed(D/'socle.npz',terrain=pts.astype('f'),delta=np.c_[pts[k,:2],nouveau][nouveau>.006].astype('f'),source=nuage.astype('f'))
 print('points ajustés',sum(nouveau>.006),'altitude diff',np.round(np.percentile(nouveau,[50,90,100]),3))
if __name__=='__main__':main()

