"""Grille de sondage dans la scène 00. Contrôle géométrique de deux volumes candidats."""
from repere import *
from mesures import calage
from mathutils.bvhtree import BVHTree
from bisect import bisect_right
def tester(src):
    master,visite,T=ouvrir(src)
    points=[];faces=[];noms=[];idx=[]
    mat=calage('C16')[0]
    choix=[('B',784,949),('Avant-salle',772,1113),('Chevaliers',549,882)]
    zones=[]
    for _,u,v in choix:
        x,y=np.r_[u,v,1]@mat
        zones.append((np.array([x-2.1,y-2.1,-1.]),np.array([x+2.1,y+2.1,7.82])))
    for o in sorted(master.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.hide_render or not o.data.vertices:continue
        v=boite(o,T);a=v.min(0);b=v.max(0)
        if not any((a<hi).all() and (b>lo).all() for lo,hi in zones):continue
        V,F=geometrie(o,T,True);T3=V[F]
        l,h=T3.min(1),T3.max(1)
        m=np.logical_or.reduce([(h>lo).all(1)&(l<hi).all(1) for lo,hi in zones])
        if not m.any():continue
        ids,I=np.unique(F[m].ravel(),return_inverse=True)
        noms.append(o.name);idx.append(len(faces))
        faces.extend((I.reshape(-1,3)+len(points)).tolist());points.extend(V[ids].tolist())
    bvh=BVHTree.FromPolygons(points,faces,all_triangles=True)
    mat=calage('C16')[0]
    def sonde(x,y,z,dist,direction=(0.,0.,-1.)):
        hit,_,i,r=bvh.ray_cast((float(x),float(y),float(z)),direction,dist)
        if hit is None:return '',None
        return noms[bisect_right(idx,i)-1],round(hit.z,3)
    with (root/'Sondages.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Zone','u','v','X_HT','Y_HT','Premier impact','Z_HT'])
        for nom,u,v in choix:
            liste=[]
            for du in range(-16,17,4):
                for dv in range(-16,17,4):
                    x,y=np.r_[u+du,v+dv,1]@mat
                    obj,z=sonde(x,y,7.80,8.76)
                    liste.append(obj);w.writerow([nom,u+du,v+dv,round(x,3),round(y,3),obj,z])
            print(nom,collections.Counter(liste))
if __name__=='__main__':tester(sys.argv[1])
