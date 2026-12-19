"""Contrôles sur les triangles évalués dans les deux scènes, après modificateurs."""
import csv,json
import bpy
from mathutils.bvhtree import BVHTree
from nef import CENTRES,vitre,tableau
from repere import D,local
import numpy as np

def batir(etat):
    a=np.load('secteur-'+etat+'.npz')
    f=json.load(open('secteur-'+etat+'.json'))
    sommets=[];faces=[];sources=[];mat=[];n=0
    for nom,attr in f.items():
        if nom+'v' not in a:
            assert attr[0].startswith('Carreaux en terre cuite'),attr[0]
            continue
        if np.any(np.array(attr[3])<[-30,2,82]) or np.any(np.array(attr[2])>[6,21,104]):continue
        p,t=a[nom+'v'],a[nom+'t']
        # Garder les triangles dépassant les limites de l'emprise.
        ok=(p[t].max(1)>[-30,2,82]).all(1)&(p[t].min(1)<[6,21,104]).all(1)
        if not ok.any():continue
        sommets.append(p);faces.append(t[ok]+n)
        sources.append(np.full(ok.sum(),int(nom)))
        mat.append(a[nom+'m'][a[nom+'a'][ok]])
        n+=len(p)
    v=np.vstack(sommets);t=np.vstack(faces)
    print(etat,len(t),'triangles')
    b=BVHTree.FromPolygons(v,t,all_triangles=True)
    return b,np.concatenate(sources),np.concatenate(mat),f

def rayons(modele):
    b,obj,m,infos=modele
    def envoi(lot,at,axe,prof):
        v,_,i,d=b.ray_cast(at,axe,5.9)
        if i is None:return [lot,*at,'vide','-',None,False]
        f=infos[str(obj[i])]
        profondeur=-v[0] if axe[0] else v[1]
        # Les fers et le verre sont dans la dernière tranche de cinq centimètres.
        return [lot,*at,f[0],f[4][m[i]],round(profondeur,4),bool(-.025<profondeur-prof<.056 and
            (obj[i] in [1342,1352,1362,1372] and m[i] in [8,9] or 'Verrière de la coursière' in f[0] or 'Résille et barlotières' in f[0]))]
    for j,c in enumerate(CENTRES,1):
        for l in (-.582,-.291,-.107,.123,.35,.561):
            for z in np.linspace(91.715,95.206,10):
                yield envoi('Nef '+str(j),(c+l,8.,z),(0,-1,0),vitre(c+l))
    for l in (-.312,-.144,.109,.302):
        for z in np.linspace(88.094,89.122,7):
            y=15.855+l
            yield envoi('Coursière',(-10,y,z),(1,0,0),tableau(y))

def nuage():
    g=np.load('ign.npz');f=g['feat'];p=g['xyz']*.01
    k=(f[:,0]==6)&(f[:,1]==1)
    t=local(p[k]);x,y,z=t.T
    zones=np.zeros(len(x),'i')
    zones[(x>-6.14)&(x<4.16)&(y>9.3)&(y<19.44)&(z>93.)&(z<102.)]=1
    zones[(x>-6.13)&(x<5.23)&(y>5.36)&(y<=9.3)&(z>96.)&(z<103.3)]=2
    zones[(x>-28.38)&(x<-6.97)&(y>5.17)&(y<8.548+.040*(x+28.79))&(z>88.56)&(z<96.54)]=3
    zones[(x>-8.27)&(x<-6.48)&(y>9.55)&(y<17.6)&(z>84.46)&(z<93.025)]=4
    sel=zones!=0
    return t[sel],zones[sel],f[k,2][sel]

def analyser():
    points,z,bande=nuage()
    tab={};essais={}
    for cle,nom in [('V52','avant'),('V53','apres')]:
        mod=batir(nom);b=mod[0]
        essais[cle]=list(rayons(mod))
        tab[cle]=np.array([b.find_nearest(pt)[3] for pt in points])
        del b,mod
    def stats(t):
        return {'effectif':len(t),'mediane_m':round(float(np.median(t)),4),'p90_m':round(float(np.quantile(t,.9)),4),'plus_50cm':int(sum(t>.5))}
    r={'sondes':{},'lidar':{}}
    for j,nom in enumerate(['Ensemble','Bras nord','Comble haut','Collatéral et nef','Mur de la galerie']):
        sel=z==j if j else z!=0
        r['lidar'][nom]={k:stats(t[sel])for k,t in tab.items()}
    with (D/'Mesures/lidar.csv').open('w',newline='')as f:
        w=csv.writer(f);w.writerow(['x_nef','y_nord','z_ngf','bande','zone','V52_m','V53_m'])
        w.writerows(np.round(np.c_[points,bande,z,tab['V52'],tab['V53']],6))
    with (D/'Mesures/verrieres.csv').open('w',newline='')as f:
        w=csv.writer(f);w.writerow(['version','baie','x','y','z','objet','matière','profondeur','jour'])
        for k,rows in essais.items():
            for v in rows:
                w.writerow([k,*v])
                d=r['sondes'].setdefault(v[0],{}).setdefault(k,[0,0]);d[0]+=int(v[-1]);d[1]+=1
    (D/'Mesures/comparaison.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(r,ensure_ascii=False))
    assert all(a['V53'][0]==a['V53'][1] for a in r['sondes'].values())
if __name__=='__main__':analyser()
