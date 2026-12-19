"""Distance non signée au triangle le plus proche. Aucun filtrage sur le résidu."""
from mesurer import *
from collections import Counter
if __name__=='__main__':
    rect=(35.,52.,39.,55.)
    trees=[arbre(n,rect)[0]for n in ('avant','apres')]
    data=list(csv.DictReader(open(D/'Mesures/residus.csv')))
    R={}
    with (D/'Mesures/surface.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(['zone','x','y','laser','bande','d41','d42','proche_x','proche_y','proche_z','nz'])
        for zone in ('L08','L14','cadre'):
            A=[];B=[];vertical=0;zgrand=0;zproche=0
            for ligne in data:
                if ligne['zone']!=zone:continue
                P=tuple(float(ligne[k]) for k in ('x','y','laser'))
                a=trees[0].find_nearest(P)[3];q,n,_,b=trees[1].find_nearest(P)
                out.writerow([zone,*P,ligne['bande'],r(a),r(b),*map(r,q),r(n.z)])
                A.append(a);B.append(b)
                if abs(float(ligne['delta42']))>1.:
                    zgrand+=1
                    if b<.2:zproche+=1
                    if abs(n.z)<.25:vertical+=1
            R[zone]={'V41':stats(np.array(A)),'V42':stats(np.array(B)),'plus1m':zgrand,'dontMoins20cm':zproche,'dontNormalQuasiHorizontale':vertical,'nbPlus1m3D':int((np.array(B)>1.).sum())}
            print(zone,R[zone])
    (D/'Mesures/surface.json').write_text(json.dumps(R,indent=2,ensure_ascii=False)+'\n')
