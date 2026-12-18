"""Comparer les enveloppes. Un signe positif indique que Blender est au-dessus du laser."""
import numpy as np, json, csv
from scipy import ndimage as ndi
from collections import Counter
from pathlib import Path
def ecrire(n,d):
 with open(n,'w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
def quant(a):
 if not len(a):return {}
 return dict(n=len(a),mediane=float(np.round(np.median(a),3)),abs_med=float(np.round(np.median(abs(a)),3)),abs_p90=float(np.round(np.percentile(abs(a),90),3)),plus_1m=int(sum(abs(a)>1)))
meta=json.loads(Path('controle.json').read_text());noms=meta['noms']
a=np.load('ign.npz')
x,y,z=a['xyz'].astype(int).T;cl=a['cl'];bande=a['bande']
i=x//10+1600;j=y//10+1500
def stat(g,mask):
 return {c:quant(g[(cl==k)&mask])for k,c in [(2,'sol'),(6,'bati')]}
for var in ['v39','jardin']:
 h=np.load(var+'.npz');z3=h['z'];ob=h['obj']
 lo=ndi.minimum_filter(z3,9)[j,i].astype(int)
 hi=ndi.maximum_filter(z3,9)[j,i].astype(int)
 delta=(z3[j,i].astype(int)-z)*.01
 stable=(lo>=400)&(hi-lo<150)
 X,Y=x*.01,y*.01
 u=((X+6.2)*.928+(Y+78.5)*.372)/.999568;v=(-(X+6.2)*.372+(Y+78.5)*.928)/.999568
 sud=(u>-7)&(u<42)&(v>-1.5)&(v<22)&(z>3300)&(z<4500)&(cl==2)
 # Les mêmes échos du sol dans les deux états.
 bilan=dict(couverture=stat(delta,z3[j,i]>0),stable=stat(delta,stable),jardin_sol=quant(delta[sud]),jardin_stable=quant(delta[sud&stable]))
 print(var,bilan)
 Path(var+'.json').write_text(json.dumps(bilan,indent=2)+'\n')
 if var=='jardin':
    np.savez_compressed('eval.npz',stable=stable,delta=np.round(delta*100).astype('int16'))
    continue
 # Îlots de cellules au même signe. Retenir les écarts qui subsistent malgré un glissement XY de 40 cm.
 def med(q):return round(float(np.median(q)),2)
 result=[];rows=[]
 for c in (2,6):
    grids=np.zeros((300,320))
    key=(j//10)*320+i//10
    sel=np.flatnonzero(stable&(cl==c));order=sel[np.argsort(key[sel])]
    cells={}
    for ix in np.split(order,np.flatnonzero(np.diff(key[order]))+1):
        if len(ix)<5:continue
        k=key[ix[0]];d=delta[ix];m=np.median(d)
        if abs(m)<1:continue
        dmin=np.maximum(lo[ix]-z[ix],z[ix]-hi[ix])*.01
        if np.median(dmin)<.60 or np.median(abs(d-m))>.28 or np.ptp(z[ix])>235:continue
        grids.flat[k]=m;cells[k]=ix
    for sign in [-1,1]:
        lab,n=ndi.label(grids*sign>0,np.ones((3,3)))
        for t,count in enumerate(np.bincount(lab.ravel())):
            if t==0 or count<4:continue
            keys=np.flatnonzero(lab.ravel()==t)
            ix=np.concatenate([cells[k]for k in keys]);d=delta[ix];m=med(d)
            p=Counter(ob[j[ix],i[ix]]).most_common()
            b=[d[bande[ix]==r]for r in (21,22)]
            votes=min(map(len,b))>=5 and all(med(q)*sign>=.8 for q in b) and abs(med(b[0])-med(b[1]))<.6
            centre=np.argmin((X[ix]-med(X[ix]))**2+(Y[ix]-med(Y[ix]))**2)
            q=ix[centre]
            r=dict(classe=c,cellules=len(keys),points=len(ix),x=round(X[q],2),y=round(Y[q],2),ecart_m=m,
                med_sol_laser=med(z[ix]*.01),med_modele=med(z3[j[ix],i[ix]]*.01),min_x=round(min(X[ix]),2),min_y=round(min(Y[ix]),2),max_x=round(max(X[ix]),2),max_y=round(max(Y[ix]),2),
                n21=len(b[0]),n22=len(b[1]),bande21=med(b[0]) if len(b[0])else '',bande22=med(b[1]) if len(b[1])else '',confirmation=int(votes),
                objet=noms[p[0][0]],part=round(p[0][1]/len(ix),2),autre=noms[p[1][0]] if len(p)>1 else '')
            result.append((r,keys))
 result.sort(key=lambda t: (-t[0]['confirmation'],-abs(t[0]['ecart_m'])*t[0]['cellules']))
 groupes=[]
 for a,(r,keys) in enumerate(result,1):
    groupes.append(dict(id='L%02d'%a,**r))
    for k in keys:rows.append(dict(id='L%02d'%a,x=k%320-159.5,y=k//320-149.5))
 ecrire('ecarts.csv',groupes);ecrire('cellules.csv',rows)
 for e in groupes[:16]:print(*(e[f]for f in ['id','classe','cellules','x','y','ecart_m','bande21','bande22','objet','part']))
