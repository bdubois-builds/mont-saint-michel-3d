"""Tests d'occultation sur la géométrie évaluée du master, format des deux vues 5:3."""
from mesurer import *
import sys
from collections import Counter
from cours import SCAN,LOGIS,ABB
def examiner(source,taille=400):
    V=[];F=[];I=[];noms=[]
    for i,n,w,f,p,m in geometrie(source):
        noms.append(n)
        X=w[f,2].max(1)>41
        if not X.any():continue
        j,g=np.unique(f[X].ravel(),return_inverse=True)
        F.extend((g.reshape(-1,3)+len(V)).tolist());V.extend(w[j].tolist());I.extend([n]*int(X.sum()))
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    R={}
    for name,pt,dr,l in [('Liaison',(54.11,31.12,82.38),(-.874,-.615,-.782),29),('Degre',(40.63,20.507,73.64),(-.228,.412,-1),20)]:
        q=Vector(dr).to_track_quat('-Z','Y')
        stats=Counter();lignes=[]
        for j in range(3*taille//5):
            v=(j+.5)/(3*taille//5)
            for i in range(taille):
                u=(i+.5)/taille
                P,_,k,_=tree.ray_cast(pt,q @ Vector(((u-.5)*36/l,(.5-v)*21.6/l,-1)))
                n=I[k] if k!=None else 'Vide'
                groupe='V46' if n.startswith('V46 •')else ('Autres constructions' if n not in [SCAN,LOGIS,ABB,'Vide','Terrasse ouest et soubassements','Versants et grève du Mont','Abbatiale'] else n)
                stats[groupe]+=1
                if groupe not in ('V46','Autres constructions'):lignes.append([i,j,groupe,*(list(P)if P else [])])
        R[name]=dict(stats);print(source,name,R[name])
        if source!='avant' and lignes:
            with (D/(name+'-residus.csv')).open('w')as f:csv.writer(f).writerows(lignes)
    return R
if __name__=='__main__':
    if len(sys.argv)>1:examiner(sys.argv[1],int(sys.argv[2]))
    else:
        R={v:examiner(v,600)for v in ['avant','apres']}
        (D/'Mesures/cadrages.json').write_text(json.dumps(R,indent=2,ensure_ascii=False))

