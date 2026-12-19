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
    w.writerow(['ensemble','x_min','y_min','z_min','pixels_V54','vues_V54','x_med','y_med','z_med'])
    for n,d in sorted(b.items(),key=lambda v:-v[1]['pixels']):
        w.writerows([[n,*z]for z in d['cellules']])
        print(n,a[n]['pixels'],d['pixels'],d['haut'],d['cellules'][0])
for aa in (a,b):
    for d in aa.values():del d['cellules']
(D/'Mesures/visibilite.json').write_text(json.dumps(dict(V53=a,V54=b),ensure_ascii=False,indent=1))
assert b['Flèche et clocher']['haut']==0
assert all(a[k]==b[k] for k in a if k=='Flèche et clocher')
def versant(nom):
    from taille import repere
    obs=json.loads((D/(nom+'-ouest.json')).read_text())
    p=np.load(nom+'-ouest-pts.npz')['p']
    u,v,z=repere(local(p[:,:3])).T
    obj=(p[:,3]//4096).astype(int)
    t=.945*(u-62.305)+.327*(v+14.515)
    g=.945*(v+14.515)-.327*(u-62.305)
    abb=np.array([r[0]=='Tribunes et bâtiments monastiques' for r in obs])[obj]
    front=(u>62.56)&(v>-13.90)&(v<-2.24)&(z>58.05)&(z<78.7)
    retour=(t>-3.8)&(t<2.51)&(g>-.42)&(g<4.25)&(z>63.6)&(z<78.5)&~front
    return {k:{'total':int(sum(abb&m)),'directions':np.bincount(p[abb&m,4].astype(int),minlength=5).tolist()}for k,m in [('front',front),('retour',retour)]}
s=dict(V53=versant('avant'),V54=versant('apres'))
(D/'Mesures/ouest.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
print(s)
assert sum(x['total']for x in s['V54'].values())<sum(x['total']for x in s['V53'].values())
