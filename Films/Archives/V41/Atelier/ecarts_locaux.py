"""Reprojeter les échos sur les deux versions et conserver les cas défavorables."""
from mesurer import *
from collections import Counter
if __name__=='__main__':
    x,y,z,c,num,b=laser()
    cellules=list(csv.DictReader(open(D/'Mesures/cellules.csv')))
    with (D/'Mesures/residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(['zone','x','y','bande','laser','delta40','delta41','surface41'])
        for rect,zones in [((119,150,-46,-10),['L01','L02','L03']),((77,92,15,34),['L06']),((35,50,37,57),['L08','L14'])]:
            data=[arbre(n,rect)[1]for n in ('avant','apres')]
            u,v,s,t=rect
            idx=np.flatnonzero((num==1)&(c==6)&(x>u)&(x<v)&(y>s)&(y<t))
            for zone in zones:
                C={(int(np.floor(float(l['x']))),int(np.floor(float(l['y']))))for l in cellules if l['id']==zone}
                k=np.array([i for i in idx if (int(np.floor(x[i])),int(np.floor(y[i]))) in C])
                if not len(k):continue
                errors=[];obj=Counter();pos=Counter()
                for i in k:
                    a,_=data[0](x[i],y[i]);d,n=data[1](x[i],y[i])
                    out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),r(a-z[i]),r(d-z[i]),n])
                    errors.append(d-z[i])
                    if abs(d-z[i])>2:
                        obj[n]+=1;pos[(int(x[i]),int(np.floor(y[i])))]+=1
                print(zone,stats(np.array(errors)),sum(obj.values()),obj.most_common(4),pos.most_common(5))
