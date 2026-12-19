"""Bilan des seuils, de la surface témoin et des pixels visibles."""
import json,csv
from pathlib import Path
from collections import Counter
import numpy as np
D=Path('Mesures')
def lire(n):return json.loads((D/(n+'.json')).read_text())
def garder(n,t): (D/(n+'.json')).write_text(json.dumps(t,indent=2,ensure_ascii=False)+'\n')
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
            zones['ouest']=int((sel&(x>=-70)&(x<=-6)&(y>=-42)&(y<=-18)&(z>62.4)).sum())
        if nom=='Châtelet et logis':
            zones['est']=int((sel&(x>=30)&(x<=51)&(y>=-24)&(y<=-1)&(z>65.85)).sum())
        for k,t in Counter(map(tuple,(p[sel,:3]//5).astype('i').tolist())).most_common(15):
            hot.append([nom,*[5*i for i in k],t])
    with open(D/('zones-'+n+'.csv'),'w')as f:
        w=csv.writer(f);w.writerow(['lot','x_min','y_min','z_min','pixels_neuf_vues_par_cube_5m'])
        w.writerows(sorted(hot,key=lambda v:-v[-1]))
    return dict(total=len(p),objets=len(noms)-1,triangles=sum(o[2] for o in noms),lots=c,**zones)
def retour():
    def lecture(v):
        with (D/('laser-'+v+'.csv')).open()as f:
            return {(i,int(j)):(float(e) if e else None)for i,j,u,d,z,e,n in list(csv.reader(f))[1:]}
    avant=lecture('V47');apres=lecture('V48');assert avant.keys()==apres.keys()
    def res(val):
        a=np.abs(val)
        return dict(mediane_cm=round(float(np.median(a)*100),1),p90_cm=round(float(np.quantile(a,.9)*100),1))
    def stat(ind):
        k=[i for i in ind if avant[i]!=None and apres[i]!=None]
        return dict(points=len(ind),apparies=len(k),avant=res([avant[i]for i in k]),apres=res([apres[i]for i in k]))
    r={n:stat([k for k in avant if k[0]==n]) for n in dict.fromkeys(t[0]for t in avant)}
    r['Ensemble']=stat(avant)
    return r
def talus():
    def lire(v):
        with open('Mesures/talus-'+v+'.csv') as f:return list(csv.DictReader(f))
    a,b=lire('V47'),lire('V48')
    assert [r['point_IGN'] for r in a]==[r['point_IGN'] for r in b]
    k=[i for i in range(len(a))if a[i]['ecart_m']and b[i]['ecart_m']]
    def verifier(l):
        e=np.abs([float(l[i]['ecart_m'])for i in k])
        return dict(impacts=Counter(r['sans_vegetation_V47'] for r in l),
                    visibles=Counter(r['visible']for r in l),mediane_cm=round(float(np.median(e)*100),1),
                    p90_cm=round(float(np.quantile(e,.9)*100),1))
    return dict(apparies=len(k),avant=verifier(a),apres=verifier(b))
def visible():
    obs=json.load(open('apres.json'))
    num=[i for i,k in enumerate(obs)if k[0].startswith('V48 •')]
    assert len(num)==17
    r=Counter()
    ids=np.load('apres.npz')['ids']
    for v in ids:
        k=np.bincount((v//4096).ravel(),minlength=len(obs))
        for i in num:r[obs[i][0]]+=int(k[i])
    return r
if __name__=='__main__':
    import shutil
    for j in range(9):
        for code,nom in [('V47','avant'),('V48','apres')]:
            shutil.copyfile(f'{nom}{j}.jpg',f'Images/{code}-Atlas-{j}.jpg')
    a=lire('construction');q=lire('virage-V48')
    assert q['hors']==0 and not q['doublons'] and q['ressaut']<.183
    assert max(q['rails_mm'])<.01 and q['hauteur_min']>2.6
    assert sum(q['baies'].values())==27 and len(q['baies'])==1
    assert len(q['sols'])==1 and max(map(abs,q['ecart_sol']))<.02
    r=dict(avant=atlas('avant'),apres=atlas('apres'),lidar=retour(),talus=talus(),faces=sum(k[2]for k in a['objets_ajoutes']),seuils=q)
    r['visibles']=visible();r['pixels_v48']=sum(r['visibles'].values())
    print(r['avant']['total'],r['apres']['total'],r['pixels_v48'],r['lidar']);garder('bilan',r)
