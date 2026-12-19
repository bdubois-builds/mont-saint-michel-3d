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
    w.writerow(['ensemble','x_min','y_min','z_min','pixels_V56','vues_V56','x_med','y_med','z_med'])
    for n,d in sorted(b.items(),key=lambda v:-v[1]['pixels']):
        w.writerows([[n,*z]for z in d['cellules']])
        print(n,a[n]['pixels'],d['pixels'],d['haut'],d['cellules'][0])
for aa in (a,b):
    for d in aa.values():del d['cellules']
(D/'Mesures/visibilite.json').write_text(json.dumps(dict(V55=a,V56=b),ensure_ascii=False,indent=1))
assert b['Flèche et clocher']['haut']==0
assert all(a[k]==b[k] for k in a if k=='Flèche et clocher')
def versant(nom):
    from axe import proj
    obs=json.loads((D/(nom+'-levant.json')).read_text())
    p=np.load(nom+'-levant-pts.npz')['p']
    x,z,d=proj(local(p[:,:3])).T
    obj=(p[:,3]//4096).astype(int)
    abb=np.array([r[0]=='Châtelet et logis' for r in obs])[obj]
    front=(x>-5.74)&(x<4.925)&(d>-.705)&(d<.801)&(z>67.565)&(z<76.38)
    toiture=(x>-5.735)&(x<4.885)&(d>-13.091)&(d<-.316)&(z>76.38)&(z<84.61)
    retour=(x>-10.462)&(x<-5.735)&(d>-6.847)&(d<-1.6)&(z>68.44)&(z<84.41)
    return {k:{'total':int(sum(abb&m)),'directions':np.bincount(p[abb&m,4].astype(int),minlength=5).tolist()} for k,m in [('front',front),('toiture',toiture),('retour',retour)]}
s=dict(V55=versant('avant'),V56=versant('apres'))
(D/'Mesures/levant.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
print(s)
assert sum(x['total']for x in s['V56'].values())<sum(x['total']for x in s['V55'].values())
