"""Contrôles en coordonnées monde sur les maillages évalués après réouverture."""
from secteur import *
import bpy,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def arbre(nom,bounds,ajouts=False):
    V=[];F=[];I=[];names=[]
    u,v,r,t=bounds
    for i,n,w,f,p,m in geometrie(nom):
        if ajouts and not n.startswith('V42 •'):continue
        if not len(f) or 'feuilles' in n or 'Buisson' in n or 'Arbre' in n:continue
        X=w[f,:2]
        k=(X[:,:,0].min(1)<v)&(X[:,:,0].max(1)>u)&(X[:,:,1].min(1)<t)&(X[:,:,1].max(1)>r)
        if not k.any():continue
        j,a=np.unique(f[k].ravel(),return_inverse=True)
        F.extend((a.reshape(-1,3)+len(V)).tolist());V.extend(w[j].tolist());I.extend([len(names)]*int(k.sum()));names.append(n)
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    def hit(x,y,z=90):
        h=tree.ray_cast((float(x),float(y),float(z)),(0,0,-1))
        return (h[0].z,names[I[h[2]]]) if h[0]!=None else (np.nan,'vide')
    return tree,hit
def r(x):return round(float(x),4)
def stats(E):
    g=E[np.isfinite(E)];a=np.abs(g)
    return dict(n=len(E),vides=len(E)-len(g),med=r(np.median(g)),abs=r(np.median(a)),p90=r(np.percentile(a,90)),moins20=r(np.mean(a<.2)))
def calculer(nom):
    x,y,z,c,num,b=laser()
    rect=(36.,52.,39.,55.)
    u,v,s,t=rect
    ancien,avant=arbre('avant',rect)
    actuel,apres=arbre(nom,rect)
    neuf,_=arbre(nom,rect,True)
    resultats={}
    cellules=list(csv.DictReader(open(D/'Mesures/cellules.csv')))
    idx=np.flatnonzero((num==1)&(c==6)&(x>u)&(x<v)&(y>s)&(y<t))
    with (D/'Mesures/residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(['zone','x','y','bande','laser','delta41','delta42','surface42'])
        for zone in ('L08','L14','cadre'):
            C={(int(np.floor(float(l['x']))),int(np.floor(float(l['y']))))for l in cellules if l['id']==zone}
            k=([i for i in idx if (int(np.floor(x[i])),int(np.floor(y[i]))) in C] if C else
               [i for i in idx if 38.8<x[i]<48.6 and 41.9<y[i]<52.4])
            ab=[]
            for i in k:
                a,_=avant(x[i],y[i]);d,n=apres(x[i],y[i])
                out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),r(a-z[i]),r(d-z[i]),n])
                ab.append((a-z[i],d-z[i]))
            rec={}
            for phase,err in zip(['V41','V42'],np.array(ab).T):
                rec[phase]=stats(err);rec[phase]['sup1']=int((np.abs(err)>1).sum())
            print(zone,rec)
            resultats[zone]=rec
    T=np.loadtxt(D/'Mesures/Trajet-V26.csv',delimiter=',',skiprows=1)
    trajet=[]
    for q in T:
        i=int(q[0]);a,h,H=q[4:7]
        if not (u<a<v and s<h<t):continue
        P=(a,h,H)
        s0=avant(*P)[0];s1=apres(*P)[0]
        prox=neuf.find_nearest(P)[-1]
        q=neuf.ray_cast(P,(0,0,1))[0]
        libre=q.z-s1 if q else np.nan
        trajet.append([i,a,h,H,s0,s1,prox,libre,actuel.find_nearest(P)[-1]])
    np.savetxt(D/'Mesures/camera.csv',trajet,fmt='%.5f',header='image,x,y,z,sol41,sol42,dist_ajouts,hauteur_libre_ajouts,dist_scene',comments='',delimiter=',')
    J=np.asarray(trajet)
    i=np.argmin(J[:,6]);j=np.nanargmin(J[:,7]);l=np.argmin(J[:,8])
    print('voisin',J[i]);print('libre',J[j]);print('scene',J[l]);print('sol',np.max(abs(J[:,4]-J[:,5])))
    resultats['trajet']=dict(images=len(J),extremites=[int(J[:,0].min()),int(J[:,0].max())],distance_min=r(J[i,6]),image_min=int(J[i,0]),libre_min=r(J[j,7]),image_libre=int(J[j,0]),scene_min=r(J[l,8]),image_scene=int(J[l,0]),sol_max=r(np.max(abs(J[:,4]-J[:,5]))))
    from passage import Z0,Z1,CY,CX,R,r as rayon,uv,N,X0,rive,YA,YB
    marches=[];cour=[]
    for t in (.15,.5,.85):
        h=YA+(YB-YA)*t
        d=(rive(h)-X0)/N
        alt=[apres(X0+d*(k+.5),h,55)[0]for k in range(-1,N+1)]
        marches+=list(-np.diff(alt[1:]));cour+=list(np.abs(np.array(alt[:2])-Z1))+[abs(alt[-1]-Z0)]
    print('volée',min(marches),max(marches),max(cour))
    resultats['volee']=dict(contremarches=N,profils=3,min=r(min(marches)),max=r(max(marches)),jonction=r(max(cour)))
    # Vérifier la jonction sur 3 profils du retour et sur toute la rive du pont.
    H=[]
    for a in np.linspace(.15,.85,3):
        for t in np.linspace(-1.28,R*np.pi/2+.68,129):
            px,py=uv(t,-.46-a*(R-rayon-.55))
            H.append(Z1-apres(px,py,Z1+.15)[0])
    p=[]
    for h in np.arange(YB+.03,CY+rayon-.02,.055):
        for dx in [-.017,.017]:
            p.append(Z0-apres(rive(h)+dx,h,Z0+.10)[0])
    print('liaisons',r(max(abs(np.array(H)))),r(max(abs(np.array(p)))))
    resultats['raccords']=dict(ronde=len(H),rive=len(p),haut=r(max(abs(np.array(H)))),bas=r(max(abs(np.array(p)))))
    if nom=='apres':
        (D/'Mesures/bilan.json').write_text(json.dumps(resultats,indent=2,ensure_ascii=False)+'\n')
    return resultats
if __name__=='__main__':
    import sys
    calculer(sys.argv[1] if len(sys.argv)>1 else 'apres')
