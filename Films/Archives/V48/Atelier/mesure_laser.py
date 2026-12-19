"""Écarts de profondeur des premiers impacts avec les retours IGN proches des nus.
Ce contrôle ne mesure pas les intérieurs et ne constitue pas une validation indépendante.
"""
from controles import sous_ensemble
from ensemble import B,L,G,D
import numpy as np,csv,json
def comparer(sc,nom):
    x,y,z=np.load(D/'ign.npz')['xyz'].T*.01
    lignes=[];talus=[]
    for f,bas,haut,etudes in [
        (B,[-54,-32,66],[-37,-19,70],[('Galerie',-4.04,5.45,67.523,68.91,-.051)]),
        (G,[-25,-34,65],[-7,-26,82],[('Gaultier ouest',-22.139,-19.992,69.2,76.91,-.701),
            ('Gaultier est',-16.655,-12.648,69.3,75.18,-.316),
            ('Pied du Gaultier',-16.655,-12.648,65.713,69.3,None)]),
        (L,[28,-23,66],[47,0,85],[('Logis',.019,6.931,68.316,76.626,.014),
            ('Contrefort',7.23,10.413,67.84,73.35,2.046),
            ('Logis nord',10.77,12.78,68.063,76.605,.014)])]:
        u,d=f.uv(x,y)
        cast=sous_ensemble(sc,bas,haut)
        for n,a,b,h,H,e in etudes:
            pente=e is None
            if pente:
                nu=sous_ensemble(sc,[-17.1,-34.,65.],[-12.,-26.,70.],('V47 • 14','V47 • 15','V47 • 16'))
                e=1.362-(z-65.317)*1.682/5.209
            idx=np.flatnonzero((u>a)&(u<b)&(z>h)&(z<H)&(abs(d-e)<.4))
            sens=(0.,1.,0.)if f is G else(-f.s,f.c,0.)
            for j in idx:
                E=e[j]if pente else e
                p=f(u[j],E+1.45,z[j])
                o,t=cast(p,sens,3.3,True)
                lignes.append((n,int(j),u[j],d[j],z[j],(E+1.45-t-d[j]) if o!='vide' else '',o))
                if pente:
                    obj,dist=nu(p,sens,3.3,True)
                    talus.append((int(j),o,obj,(E+1.45-dist-d[j]) if obj!='vide' else ''))
            if pente:del nu
        if f is L:
            # Coupe verticale du versant extérieur, en excluant la souche.
            prevu=77.336+(d+.296)*(81.173-77.336)/(-3.682+.296)+.026
            for j in np.flatnonzero((u>.06)&(u<12.904)&(d<-.335)&(d>-3.563)&
                         ((u<9.20)|(u>10.38))&(abs(z-prevu)<.4)):
                o,t=cast((x[j],y[j],prevu[j]+1.45),(0.,0.,-1.),3.3,True)
                lignes.append(('Versant du logis',int(j),u[j],d[j],z[j],(prevu[j]+1.45-t-z[j]) if o!='vide' else '',o))
        del cast
    with (D/('Mesures/laser-'+nom+'.csv')).open('w')as f:
        w=csv.writer(f);w.writerow(['secteur','point_IGN','u','d','z','ecart_m','premier_impact'])
        w.writerows(lignes)
    with (D/('Mesures/talus-'+nom+'.csv')).open('w')as f:
        w=csv.writer(f);w.writerow(['point_IGN','visible','sans_vegetation_V47','ecart_m']);w.writerows(talus)
    print('Lidar',nom,len(lignes))
