"""Intersections des nouveaux bâtiments et de leurs voisins, après réouverture."""
from mesurer import *
def contact():
    ouvrage=[]
    for i,n,w,f,p,m in geometrie('apres'):
        if 'L06' in n or n.startswith(('L02','L03')):
            ouvrage.append((n,w.min(0),w.max(0),BVHTree.FromPolygons(w.tolist(),f.tolist(),all_triangles=True)))
    bilan={n:{}for n,*_ in ouvrage}
    for _,q,V,F,p,m in geometrie('apres'):
        if q in bilan:continue
        for n,a,b,t in ouvrage:
            if np.any(V.max(0)<a) or np.any(V.min(0)>b):continue
            zone=((V[F].min(1)<=b)&(V[F].max(1)>=a)).all(1)
            if not zone.any():continue
            u,j=np.unique(F[zone].ravel(),return_inverse=True)
            test=BVHTree.FromPolygons(V[u].tolist(),j.reshape(-1,3).tolist(),all_triangles=True)
            N=len(t.overlap(test))
            if N:bilan[n][q]=N
    (D/'Mesures/appuis.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2))
    print(bilan)
if __name__=='__main__':contact()
