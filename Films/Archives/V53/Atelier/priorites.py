"""Diagnostic des surfaces où le matériau issu du relevé est encore visible.
Une observation est un pixel vu dans une des neuf directions. Un même élément peut compter plusieurs fois.
"""
import json,csv
from collections import Counter
import numpy as np
from repere import D, local
colonnes=['direction','ensemble','pixels','en_dessous_115','haut','x_axe_nef','y_vers_nord','z_ngf','bande_m']
def examiner(nom):
    obs=json.loads((D/(nom+'.json')).read_text())
    p=np.load(nom+'-pts.npz')['p']
    q=local(p[:,:3]);obj=(p[:,3]//4096).astype(int)
    d={}
    for i in sorted(set(obj)):
        n=obs[i][0];s=obj==i;v=q[s];t=p[s,4].astype(int)
        haut=v[:,2]>=114.99
        cells=(v//8).astype(int)
        c=Counter(map(tuple,cells.tolist()))
        ff=[]
        for a,m in c.most_common():
            k=np.all(cells==a,axis=1)
            ff.append([*[8*x for x in a],m,len(set(t[k].tolist())),*np.round(np.median(v[k],axis=0),2).tolist()])
        d[n]={'pixels':len(v),'haut':int(haut.sum()),'vues':np.bincount(t,minlength=9).tolist(),'cellules':ff}
    return d
a,b=[examiner(n)for n in ('avant','apres')]
with (D/'Mesures/priorites.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['ensemble','x_min','y_min','z_min','pixels_V53','vues_V53','x_med','y_med','z_med'])
    for n,d in sorted(b.items(),key=lambda v:-v[1]['pixels']):
        w.writerows([[n,*z]for z in d['cellules']])
        print(n,a[n]['pixels'],d['pixels'],d['haut'],d['cellules'][0])
for aa in (a,b):
    for d in aa.values():del d['cellules']
(D/'Mesures/visibilite.json').write_text(json.dumps(dict(V52=a,V53=b),ensure_ascii=False,indent=1))
assert b['Flèche et clocher']['haut']==0
assert all(a[k]==b[k] for k in a if k=='Flèche et clocher')
def versant(nom):
    obs=json.loads((D/(nom+'-nord.json')).read_text())
    p=np.load(nom+'-nord-pts.npz')['p']
    q=local(p[:,:3]);obj=(p[:,3]//4096).astype(int)
    x,y,z=q.T
    abb=np.array([r[0]=='Abbatiale' for r in obs])[obj]
    emprises={
      'nef':(x>-28.37)&(x<-7.03)&(y>4.9)&(y<6.03)&(z>91.35)&(z<96.26),
      'galerie':(x>-8.12)&(x<-6.48)&(y>9.6)&(y<17.56)&(z>84.56)&(z<93.08),
      'angle':(x>-7.44)&(x<-6.18)&(y>5.417)&(y<9.31)&(z>90.1)&(z<96.34),
      'bas_cote':(x>-28.32)&(x<-7.03)&(y>5.88)&(y<8.548+.04*(x+28.79))&(z>88.96)&(z<=91.35)}
    return {k:{'total':int(sum(abb&t)),'directions':np.bincount(p[abb&t,4].astype(int),minlength=5).tolist()}for k,t in emprises.items()}
s=dict(V52=versant('avant'),V53=versant('apres'))
(D/'Mesures/nord.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
print(s)
assert sum(x['total']for x in s['V53'].values())<sum(x['total']for x in s['V52'].values())

