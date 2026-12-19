"""Analyse de l'enveloppe visible depuis le ciel et des écarts groupés. XY dans le repère Lambert-93 du Mont."""
from pathlib import Path as P
import numpy as np,json,csv,sys,hashlib
from scipy import ndimage as nd
from collections import Counter, defaultdict
base=P('Mesures')
def tableau(f,n,rows):
    with (base/f).open('w',newline='')as t:
        w=csv.writer(t);w.writerow(n.split(','));w.writerows(rows)
def points():
    with np.load('ign.npz')as a:q=a['xyz']*.01;cl,r,b=a['feat'].T
    k=np.isin(cl,[2,6])&(r==1)&(q[:,2]>=6.2)
    return q[k],cl[k],b[k]
def surface(nom,q):
    h=np.load(nom+'-z.npz')
    noms=json.load(open(nom+'.json'))
    x,y,z=q.T
    tx=h['r'][0].astype(float)
    assert abs(tx[0,0]-10)<1e-5 and abs(tx[1,1]+10)<1e-5
    i=np.floor(x*10+1820).astype('i');j=np.floor(-y*10+1750).astype('i')
    a=h['z'];obj=h['i']//4096
    assert (i>=0).all()and(j>=0).all()and(j<3500).all()and(i<3640).all()
    minZ=nd.minimum_filter(a,9)[j,i];maxZ=nd.maximum_filter(a,9)[j,i]
    seul=(minZ>6.1)&(maxZ-minZ<1.5)
    dif=a[j,i]-z;marge=np.maximum(minZ-z,z-maxZ)
    return seul,dif,marge,obj[j,i],[l[0]for l in noms]
def median(a):return round(float(np.median(a)),3)if len(a)else None
def stats(a):return dict(n=len(a),mediane=median(a),med_abs=median(abs(a)),p90=round(float(np.percentile(abs(a),90)),3)if len(a)else None,gt_1m=int(np.sum(np.abs(a)>1.)))
def groupes(nom,q,cl,b,resultat):
    k,d,marge,o,noms=resultat
    x,y,z=q.T;cle=np.floor(x+182).astype(int)+np.floor(y+175).astype(int)*364
    rows=[];cellules=[]
    for classe in (6,2):
        filt=k&(cl==classe);ix=np.flatnonzero(filt);ix=ix[np.argsort(cle[ix])]
        zones=np.zeros((350,364));ids={}
        for ind in np.split(ix,np.flatnonzero(np.diff(cle[ix]))+1):
            if len(ind)<5:continue
            val=d[ind];m=np.median(val)
            if abs(m)<1 or np.median(marge[ind])<.6 or np.median(abs(val-m))>.28 or np.ptp(z[ind])>2.35:continue
            j=cle[ind[0]];zones.flat[j]=m;ids[j]=ind
        for sign in (1,-1):
            labels,n=nd.label(zones*sign>0,np.ones((3,3)))
            for j,c in enumerate(np.bincount(labels.ravel())):
                if j==0 or c<3:continue
                bloc=np.flatnonzero(labels.ravel()==j)
                ind=np.concatenate([ids[t]for t in bloc])
                med=median(d[ind])
                b1,b2=[d[ind[b[ind]==v]] for v in (21,22)]
                concordant=min(len(b1),len(b2))>=5 and abs(median(b1)-median(b2))<.5 and median(b1)*median(b2)>0
                obj=Counter(o[ind]).most_common(2)
                rows.append((classe,int(c),len(ind),*np.round(q[ind].mean(0),2),med,median(d[ind]+z[ind]),len(b1),len(b2),median(b1),median(b2),int(concordant),noms[obj[0][0]],round(obj[0][1]/len(ind),2),noms[obj[1][0]]if len(obj)>1 else '',*np.round(np.r_[q[ind,:2].min(0),q[ind,:2].max(0)],2),bloc))
    rows.sort(key=lambda r:(-r[12],-r[1]*abs(r[6])))
    tab=[]
    for j,r in enumerate(rows):
        id='G%03d'%(j+1)
        tab.append([id,*r[:-1]])
        for c in r[-1]:cellules.append([id,c%364-181.5,c//364-174.5])
    tableau('ecarts-'+nom+'.csv','id,classe,cellules,points,x,y,z_laser_moyen,dz_median,z_modele_median,n21,n22,dz21,dz22,deux_bandes,objet,part,autre,xmin,ymin,xmax,ymax',tab)
    tableau('cellules-'+nom+'.csv','id,x,y',cellules)
    print(nom,'groupes',len(tab),'deux bandes',sum(q[13] for q in tab))
    return tab
def analyse(nom):
    q,c,b=points()
    r=surface(nom,q)
    k,d,marge,o,noms=r
    bilan={}
    for classe in (6,2):
        mask=c==classe
        bilan[str(classe)]=dict(echos=int(sum(mask)),stables=stats(d[k&mask]),tous=stats(d[mask]))
    print(bilan)
    (base/('hauteur-'+nom+'.json')).write_text(json.dumps(bilan,indent=1))
    groupes(nom,q,c,b,r)
if __name__=='__main__':analyse(sys.argv[1])
