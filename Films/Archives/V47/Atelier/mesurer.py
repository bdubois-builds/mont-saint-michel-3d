"""Comparer le relief exposé et la coupe du degré est. Mesures sans recalage des vues."""
import json,csv
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree
D=Path('Mesures')
def lire(n):return json.loads((D/(n+'.json')).read_text())
def garder(n,t): (D/(n+'.json')).write_text(json.dumps(t,indent=2,ensure_ascii=False)+'\n')
def laser():
    a=np.load('ign.npz');x,y,z=.01*a['xyz'].T
    c=7.30/np.hypot(7.30,1.36);s=-c*1.36/7.30
    u=(x-41.20)*c+(y+5.1)*s
    d=(x-41.20)*s-(y+5.1)*c
    valid=(u>=0)&(u<9.25)&(d>=.065)&(d<=1.102)
    u=u[valid];z=z[valid];d=d[valid]
    m=np.genfromtxt(D/'volées-V47.csv',delimiter=',',skip_header=1,usecols=(0,2,5))
    m=m[m[:,0]==4];err=[]
    with open(D/'coupe.csv','w')as f:
        w=csv.writer(f);w.writerow(['u','d','echo_bas_IGN','V47','V47_moins_IGN','echos'])
        for i in np.arange(0,9.25,.5):
            k=np.flatnonzero((u>=i)&(u<i+.5))
            if not len(k):continue
            j=k[z[k].argmin()];v=m[np.argmin(abs(m[:,1]-u[j])),2]
            err.append(v-z[j]);w.writerow([round(float(a),4)for a in (u[j],d[j],z[j],v,err[-1])]+[len(k)])
    np.savetxt(D/'ligne.csv',np.c_[u,d,z],delimiter=',',header='u,d,altitude',comments='',fmt='%.4f')
    # Référence de calage du relief. La source est aussi utilisée pour l'ajustement.
    a=np.load('socle.npz');delta=a['delta'];g=a['source']
    p=np.load('assises.npz')['70v'].astype(float)
    dist,j=cKDTree(p[:,:2]).query(delta[:,:2])
    assert dist.max()<.001
    d,k=cKDTree(g[:,:2]).query(delta[:,:2],8)
    w=1/np.maximum(.21,d)**2
    h=(g[k,2]*w).sum(1)/w.sum(1)
    return dict(echos=len(u),tranches=len(err),mediane=round(float(np.median(np.abs(err))),3),
      maximum=round(float(np.max(np.abs(err))),3),deplacements=len(delta),
      medianes_sol=[round(float(np.median(np.abs(h-p[j,2]-z))),3)for z in (0,delta[:,2])],
      hausse_max=round(float(delta[:,2].max()),3))
def atlas(n):
    tab=lire(n);noms=json.loads(Path(n+'.json').read_text())
    p=np.load(n+'-pts.npz')['p'];x,y,z,idx,v=p.T
    c=Counter()
    for t in tab.values():c.update(t)
    assert sum(c.values())==len(p)
    hot=[];zones={}
    for j in np.unique(idx.astype('i')//4096):
        nom=noms[j][0];sel=(idx.astype('i')//4096==j)
        if nom=='Tribunes et bâtiments monastiques':
            zones['ouest']=int((sel&(x>=-70)&(x<=-6)&(y>=-42)&(y<=-18)&(z<=66.9)).sum())
        if nom=='Châtelet et logis':
            zones['est']=int((sel&(x>=30)&(x<=51)&(y>=-24)&(y<=-1)&(z<=66.1)).sum())
        for k,t in Counter(map(tuple,(p[sel,:3]//5).astype('i').tolist())).most_common(15):
            hot.append([nom,*[5*i for i in k],t])
    with open(D/('zones-'+n+'.csv'),'w')as f:
        w=csv.writer(f);w.writerow(['lot','x_min','y_min','z_min','pixels_neuf_vues_par_cube_5m'])
        w.writerows(sorted(hot,key=lambda v:-v[-1]))
    return dict(total=len(p),objets=len(noms)-1,triangles=sum(o[2] for o in noms),lots=c,**zones)
if __name__=='__main__':
    a=lire('construction');q=lire('virage-V47')
    assert q['hors']==0 and not q['doublons'] and q['ressaut']<.183
    r=dict(avant=atlas('avant'),apres=atlas('apres'),lidar=laser(),faces=sum(k[2]for k in a['objets_ajoutes']),marches=q)
    print(r);garder('bilan',r)

