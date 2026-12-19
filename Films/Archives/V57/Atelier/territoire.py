"""Étendue de la maquette, contrôles de matière et localisation des surfaces photographiques visibles."""
from collections import defaultdict,Counter
from pathlib import Path as P
from repere import local
import csv,sys,json,numpy as np
from altitude import tableau
def inventaire(nom):
    d=json.load(open(nom+'-materiaux.json'));obs=json.load(open(nom+'.json'))
    a=np.load(nom+'.npz')
    ids=a['ids'];depth=a['d'];r=a['r']
    nombre=len(obs);noms=[e[0]for e in obs]
    catalogue=list(csv.DictReader(open('Mesures/objets-'+nom+'.csv')))
    assert len(catalogue)==nombre-1
    ht=Counter();surfaces=defaultdict(list);doublons=[];mats=d['materiaux']
    masques=sorted({(i<<12)+k for i,(n,mm,_)in enumerate(obs)for k,m in enumerate(mm)if m.startswith('Granite, ardoise et jardins')})
    listes=[];vues=np.zeros((nombre,len(r)),dtype=int)
    lut=np.zeros(nombre,bool);lut[np.asarray(masques)>>12]=True
    for j,c in enumerate(ids):
        i=c//4096
        vues[:,j]=np.bincount(i.ravel(),minlength=nombre)
        y,x=np.nonzero(lut[i]);v=c[y,x];m=np.isin(v,masques)
        x=x[m];y=y[m];v=v[m];q=np.c_[x,y,depth[j,y,x]]
        xyz=(q-r[j,:,3])@np.linalg.inv(r[j,:,:3].T)
        listes.append(np.c_[xyz,v//4096,v%4096,np.full(len(x),j),x,y])
    pts=np.concatenate(listes)
    np.savez_compressed(nom+'-photos.npz',p=pts.astype('f'))
    t=local(pts[:,:3]);grid=np.floor(t/6).astype(int);ix=pts[:,3].astype(int)
    gr=[];sites=[]
    for obj in sorted(set(ix)):
        k=ix==obj;u=t[k];m=grid[k];directions=pts[k,5].astype(int)
        c=Counter(map(tuple,m.tolist()));nom_obj=noms[obj]
        print(nom_obj,int(k.sum()),'pixels',len(c),'mailles')
        sites.append([nom_obj,int(k.sum()),*np.bincount(directions,minlength=len(r)).tolist()])
        for key,hits in c.most_common():
            sel=(m==key).all(1);v=pts[k][sel]
            gr.append([nom_obj,*[j*6 for j in key],hits,len(set(v[:,5])),*np.round(np.median(u[sel],0),3),*np.round(np.median(v[:,:3],0),3)])
    gr.sort(key=lambda s:-s[4])
    tableau('releve-'+nom+'.csv','objet,nef,nord,z_min,pixels,vues,u,v,h,x,y,z',gr)
    tableau('directions-'+nom+'.csv','objet,total,'+','.join(['dessus']+[f'{x}_26'for x in range(0,360,45)]+[f'{x+22.5}_10'for x in range(0,360,45)]),sites)
    par=defaultdict(lambda:Counter())
    for row in catalogue:
        i=int(row['id']);n=noms[i]
        ht[row['signature_mm']]+=1;surfaces[row['signature_mm']].append(i)
        cnt=par[n]
        cnt.update(triangles=int(row['triangles']),tirs=int(vues[i].sum()),projections=int((vues[i]>0).sum()),affichages=1,
          sans_matiere=int(row['sans_matiere']),releve=int(row['releve']),photo_vue=int((ix==i).sum())if lut[i] else 0)
    for signature,indices in surfaces.items():
        if len(indices)<2:continue
        i=indices[0];c=catalogue[i-1]
        doublons.append([signature,len(indices),c['triangles'],*list(c.values())[7:13],sum(int(vues[z].sum())for z in indices),' | '.join(sorted(set(noms[z]for z in indices)))])
    tableau('superpositions-'+nom+'.csv','signature,occurrences,triangles,x0,y0,z0,x1,y1,z1,pixels,noms',doublons)
    cat=[];bilan=Counter()
    for n,(type,collections,cache,camera) in d['repartitions'].items():
        cnt=par.get(n,{})
        statut='hors géométrie' if type not in ('MESH','FONT','CURVE','SURFACE')else 'hors rendu'if cache or not camera else 'hors projection' if not cnt else 'non vu' if not cnt['tirs'] else 'matière à revoir' if cnt['sans_matiere']else 'photographie visible' if cnt['photo_vue']else 'vu'
        bilan[statut]+=1
        cat.append([n,type,' | '.join(collections),statut,*[cnt.get(k,0)for k in ['affichages','triangles','sans_matiere','releve','tirs','photo_vue']]])
    tableau('scene-'+nom+'.csv','nom,type,collections,statut,affichages,triangles,sans_matiere,releve,pixels,pixels_releve',cat)
    print('catégorie',bilan,'doublons',len(doublons))
    info=dict(objets=d['objets'],types=d['types'],images=Counter(d['images'].values()),matieres=Counter(v[0]for v in mats.values()),statuts=bilan,
       projections=len(r),instances=nombre-1,triangles=sum(int(a['triangles']) for a in catalogue),pixels_releve=len(pts),groupes_doubles=len(doublons),
       objets_sans_matiere=int(sum(int(c['sans_matiere'])>0 for c in catalogue)))
    P('Mesures/comptes-'+nom+'.json').write_text(json.dumps(info,indent=1,ensure_ascii=False))
if __name__=='__main__':inventaire(sys.argv[1])

