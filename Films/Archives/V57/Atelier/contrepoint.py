"""Troisième lecture, le relevé photogrammétrique du CMN. Cet indice est indépendant du LiDAR,
mais pas du modèle qui réemploie une partie du relevé CMN. Repère IGN local de la restitution."""
from releve_cmn import GLB,M
import numpy as np,ctypes as ct,sys,csv
from altitude import points,surface,stats,median,base,tableau
from pathlib import Path as P
def scan(src):
    p=GLB(src)
    h,w=3500,3640
    a=np.ascontiguousarray(np.load('avant-z.npz')['r'],'f')
    d=np.full((h,w),-1e4,'f');code=np.zeros((h,w),'I')
    raster=ct.CDLL('./relief.so').projet
    raster.argtypes=[ct.c_int]*5+[ct.c_void_p]*6;raster.restype=None
    for v,t in p.chunks():
        q=np.ascontiguousarray(v@M[:3,:3].T+M[:3,3],'f')
        t=np.ascontiguousarray(t,'i');c=np.ones(len(t),'I')
        raster(len(q),len(t),1,w,h,*(u.ctypes.data for u in (a,q,t,c,d,code)))
    np.savez_compressed('cmn.npz',z=d)
def croiser(fin=False):
    q,c,b=points();x,y,z=q.T
    dz=np.load('cmn.npz')['z'][np.floor(-y*10+1750).astype(int),np.floor(x*10+1820).astype(int)]-z
    k,d,m,o,noms=surface('avant',q)
    if fin:post=surface('apres',q)[1]
    cle=np.floor(x+182).astype(int)+np.floor(y+175).astype(int)*364
    zones=list(csv.DictReader(open(base/'cellules-avant.csv')))
    lignes=[]
    for r in csv.DictReader(open(base/'ecarts-avant.csv')):
        nom=r['id']
        cells=[int(float(w['x'])+182)+int(float(w['y'])+175)*364 for w in zones if w['id']==nom]
        m0=k&(c==int(r['classe']))&np.isin(cle,cells)
        assert sum(m0)==int(r['points'])
        assert abs(median(d[m0])-float(r['dz_median']))<1e-5
        ok=m0&(dz>-500);a,b1=stats(d[m0]),stats(dz[ok])
        res=[nom,r['x'],r['y'],r['classe'],len(cells),a['n'],a['mediane'],a['med_abs'],a['p90'],b1['n'],b1['mediane'],b1['med_abs'],b1['p90'],r['deux_bandes']]
        if fin:
            f=stats(post[m0])
            res.extend([f['mediane'],f['med_abs'],f['p90'],median(post[m0&(b==21)]),median(post[m0&(b==22)])])
        lignes.append(res)
    tableau('trois-releves.csv' if fin else 'croisement.csv','id,x,y,classe,cellules,n,avant,abs_avant,p90_avant,cmn_n,cmn,cmn_abs,cmn_p90,bandes'+(',apres,abs_apres,p90_apres,apres21,apres22' if fin else ''),lignes)
if __name__=='__main__':
    if sys.argv[1]!='fin':scan(sys.argv[1])
    croiser(sys.argv[1]=='fin')

