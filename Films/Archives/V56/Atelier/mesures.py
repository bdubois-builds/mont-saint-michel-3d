"""Comparaison à emprises fixes. Deux classes distinctes et contrôle des percements."""
import bpy
from mathutils.bvhtree import BVHTree
from arcatures import *
import sys,csv,json
def batir(etat):
    s=json.load(open('secteur-'+etat+'.json'))
    a=np.load('secteur-'+etat+'.npz')
    v=[];t=[];id=[];m=[];n=0
    for j,(nom,*autres) in s.items():
        if any(k in nom for k in ('Lierre','Buissons','Ramures','Branches','Frondaisons','frondes','graminées','Feuilles','Rameaux','Tiges','Arbrisseaux','Rosettes')):continue
        if j+'v' not in a:
            assert j=="1041",nom # pavés des venelles hors façade
            continue
        p=a[j+'v'];f=a[j+'t']
        u=p[f]
        sel=(u.max(1)>[24,-29,50]).all(1)&(u.min(1)<[62,15,91]).all(1)
        if not sel.any():continue
        v.append(p);t.append(f[sel]+n);n+=len(p)
        id.append(np.full(sel.sum(),int(j)))
        m.append(a[j+'m'][a[j+'a'][sel]])
    v=np.vstack(v);t=np.vstack(t);id=np.concatenate(id);m=np.concatenate(m)
    g=BVHTree.FromPolygons(v,t,all_triangles=True)
    pierres=BVHTree.FromPolygons(v,t[id!=70],all_triangles=True)
    return g,pierres,id,m,s

def nuages():
    a=np.load('ign.npz');f=a['feat'];q=local(a['xyz']*.01)
    x,z,d=proj(q).T
    i=np.zeros(len(q),int)
    k=(x>-5.79)&(x<4.95)&(d>-.876)&(d<1.63)
    i[k&(z>59.63)&(z<67.055)]=1
    i[k&(z>=67.055)&(z<75.474)]=2
    i[k&(z>=75.474)&(z<76.73)&(d>-.285)]=3
    i[(x>-5.805)&(x<4.912)&(z>75.922)&(z<84.681)&(d<=-.285)&(d>-13.22)]=4
    i[(x>-10.57)&(x<-6.321)&(z>59.772)&(z<68.988)&(d>-3.019)&(d<-1.281)]=5
    k=(i>0)&(f[:,1]==1)&np.isin(f[:,0],[1,6])
    return q[k],i[k],f[k,0],f[k,2]
def ouverture(modele):
    g,_,id,mat,s=modele
    opt=[(x,.189,70.95,72.53,'croisée basse') for x in travees[::2]]+[(x,.189,72.85,74.275,'lancette') for x in travees[::2]]
    opt+=[(x,.148,68.64,69.65,'petit jour') for x in travees[1:-1]]
    opt+=[(-4.73,.327,68.899,69.598,'grille'),(.078,.733,64.087,65.553,'oculus'),(.054,.958,61.49,63.38,'vantail')]
    for i,(x,r,a,b,t)in enumerate(opt,1):
        for X in np.linspace(x-r*.647,x+r*.647,6):
            for z in np.linspace(a+(b-a)*.163,b-(b-a)*.163,8):
                p,_,j,dep=g.ray_cast(nef(X,z,1.7),-vec[2],3.4)
                row=s[str(id[j])]if j is not None else ['vide']
                m=(row[4]or['vide'])[mat[j]]if j is not None else 'vide'
                recul=round(dep-1.7+face(X,z),4) if j is not None else 99.
                valide=any(k in m.lower() for k in ('verre','barlotières','chêne','plomb des verres','volet','vitre','métal','fer'))and -.25<recul<1.125
                yield [i,t,round(X,4),round(z,4),row[0],m,recul,valide]
def stats(v):
    return dict(points=len(v),mediane_m=round(float(np.median(abs(v))),4),p90_m=round(float(np.percentile(abs(v),90)),4),plus_50cm=int((abs(v)>.5).sum()))
def tableau(nom,entete,lignes):
    with (D/('Mesures/'+nom+'.csv')).open('w',newline='')as f:
        w=csv.writer(f);w.writerow(entete.split(','));w.writerows(lignes)
if __name__=='__main__':
    ver=['V55','V56'];etats=sys.argv[1:]or ['avant','apres']
    q,i,cl,bande=nuages()
    dist={};fer={}
    result={'batiment':{},'non_classes':{},'baies':{},'bandes':{}}
    for v,et in zip(ver,etats):
        M=batir(et)
        dist[v]=np.array([M[1].find_nearest(p)[3]for p in q])
        fer[v]=list(ouverture(M))
        result['baies'][v]=[int(sum(l[-1]for l in fer[v]if l[0]==j))for j in range(1,18)]
        del M
    for t,groupe in [(6,'batiment'),(1,'non_classes')]:
        for j,n in enumerate(['Ensemble','Salle','Arcatures','Corniche','Croupe','Tour']):
            k=(cl==t)&((i==j) if j else i>0)
            if k.sum()==0:continue
            r=result[groupe][n]={v:stats(dist[v][k]) for v in ver}
            print(t,n,*[list(v.values())for v in r.values()])
    for b in np.unique(bande):
        k=(cl==6)&(bande==b)
        if k.any():result['bandes'][str(int(b))]={v:stats(dist[v][k])for v in ver}
    tableau('lidar','x_nef,y_nord,z_ngf,bande,classe,zone,V55_m,V56_m',np.round(np.c_[q,bande,cl,i,dist['V55'],dist['V56']],6))
    tableau('baies','version,numero,nature,u,z_ngf,objet,matiere,retrait_m,atteint',[[v]+l for v in ver for l in fer[v]])
    print('Intérieur des baies',result['baies'])
    (D/'Mesures/comparaison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))

