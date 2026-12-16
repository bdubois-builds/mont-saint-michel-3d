"""Sondages verticaux depuis les trois vols. Les mesures sont faites dans la scène 00."""
from repere import *
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];c=p/'calculs'
def lecture():
    z=np.load(c/'geometry.npz');index=json.loads((c/'noms.json').read_text());poses=np.load(c/'pistes.npz')
    pts=[];ids=[];slices={}
    for k,A in list(poses.items())+[('04',None)]:
        if k=='04':
            t=np.arange(-100,445)*.025
            xy=np.array([1.38105078,-19.81164445])+np.outer(t,[-.16129238,.98690667])
            P=np.c_[xy,79.36+1.72*np.clip((6.7-t)/4.6,0,1)]
            norm=np.tile([.98690667,.16129238],(len(P),1))
        else:
            P=A[:,:3]
            t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
            j=np.arange(len(P));d=P[np.minimum(j+3,len(j)-1),:2]-P[np.maximum(j-3,0),:2]
            z0=np.linalg.norm(d,axis=1)
            d[z0<.0001]=A[z0<.0001,3:5]
            norm=np.stack((-d[:,1],d[:,0]),1)/np.linalg.norm(d,axis=1)[:,None]
        if k=='04':off=[0,-.175,.175,-.35,.35]
        else:off=[0,-.125,.125,-.25,.25]
        slices[k]=[len(pts),len(P),t]
        for i,v in enumerate(P):
            for j,x in enumerate(off):
                pts.append([v[0]+norm[i,0]*x,v[1]+norm[i,1]*x,v[2]])
                ids.append([k,i+1,round(t[i],5),x])
    pts=np.array(pts);a,b,d=pts.T;L=len(a)
    bas=np.full(L,55.);haut=np.full(L,94.);ib=np.full(L,-1,int);ih=np.full(L,-1,int)
    print('Sondes',L,flush=True)
    for e,(code,nom,n) in enumerate(index):
        v=z[code+'v'];lo=v.min(0)-.001;hi=v.max(0)+.001
        rows=np.flatnonzero((lo[0]<a)&(a<hi[0])&(lo[1]<b)&(b<hi[1])&(lo[2]<haut)&(hi[2]>bas))
        if not len(rows):continue
        tree=BVHTree.FromPolygons(v.tolist(),z[code+'t'].tolist(),all_triangles=True)
        for j in rows:
            if lo[2]<d[j]:
                hit,_,_,_=tree.ray_cast(pts[j],(0,0,-1),d[j]-bas[j])
                if hit and hit.z>bas[j]:bas[j]=hit.z;ib[j]=e
            if hi[2]>d[j]:
                hit,_,_,_=tree.ray_cast(pts[j],(0,0,1),haut[j]-d[j])
                if hit and hit.z<haut[j]:haut[j]=hit.z;ih[j]=e
        del tree
    np.savez(c/'rayons.npz',pts=pts,bas=bas,haut=haut,ib=ib,ih=ih)
    (p/'Objets.json').write_text(json.dumps({i[0]:i[1] for i in index},ensure_ascii=False,indent=1))
    import gzip
    with gzip.open(p/'Sondages.csv.gz','wt',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('Scene,Image_ou_point,Distance_en_plan_m,Decalage_m,X_HT,Y_HT,Z_depart,Z_sol,Z_ciel,Support,Sous_face'.split(','))
        for j in range(L):
            w.writerow([*ids[j],*pts[j].round(5),round(bas[j],5) if ib[j]>=0 else '',round(haut[j],5) if ih[j]>=0 else '',index[ib[j]][0] if ib[j]>=0 else '',index[ih[j]][0] if ih[j]>=0 else ''])
    for k,(i,n,t) in slices.items():
        A=slice(i,i+n*5)
        low=d[A]-bas[A];clear=haut[A]-bas[A]
        print(k,round(t[-1],3),low.min(),low.max(),clear.min(),'absent',(ib[A]<0).sum(),(ih[A]<0).sum(),'bas',(clear<1.95).sum(),flush=True)
if __name__=='__main__':lecture()
