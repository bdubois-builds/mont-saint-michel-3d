"""Conserve les triangles des appuis rencontrés et mesure l'écart aux bases des piles."""
import json, numpy as np,gzip,csv
from pathlib import Path
d=Path(__file__).resolve().parents[1];c=d/'calculs'
def lit():
    with gzip.open(d/'Sondages.csv.gz','rt',encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
if __name__=='__main__':
    rows=lit()
    ids=set(i[9] for i in rows)|{'m1103'}
    # Trois des ensembles de terres cuites supérieurs sont très denses. Les garder tous.
    with np.load(c/'geometry.npz') as z:
        A={i+t:z[i+t] for i in sorted(ids) for t in 'vt'}
        np.savez(c/'appuis.npz',**A)
    import shapely as sh
    pts=np.array([[float(i) for i in r[4:6]] for r in rows if r[0]=='27' and r[3]=='0'])
    t=A['m0559v'][A['m0559t']];j=np.array([35.,-27.,71.9])
    t=t[((t.min(1)-j)<[2,2,.42]).all(1)&((t.max(1)-j)>[-2,-2,-.108]).all(1)]
    # Projection des triangles qui croisent la tranche basse. Écarter les dégénérescences.
    polys=sh.polygons(t[:,:,:2].astype('d'))
    em=sh.union_all(polys[sh.area(polys)>1.e-10],grid_size=.00001)
    dist=sh.distance(sh.points(pts[5010:5160]),em)
    print('gp',dist.min(),dist.argmin()+5011,em.bounds,em.geom_type)
    prof={'enveloppe':sh.to_geojson(em),'image_initiale':5011,'m':dist.round(5).tolist()}
    (d/'Pile.json').write_text(json.dumps(prof))
    print('triangles appuis',sum(len(v) for k,v in A.items() if k.endswith('t')))

