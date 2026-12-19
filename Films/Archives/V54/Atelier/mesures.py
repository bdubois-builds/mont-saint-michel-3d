"""Distances aux triangles évalués. Tracer séparément les rayons de sol et de baie."""
import bpy
import csv,json,sys,math
from mathutils.bvhtree import BVHTree
from baies import *

def batir(etat):
    a=np.load('secteur-'+etat+'.npz')
    f=json.load(open('secteur-'+etat+'.json'))
    sommets=[];faces=[];sources=[];mat=[];n=0
    for nom,attr in f.items():
        if nom+'v' not in a:
            assert 'Frondaisons' in attr[0],attr[0]
            continue
        p,t=a[nom+'v'],a[nom+'t']
        # Éviter de mesurer la maçonnerie par rapport aux feuillages.
        if nom=='70':
            sol=BVHTree.FromPolygons(p,t,all_triangles=True)
            continue
        if any(m in attr[0]for m in ['Frondaisons','Buissons','Branches','Ramures','Lierre']):continue
        s=p[t]
        ok=(s.max(1)>[-73,-18,44]).all(1)&(s.min(1)<[-55,2,82]).all(1)
        if not ok.any():continue
        sommets.append(p);faces.append(t[ok]+n)
        sources.append(np.full(ok.sum(),int(nom)))
        mat.append(a[nom+'m'][a[nom+'a'][ok]])
        n+=len(p)
    v=np.vstack(sommets);t=np.vstack(faces)
    b=BVHTree.FromPolygons(v,t,all_triangles=True)
    return b,np.concatenate(sources),np.concatenate(mat),f,sol

def rayons(m):
    b,obj,mt,infos,sol=m
    for i,(x,w,a,h,c,n)in enumerate(jours+[(-.982,.727,63.357,64.611,.323,'bouché')],1):
        for y in np.linspace(x-w*.345,x+w*.345,6):
            for z in np.linspace(a+.071,h-.051,8):
                if i==7:
                    # Volet sur le retour oblique.
                    g=2.672-.0275*y
                    p=np.array(nef(*sud(y,g-1.58,z)));q=np.array(nef(*sud(y,g,z)))
                else:
                    p=np.array(nef(nu(z)+1.58,y,z));q=np.array(nef(nu(z),y,z))
                d=q-p
                v,_,j,L=b.ray_cast(p,d/np.linalg.norm(d),4.)
                retrait=L-np.linalg.norm(d)if j is not None else 99.
                r=infos[str(obj[j])] if j is not None else ['vide',['vide']]
                nom=r[0];matiere=(r[4]or['vide'])[mt[j]] if j is not None else 'vide'
                visible=any(k in matiere.lower()for k in ('fond des jours','bois','vitr','barlotières','chêne','verre','grille')) and .055<retrait<.525
                yield [i,n,round(y,4),round(z,4),nom,matiere,round(float(retrait),4),bool(visible)]

def nuages():
    a=np.load('ign.npz');f=a['feat'];p=local(a['xyz']*.01)
    u,v,z=repere(p).T; t=.945*(u-62.305)+.327*(v+14.515);g=.945*(v+14.515)-.327*(u-62.305)
    # Une seule classe par premier retour. Les emprises sont communes aux deux versions.
    zone=np.zeros(len(u),int)
    zone[(u>63.18)&(u<70.41)&(v>-14.01)&(v<-8.81)&(z>48.6)&(z<80.53)]=1
    zone[(u>63.25)&(u<68.41)&(v>-4.14)&(v<-2.183)&(z>57.8)&(z<79.35)]=2
    zone[(u>63.31)&(u<65.67)&(v>-8.81)&(v<=-4.14)&(z>58.1)&(z<78.85)]=3
    zone[(t>-.02)&(t<2.47)&(g>-.41)&(g<2.49)&(z>63.48)&(z<80.14)]=4
    zone[(t>-4.09)&(t<=-.02)&(g>2.4)&(g<5.41)&(z>63.79)&(z<78.92)]=5
    k=np.isin(f[:,0],[1,6])&(f[:,1]==1)&(zone!=0)
    b=(f[:,0]==2)&(f[:,1]==1)&(u>64.69)&(u<68.67)&(v<-4.36)&(v>-8.845)&(z>50)&(z<61.85)
    return p[k],f[k,0],zone[k],f[k,2],p[b],f[b,2]

def stats(d):
    return {'points':len(d),'mediane_m':round(float(np.median(d)),4),'p90_m':round(float(np.quantile(d,.9)),4),'plus_50cm':int((d>.5).sum())}
if __name__=='__main__':
    points,classes,z,bande,sol,vol=nuages()
    versions=['V53','V54']
    mesures={};terrain={};baies={}
    dossiers=sys.argv[1:]or['avant','apres']
    for nom,et in zip(versions,dossiers):
        m=batir(et)
        mesures[nom]=np.array([m[0].find_nearest(p)[3]for p in points])
        prises=[]
        for x,y,h in sol:
            impact=m[-1].ray_cast((x,y,91),(0.,0.,-1.),80)
            prises.append(impact[0][2]-h if impact[0] is not None else np.nan)
        terrain[nom]=np.array(prises)
        baies[nom]=list(rayons(m))
        del m
    k=np.isfinite(terrain['V53'])&np.isfinite(terrain['V54'])
    r={'batiment':{},'non_classes':{},'sol':{},'ouvertures':{}}
    for i,n in enumerate(['Ensemble','Grand éperon','Petit renfort','Courtine','Retour oblique','Mur du palier']):
        for j,titre in [(6,'batiment'),(1,'non_classes')]:
            sel=(classes==j)&((z==i) if i else z>0)
            if sel.any():r[titre][n]={v:stats(a[sel])for v,a in mesures.items()}
    for v in versions:
        r['sol'][v]=stats(abs(terrain[v][k]))
        r['ouvertures'][v]=[sum(int(row[-1])for row in baies[v]if row[0]==j)for j in range(1,8)]
    for name,header,tab in [('lidar','x_nef,y_nord,z_ngf,bande,classe,zone,V53_m,V54_m',np.c_[points,bande,classes,z,mesures['V53'],mesures['V54']]),('sol','x_nef,y_nord,z_ngf,bande,dz_V53,dz_V54',np.c_[sol,vol,terrain['V53'],terrain['V54']])]:
        with (D/('Mesures/'+name+'.csv')).open('w',newline='')as f:
            w=csv.writer(f);w.writerow(header.split(','));w.writerows(np.round(tab,6))
    with (D/'Mesures/baies.csv').open('w',newline='')as f:
        w=csv.writer(f);w.writerow(['version','baie','usage','abscisse','z_ngf','premier_objet','matière','retrait_m','atteint'])
        for v,l in baies.items():w.writerows([[v]+row for row in l])
    (D/'Mesures/comparaison.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
    for k,x in r['batiment'].items():print(k,*[list(p.values())for p in x.values()])
    print('Sol',r['sol'],'baies',r['ouvertures'])

