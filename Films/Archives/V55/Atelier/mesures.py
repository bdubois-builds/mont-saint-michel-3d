"""Comparaison à emprises fixes. Trois populations distinctes et contrôle des percements."""
import bpy
from mathutils.bvhtree import BVHTree
from lancettes import *
from glacis import gauche,droite
from appui import xg
import sys,csv,json
def batir(etat):
    s=json.load(open('secteur-'+etat+'.json'))
    a=np.load('secteur-'+etat+'.npz')
    v=[];t=[];id=[];m=[];n=0
    for j,(nom,*autres) in s.items():
        if any(k in nom for k in ('Lierre','Buissons','Ramures','Branches','Frondaisons','frondes','graminées','Feuilles','Rameaux','Tiges','Arbrisseaux','Rosettes')):continue
        if j+'v' not in a:
            raise ValueError(nom)
        p=a[j+'v'];f=a[j+'t']
        u=p[f]
        sel=(u.max(1)>[-49,-38,43]).all(1)&(u.min(1)<[-23,-9,91]).all(1)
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
    x,y,z=q.T;d=-y
    i=np.zeros(len(q),int)
    i[(x>-44.87)&(x<-41.614)&(d>15.38)&(d<19.854)&(z>76.36)&(z<86.92)]=1
    i[(x>-44.79)&(x<-31.73)&(z>70.44)&(z<76.184)&(d>18.026)&(d<20.01)]=2
    i[(x>-41.4)&(x<-36.64)&(z>60.224)&(z<=70.44)&(d>18.6)&(d<20.)]=3
    i[(x>-36.69)&(x<-32.148)&(z>60.15)&(z<70.705)&(d>19.80)&(d<24.84)]=4
    i[(x>-44.69)&(x<-41.55)&(z>61.2)&(z<71.88)&(d>19.99)&(d<22.76)]=5
    k=(i>0)&(f[:,1]==1)&np.isin(f[:,0],[1,6])
    l=(f[:,0]==2)&(f[:,1]==1)&(z>49.96)&(z<59.75)&(d>21.1)&(d<36.6)&(x>gauche(z)+.118)&(x<droite(z)-.122)
    return q[k],i[k],f[k,0],f[k,2],q[l],f[l,2]
def ouverture(modele,seuil=False):
    g,_,id,mat,s=modele
    for i,(x,r,a,b,h,t)in enumerate(jours+[(xg,.401,68.593,69.442,.306,'grille du renfort')],1):
        for X in np.linspace(x-r*.691,x+r*.691,6) if t!='lancette' else np.linspace(x-.067,x+.067,6):
            for z in np.linspace(a+.154,b-.088,8):
                d0=(pente if i==6 else peau)(X,z)
                depart=.018 if seuil else 2.046
                p,_,j,dep=g.ray_cast((X,-d0-depart,z),(0.,1.,0.),4.)
                row=s[str(id[j])]if j is not None else ['vide']
                m=(row[4]or['vide'])[mat[j]]if j is not None else 'vide'
                recul=round(dep-depart,4) if j is not None else 99.
                valide=any(k in m.lower() for k in ('verre','barlotières','chêne','plomb des verres'))and .129<recul<1.125
                yield [i,t,round(X,4),round(z,4),row[0],m,recul,valide]
def stats(v):
    return dict(points=len(v),mediane_m=round(float(np.median(abs(v))),4),p90_m=round(float(np.percentile(abs(v),90)),4),plus_50cm=int((abs(v)>.5).sum()))
def tableau(nom,entete,lignes):
    with (D/('Mesures/'+nom+'.csv')).open('w',newline='')as f:
        w=csv.writer(f);w.writerow(entete.split(','));w.writerows(lignes)
if __name__=='__main__':
    ver=['V54','V55'];etats=sys.argv[1:]or ['avant','apres']
    q,i,cl,bande,sol,vol=nuages()
    dist={};dz={};obj={};fer={};interieur={}
    result={'batiment':{},'non_classes':{},'sol':{},'baies':{},'bandes':{}}
    for v,et in zip(ver,etats):
        M=batir(et)
        dist[v]=np.array([M[1].find_nearest(p)[3]for p in q])
        res=[M[0].ray_cast((x,y,z+5.2),(0,0,-1.),12.) for x,y,z in sol]
        dz[v]=np.array([p[0][2]-r[2] if p[0] is not None else np.nan for p,r in zip(res,sol)])
        obj[v]=[M[4][str(M[2][p[2]])][0] if p[0] is not None else 'vide' for p in res]
        fer[v]=list(ouverture(M))
        result['baies'][v]=[sum(l[-1]for l in fer[v]if l[0]==j)for j in range(1,7)]
        interieur[v]=list(ouverture(M,True))
        result.setdefault('seuils',{})[v]=[sum(l[-1]for l in interieur[v]if l[0]==j)for j in range(1,7)]
        del M
    for t,groupe in [(6,'batiment'),(1,'non_classes')]:
        for j,n in enumerate(['Ensemble','Petite travée','Lancettes','Mur bas','Grand renfort','Petit massif']):
            k=(cl==t)&((i==j) if j else i>0)
            if k.sum()==0:continue
            r=result[groupe][n]={v:stats(dist[v][k]) for v in ver}
            print(t,n,*[list(v.values())for v in r.values()])
    for b in np.unique(bande):
        k=(cl==6)&(bande==b)
        if k.any():result['bandes'][str(int(b))]={v:stats(dist[v][k])for v in ver}
    k=np.isfinite(dz['V54'])&np.isfinite(dz['V55'])
    result['sol']={v:stats(dz[v][k])for v in ver}
    print('Sol',len(sol),result['sol'],'baies',result['baies'])
    tableau('lidar','x_nef,y_nord,z_ngf,bande,classe,zone,V54_m,V55_m',np.round(np.c_[q,bande,cl,i,dist['V54'],dist['V55']],6))
    tableau('sol','x_nef,y_nord,z_ngf,bande,dz_V54,dz_V55,contact_V54,contact_V55',
            [[*np.round(u,6),a,b]for u,a,b in zip(np.c_[sol,vol,dz['V54'],dz['V55']],obj['V54'],obj['V55'])])
    tableau('baies','version,numero,nature,x_nef,z_ngf,objet,matiere,retrait_m,atteint',[[v]+l for v in ver for l in fer[v]])
    tableau('seuils','version,numero,nature,x_nef,z_ngf,objet,matiere,retrait_m,atteint',[[v]+l for v in ver for l in interieur[v]])
    print('Intérieur des baies',result['seuils'])
    (D/'Mesures/comparaison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))

