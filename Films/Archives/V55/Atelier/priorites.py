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
    w.writerow(['ensemble','x_min','y_min','z_min','pixels_V55','vues_V55','x_med','y_med','z_med'])
    for n,d in sorted(b.items(),key=lambda v:-v[1]['pixels']):
        w.writerows([[n,*z]for z in d['cellules']])
        print(n,a[n]['pixels'],d['pixels'],d['haut'],d['cellules'][0])
for aa in (a,b):
    for d in aa.values():del d['cellules']
(D/'Mesures/visibilite.json').write_text(json.dumps(dict(V54=a,V55=b),ensure_ascii=False,indent=1))
assert b['Flèche et clocher']['haut']==0
assert all(a[k]==b[k] for k in a if k=='Flèche et clocher')
def versant(nom):

    obs=json.loads((D/(nom+'-poulain.json')).read_text())
    p=np.load(nom+'-poulain-pts.npz')['p']
    x,y,z=local(p[:,:3]).T
    d=-y
    obj=(p[:,3]//4096).astype(int)
    abb=np.array([r[0]=='Tribunes et bâtiments monastiques' for r in obs])[obj]
    front=(x>-44.89)&(x<-31.6)&(d>18.15)&(d<25.98)&(z>60.05)&(z<76.2)
    loge=(x>-44.87)&(x<-41.55)&(d>14.97)&(d<19.49)&(z>76.2)&(z<86.8)
    glacis=(x>-42.46)&(x<-29.23)&(d>19.63)&(d<28.85)&(z>54.51)&(z<=60.05)
    return {k:{'total':int(sum(abb&m)),'directions':np.bincount(p[abb&m,4].astype(int),minlength=5).tolist()}for k,m in [('front',front),('loge',loge),('glacis',glacis)]}
s=dict(V54=versant('avant'),V55=versant('apres'))
(D/'Mesures/poulain.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
print(s)
assert sum(x['total']for x in s['V55'].values())<sum(x['total']for x in s['V54'].values())
