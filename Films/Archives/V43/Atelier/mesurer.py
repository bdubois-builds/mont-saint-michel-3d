"""Contrôles en coordonnées monde sur les maillages évalués après réouverture."""
from secteur import *
import bpy,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def arbre(nom,bounds,ajouts=False):
    V=[];F=[];I=[];names=[]
    u,v,r,t=bounds
    for i,n,w,f,p,m in geometrie(nom):
        if ajouts and not n.startswith('V43 •'):continue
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

def calculer(nom='apres'):
    from barbacane import gauche,droite,haut,bord,Y0,Y1,G,H,N,cour,ext,zronde,ouest
    rep=D/'Mesures'
    x,y,z,c,num,b=laser()
    rect=(40.,56.,18.,39.)
    ancien,avant=arbre('avant',rect)
    actuel,apres=arbre(nom,rect)
    neuf,ajouts=arbre(nom,rect,True)
    resultats={}
    cellules=list(csv.DictReader(open(rep/'cellules.csv')))
    tous=np.flatnonzero((num==1)&(x>=42)&(x<55)&(y>=21)&(y<35))
    idx=tous[c[tous]==6]
    with (rep/'residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['zone','x','y','bande','laser','delta42','delta43','distance42','distance43','surface42','surface43'])
        for zone in ('L15','L30','L33','cadre','est','ensemble'):
            C={(int(float(l['x'])),int(float(l['y'])))for l in cellules if l['id']==zone}
            if C:k=[i for i in idx if (int(x[i]),int(y[i])) in C]
            elif zone=='est': k=[i for i in tous if 51.6<=x[i]<54.6 and 21.8<=y[i]<33.5]
            elif zone=='ensemble':k=tous
            else:k=idx
            ab=[]
            for i in k:
                P=(x[i],y[i],z[i])
                a,o=avant(*P[:2]);d,n=apres(*P[:2])
                v=(a-z[i],d-z[i],ancien.find_nearest(P)[3],actuel.find_nearest(P)[3])
                out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),*map(r,v),o,n])
                ab.append(v)
            rec={}
            for phase,err in zip(['V42','V43','surface42','surface43'],np.array(ab).T):
                rec[phase]=stats(err);rec[phase]['sup1']=int((np.abs(err)>1).sum())
            for vol in (21,22):
                j=(b[k]==vol)
                rec[str(vol)]={n:stats(e[j])for n,e in zip(('V42','V43'),np.array(ab).T)}
            print(zone,*(rec[N][q]for N in ('V42','V43','surface42','surface43')for q in ('abs','p90','sup1')),len(k))
            resultats[zone]=rec
    # Sept profils à travers la porte et le cheminement principal.
    public=[]
    for u in np.linspace(-1.14,1.14,7):
        for v in np.arange(22.00,37.51,.05):
            a=u+np.interp(v,[22,29,33,35,37.5],[48.60,49.19,49.74,49.74,49.48])
            p=avant(a,v,52.95)[0];q=apres(a,v,52.95)[0]
            V=(a,v,q+.025)
            t=actuel.ray_cast(V,(0,0,1))[0]
            P=(a,v,p+1.62)
            public.append([a,v,p,q,neuf.find_nearest(P)[3],t.z-q if t else np.inf,u])
    J=np.asarray(public)
    print('sol',J[np.argmax(abs(J[:,2]-J[:,3]))],'passage',J[np.argmin(J[:,5])],'ajouts',J[np.argmin(J[:,4])])
    np.savetxt(rep/'passage.csv',J,fmt='%.5f',header='x,y,sol42,sol43,distance_ajouts_a_162cm,hauteur_libre,decalage',comments='',delimiter=',')
    resultats['passage']=dict(positions=len(J),sol_max=r(np.max(abs(J[:,2]-J[:,3]))),garde=r(np.min(J[:,5])),distance=r(np.min(J[:,4])),vides=int(np.isnan(J[:,:5]).sum()))
    # Les chemins et parapets existants au pied est sont contrôlés séparément.
    P=[]
    for y0 in np.arange(22,34.4,.08):
        for d in (.55,.70,.85):
            x0=ext(y0)+d
            p=avant(x0,y0)[0];q=apres(x0,y0)[0]
            P.append([x0,y0,p,q])
    P=np.array(P);print('pied',P[np.argmax(abs(P[:,2]-P[:,3]))])
    resultats['pied']=dict(positions=len(P),sol_max=r(np.max(abs(P[:,2]-P[:,3]))))
    # Contremarches réelles, sur les pierres, et jonction au couronnement.
    vol=[]
    for t in (.15,.5,.85):
        for j in range(-1,N+1):
            v=Y0+(j+.50)*G
            u=gauche(v)+1.16*t
            vol.append([t,1,j,u,v,apres(u,v)[0]])
        for j in range(-1,6):
            v=32.01+(j+.50)*.3
            u=bord(v)-1.2*t
            vol.append([t,2,j,u,v,apres(u,v)[0]])
    J=np.asarray(vol)
    np.savetxt(rep/'degre.csv',J,fmt='%.5f',header='fraction,volee,indice,x,y,altitude',comments='',delimiter=',')
    for s in (1,2):
        A=np.array([np.diff(J[(J[:,0]==t)&(J[:,1]==s),-1]) for t in (.15,.5,.85)])
        print('volée',s,A[:,:-1].min(),A[:,:-1].max(),A[:,-1]);print(A[1].round(3))
        resultats['degre'+str(s)]=dict(marches=A.shape[1]-1,min=r(A[:,:-1].min()),max=r(A[:,:-1].max()),jonction=r(np.abs(A[:,-1]).max()))
    # V26, trajectoire livrée, distincte du cheminement de contrôle.
    T=np.loadtxt(rep/'Trajet-V26.csv',delimiter=',',skiprows=1)
    A=np.array([neuf.find_nearest(q)[3]for q in T[:,4:7]])
    resultats['trajet']=dict(images=len(A),min=r(A.min()),image=int(T[A.argmin(),0]))
    print(resultats['trajet'])
    (rep/'bilan.json').write_text(json.dumps(resultats,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    import sys
    calculer(sys.argv[1] if len(sys.argv)>1 else 'apres')
