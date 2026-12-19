"""V50 et V51 • comparaisons LiDAR et part de surface de relevé sur cinq projections."""
import numpy as np,csv,json,sys
from pathlib import Path
from repere import *
from PIL import Image
def projections(n):
    t=np.load(n+'-sud.npz')
    return t['ids'],t['d'],t['r'],json.load(open(n+'-sud.json'))
def stats(s):
    return dict(n=len(s),biais_m=float(np.median(s)),mae_m=float(np.mean(abs(s))),mediane_m=float(np.median(abs(s))),p90_m=float(np.percentile(abs(s),90)))
def profils(ax,ay,az):
    d=ay-.0151*(-ax-35.4)
    return {
        'Infirmeries':(ax>-41.35)&(ax<-29.49)&(d>15.58)&(d<19.13)&(az>84.7)&(az<90.2),
        'Oratoire':(ax>-14.78)&(ax<-8.21)&(ay>15.3)&(ay<19.99)&(az>82.4)&(az<84.9),
        'Nef':(ax>-28.55)&(ax<-6.58)&(ay+.04498*(ax+14.29)>1.)&(ay+.04498*(ax+14.29)<5.6)&(az>95.8)&(az<103.21),
        'Collatéral':(ax>-28.43)&(ax<-8.73)&(ay+.04*(ax+14)>6.68)&(ay+.04*(ax+14)<10.16)&(az>88.41)&(az<92.4)}
def abaque(X,t):
    ids,h,r,obs=t
    ij=np.rint(X@r[0,:2,:3].T+r[0,:2,-1]).astype(int)
    x,y=ij.T
    return h[0,y,x]+78.,ids[0,y,x]//4096
def analyse(n,m):
    titres=['V50','V51']
    p,q=projections(n),projections(m)
    assert np.array_equal(p[2],q[2])
    nuage=np.load('ign.npz')
    f=nuage['feat'];xyz=nuage['xyz'][(f[:,0]==6)&(f[:,1]==1)]*.01
    x,y,z=local(xyz).T
    etat={};zones={}
    with open('Mesures/points.csv','w',newline='')as file:
        w=csv.writer(file);w.writerow(['ouvrage','x_nef','sud','z_ign','z_V50','z_V51','objet_V50','objet_V51'])
        for nom,k in profils(x,-y,z).items():
            a,o=abaque(xyz[k],p);b,l=abaque(xyz[k],q)
            assert (o>0).all() and (l>0).all()
            for x0,y0,z0,u,v,j,r in zip(x[k],-y[k],z[k],a,b,o,l):
                w.writerow([nom]+[round(float(t),4) for t in (x0,y0,z0,u,v)]+[p[3][j][0],q[3][r][0]])
            etat[nom]={'V50':stats(a-z[k]),'V51':stats(b-z[k])}
    # Pour chaque rayon des 5 vues, sélectionner les coordonnées de la première surface V50.
    # Rechercher exactement le même pixel en V51, même en cas de décalage en profondeur.
    for t in [p,q]:
        assert t[0].shape==(5,1280,2336)
    def codes(t):return [i*4096+k for i,(o,mat,v)in enumerate(t[3])for k,g in enumerate(mat)if g.startswith('Granite, ardoise et jardins')]
    vieux,nouveau=codes(p),codes(q)
    def neuf(t):return [i for i,(o,mat,v)in enumerate(t[3])if o.startswith('V51 •')]
    ajouts=neuf(q)
    with open('Mesures/reprises.csv','w',newline='') as file:
        w=csv.writer(file);w.writerow(['zone','vue','V50_photo','V51_photo','V51_ajout','manques','recul_sup_1m'])
        for j,(a,b)in enumerate(zip(p[0],q[0])):
            v,u=np.nonzero(np.isin(a,vieux))
            r=p[2][j]
            pts=local((np.c_[u,v,p[1][j,v,u]]-r[:,3])@np.linalg.inv(r[:,:3].T))
            x,y,z=pts.T;d=-y
            zones0={
            'Clair-étage':(x>-28.64)&(x<-6.03)&(d+.0415*(x+14)>4.96)&(d+.0415*(x+14)<7.02)&(z>90.99)&(z<96.63),
            'Infirmeries':(x>-41.605)&(x<-29.07)&(d>15.56)&(d<19.54)&(z>84.94)&(z<89.97),
            'Façade':(x>-41.605)&(x<-31.67)&(d>18.566)&(d<19.89)&(z>76.28)&(z<84.94),
            'Transept':(x>-6.88)&(x<-5.25)&(d>13.541)&(d<20.193)&(z>83.37)&(z<96.059),
            'Oratoire':(x>-14.95)&(x<-7.815)&(d>14.996)&(d<20.359)&(z>78.941)&(z<84.45),
            'Collatéral':(x>-12.413)&(x<-6.69)&(d>10.052)&(d<12.46)&(z>80.23)&(z<88.57)}
            for name,k in zones0.items():
                stats0=zones.setdefault(name,dict(avant=0,apres=0,ajout=0,ciel=0,recul=0))
                U,V=u[k],v[k]
                data=b[V,U]
                compte=[len(U),np.isin(data,nouveau).sum(),np.isin(data//4096,ajouts).sum(),(data==0).sum(),(p[1][j,V,U]-q[1][j,V,U]>1).sum()]
                for t,y in zip(stats0,compte):stats0[t]+=int(y)
                w.writerow([name,j]+compte)
    # Bilan global sur tous les pixels, y compris les nouvelles zones découvertes.
    compte=[]
    for t,versions in [(p,vieux),(q,nouveau)]:
        compte.append([int(np.isin(a,versions).sum()) for a in t[0]])
    res=dict(zones=zones,toits=etat,projections_sud=compte)
    Path('Mesures/ecarts.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
    print(zones)
    print('Sur les 5 vues',*[sum(q)for q in compte])
    for n,t in etat.items():print(n,t['V51']['n'],[(round(v['mediane_m'],3),round(v['p90_m'],3)) for v in t.values()])
if __name__=='__main__':analyse('avant','apres')

