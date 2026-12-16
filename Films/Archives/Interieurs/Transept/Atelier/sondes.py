"""Mesurer dans l'axe du transept et en plan sur 3 grilles. Le sondage ne complète aucune paroi."""
from axes import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import csv
def tree(*prefix):
 V1=[];F=[];idx=0
 for i,n,k,m,c,t in R:
    if n.startswith(prefix):
        v,f=geo(i); V1.extend(v.tolist());F.extend((f+idx).tolist());idx+=len(v)
 assert F
 return BVHTree.FromPolygons(V1,F,all_triangles=True)
def sonde(arbre,x,y,z,s):
    a=arbre.ray_cast((x,y,z),(0,0,s),14)[0]
    return round(float(a.z),5) if a is not None else None
def mesure():
 dalle=tree(A)
 info={}
 with (p/'Sondages.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['Crypte','Est','Nord','Sol','Intrados','Sommet_maillage','Sous_face','Dallage','Intervalle','Type'])
    for k,N in [('TC',12.726),('SM',-12.303)]:
        vout=tree(*(['TC • Deux travées','TC • Pénétrations','TC • Arc en plein','TC • Badigeon','TC • Piles et'] if k=='TC' else ['SM • Petit appareil','SM • Claveaux','CR • SM •']))
        sol=tree('TC • Dallage de pierre') if k=='TC' else tree('SM • Dallage','SM • Lit de sable')
        def probe(x,y,code):
            r=[sonde(a,x,y,z,s) for a,z,s in [(sol,71.82,-1),(vout,72.1,1),(vout,80.2,-1),(dalle,80,1),(dalle,81,-1)]]
            d=round(r[3]-r[2],5) if r[2]!=None and r[3]!=None else None
            w.writerow([k,round(x,5),round(y,5),*r,d,code]);return [*r,d]
        a=probe(0,N,'axe')
        b=[probe(x,N,'clef') for x in [-2.65,2.55]]
        info[k]={'axe':a,'paralleles':b}
        for m in [0.1,0.05]:
          P=[]
          for i in range(-round(3.6/m),round(3.6/m)+1):
            for j in range(-round(2.5/m),round(2.5/m)+1):
                r=probe(i*m,N+j*m,'maille '+str(m))
                assert all(q!=None for q in r)
                P.append(r)
          y=np.array(P)
          info[k][str(m)]=dict(n=len(y),total=(2*round(3.6/m)+1)*(2*round(2.5/m)+1),min=y.min(0).tolist(),median=np.median(y,axis=0).tolist(),max=y.max(0).tolist())
        print(k,a,b,info[k]['0.05'])
 (p/'Grilles.json').write_text(json.dumps(info,indent=1))
if __name__=='__main__':mesure()
