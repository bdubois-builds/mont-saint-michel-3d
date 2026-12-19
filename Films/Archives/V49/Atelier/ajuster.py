"""Ajustement itératif des sept plans sur les premiers retours des bandes 21 et 22."""
from profils import *
import numpy as np,csv
zones=[[(.6,4.25,-1.96,-.24),(.6,4.25,.27,2.04)],[(2,35,-5.8,-.2),(2,35,.2,5.8)],
       [(-5.99,.75,13.48,15.78),(-5.99,.75,16.16,18.9),(1,2.64,14.7,17.2)]]
if __name__=='__main__':
    A=np.load('ign.npz');T=A['feat'];X,Y,Z=A['xyz'][T[:,1]==1].astype(float).T*.01
    with open('Mesures/plans.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow('lieu pan u0 u1 v0 v1 premiers retenus a_fit b_fit c_fit a b c'.split())
        for (lieu,p),plages in zip(SITES,zones):
            x,y=p.local(X,Y)
            for j,(l,r,b,t) in enumerate(plages):
                Q=(x>=l)&(x<r)&(y>b)&(y<t)
                M=np.column_stack((x[Q],y[Q],np.ones(Q.sum())));h=Z[Q]
                k=np.ones(len(h),bool)
                for it in range(7):
                    a=np.linalg.lstsq(M[k],h[k],rcond=None)[0];e=h-M@a
                    k=np.abs(e)<max(.105,np.median(abs(e))*2.65)
                w.writerow([lieu,j+1,l,r,b,t,len(k),int(k.sum()),*a.round(6),*p.plans[j]])

