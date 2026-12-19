"""Comparaison à population constante sur les scènes entières depuis les deux atlas."""
from pathlib import Path
import numpy as np,csv,json,sys
from collections import Counter
from repere import *
from shapely import Polygon,contains_xy
def mesure(n):
    A=np.load(n+'.npz')
    F=A['r'][0];Z=A['d'][0];I=A['ids'][0]
    assert np.allclose(F[2],[0,0,1,0],atol=1.e-6)
    return Z,I,F,json.load(open(n+'.json'))
def rayon(a,x,y):
    Z,I,F,l=a
    u,v=np.rint(F[:2,:2]@np.asarray([x,y])+F[:2,3,None]).astype(int)
    return Z[v,u].astype(float),np.array([l[c//4096][0]for c in I[v,u]])
def grille():
    a=np.load('ign.npz')
    s=a['feat'];k=(s[:,0]==6)&(s[:,1]==1)
    b=s[k,2];xyz=a['xyz'][k].astype(float)*.01
    X,Y,Z=xyz.T;x,y=local(xyz).T
    # Inclure les deux marches et tous les ressauts en conservant une marge aux parapets.
    cadre=Polygon([(1.10,-8.51),(15.75,-8.51),(26.4,-8.24),(32.51,-7.64),
        (32.51,5.32),(24.05,6.36),(24.05,17.19),(1.10,17.19)])
    sel=contains_xy(cadre,x,y)
    X,Y,Z,b=[p[sel]for p in (X,Y,Z,b)]
    u,v=X*2,Y*2
    cod=(np.floor(u).astype(int)+400)*8192+np.floor(v).astype(int)*4+b-21
    q=np.lexsort(((u%1-.5)**2+(v%1-.5)**2,cod))
    j=q[np.unique(cod[q],return_index=True)[1]]
    return np.c_[X[j],Y[j],Z[j],b[j]]
def bilan(e):
    return [round(float(x),4)for x in (np.median(e),np.median(abs(e)),np.quantile(abs(e),.90),np.max(abs(e)))]
def comparer(p,nom,a,b,resultat,csvpoints=None,localiser=False):
    x,y,z,bande=p.T;U,N=local(p).T
    z1,o1=rayon(a,x,y);z2,o2=rayon(b,x,y)
    if localiser:
        noms=np.array(['Terrasse']*len(x),dtype='U18')
        noms[(U>15.22)&(U<23.7)&(N>-4.88)&(N<3.42)]='Degré central'
        noms[(U>22.54)&(U<=24.5)&(N>5.53)&(N<8.8)]='Passage nord'
        noms[(N>7.83)&(N<11.43)&(U<20)]='Ressauts'
    if csvpoints is not None:
        for j in range(len(z)):
            csvpoints.writerow([noms[j] if localiser else nom,int(bande[j]),*[round(float(h[j]),4)for h in (x,y,z,U,N,z1,z2,z1-z,z2-z)],o1[j],o2[j]])
    for cle in [nom]+(['Degré central','Passage nord','Ressauts'] if localiser else []):
        bloc={};selection=np.ones(len(x),bool) if cle==nom else noms==cle
        for label,test in [('ensemble',selection),('21',selection&(bande==21)),('22',selection&(bande==22))]:
            bloc[label]=dict(n=int(test.sum()),avant=bilan((z1-z)[test]),apres=bilan((z2-z)[test]))
        bloc['avant_objets']=Counter(o1[selection]);bloc['apres_objets']=Counter(o2[selection])
        print(cle,bloc['ensemble']);resultat[cle]=bloc
if __name__=='__main__':
    a=mesure('avant');b=a if 'avant' in sys.argv else mesure('apres');d={}
    alerte=np.loadtxt('Mesures/alerte.csv',skiprows=1,delimiter=',')
    with open('Mesures/points.csv','w',newline='')as f:
        t=csv.writer(f);t.writerow('secteur bande x y z_lidar u_local v_local z_avant z_apres erreur_avant erreur_apres objet_avant objet_apres'.split())
        comparer(grille(),'Terrasse entière',a,b,d,t,True)
    with open('Mesures/carre.csv','w',newline='')as f:
        t=csv.writer(f);t.writerow('secteur bande x y z_lidar u_local v_local z_avant z_apres erreur_avant erreur_apres objet_avant objet_apres'.split())
        comparer(alerte,'Carré initial',a,b,d,t)
    assert round(d['Carré initial']['ensemble']['avant'][0],2)==.52
    if 'avant' not in sys.argv:
        for v in d.values():
            assert v['ensemble']['apres'][1]<v['ensemble']['avant'][1]
        Path('Mesures/ecarts.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

