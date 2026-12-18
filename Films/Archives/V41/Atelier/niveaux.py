"""Tester des translations verticales autour du dispositif de la PR 40. Aucun changement de scène."""
from mesurer import *
def local(part):
    V=[];F=[]
    for i,k,w,f,p,m in geometrie('claude'):
        if any(a in k for a in part) and k.startswith('V40'):
            F.extend((f+len(V)).tolist());V.extend(w.tolist())
    return BVHTree.FromPolygons(V,F,all_triangles=True)
if __name__=='__main__':
    pts=list(csv.DictReader((D/'Mesures/rayons-PR40.csv').open()))
    with (D/'Mesures/niveaux-PR40.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(['zone','translation_cm','mediane_3D','p90_3D','mediane_abs_vert','p90_vert','mediane_signee_vert','nombre_20cm_3D'])
        for part,names in [('parapet',('Bastion • parapet','Bastion • chape','Bastion • couvertine')),('guérite',('Guérite',))]:
            t=local(names)
            P=np.array([[float(e[a])for a in ('x','y','laser','PR40')]for e in pts if e['famille']==part])
            for cm in range(-12,7):
                D3=np.array([t.find_nearest((x,y,z-cm*.01))[-1]for x,y,z,_ in P])
                V=P[:,3]-P[:,2]+cm*.01
                out.writerow([part,cm,r(np.median(D3)),r(np.percentile(D3,90)),r(np.median(abs(V))),r(np.percentile(abs(V),90)),r(np.median(V)),int((D3<.2).sum())])
