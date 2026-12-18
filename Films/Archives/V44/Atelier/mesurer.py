"""Contrôles en coordonnées monde sur les maillages évalués après réouverture."""
from secteur import *
import bpy,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def arbre(nom,bounds,ajouts=False):
    V=[];F=[];I=[];names=[]
    u,v,r,t=bounds
    for i,n,w,f,p,m in geometrie(nom):
        if ajouts and not n.startswith('V44 •'):continue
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
    rep=D/'Mesures'
    x,y,z,c,num,b=laser()
    rect=(39,57,10,39)
    ancien,avant=arbre('avant',rect)
    actuel,apres=arbre(nom,rect)
    neuf,ajouts=arbre(nom,rect,True)
    resultats={}
    cellules=list(csv.DictReader(open(rep/'cellules.csv')))
    tous=np.flatnonzero((num==1)&(x>=42)&(x<53)&(y>=12)&(y<32))
    idx=tous[c[tous]==6]
    # Échantillon d'origine reconstitué avec la grille V39, pas de 10 cm.
    # Le masque des deux états est celui de l'avant.
    from scipy.ndimage import minimum_filter,maximum_filter
    grille=np.array([[avant(i*.1+.05,j*.1+.05)[0]for i in range(424,517)] for j in range(174,207)])
    grille=np.nan_to_num(np.rint(100*grille))
    lo=minimum_filter(grille,9);hi=maximum_filter(grille,9)
    ix=np.rint(x*100).astype(int)//10-424;iy=np.rint(y*100).astype(int)//10-174
    def stable(i):
        a=iy[i];d=ix[i]
        return lo[a,d]>=400 and hi[a,d]-lo[a,d]<150
    with (rep/'residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['zone','x','y','bande','laser','delta43','delta44','distance43','distance44','surface43','surface44'])
        for zone in ('L21-stable','L21','L30','L33','ouest','est','toit','couronne','enveloppe','front','cadre','tous'):
            C={(int(float(l['x'])),int(float(l['y'])))for l in cellules if l['id']==zone.split('-')[0]}
            if C:k=[i for i in idx if (int(x[i]),int(y[i])) in C and (zone!="L21-stable" or stable(i))]
            elif zone=='est':k=[i for i in idx if 48.6<=x[i]<51.91 and 18<=y[i]<21]
            elif zone=='ouest':k=[i for i in idx if 43.52<=x[i]<46.85 and 18<=y[i]<21]
            elif zone=='toit':k=[i for i in idx if 43.3<=x[i]<51.25 and 13.4<=y[i]<18]
            elif zone=='couronne':k=[i for i in idx if 43<=x[i]<52 and 18<=y[i]<21]
            elif zone=='enveloppe':k=[i for i in tous if 43<=x[i]<52 and 17.4<=y[i]<21.25]
            elif zone=='front':k=[i for i in tous if 43.9<=x[i]<52 and 19<=y[i]<21.25 and 59.3<z[i]<70.86]
            elif zone=='cadre':k=[i for i in idx if 42<=x[i]<53 and 12<=y[i]<22]
            else:k=[i for i in tous if y[i]<22]
            ab=[]
            for i in k:
                P=(x[i],y[i],z[i])
                a,o=avant(*P[:2]);d,n=apres(*P[:2])
                v=(a-z[i],d-z[i],ancien.find_nearest(P)[3],actuel.find_nearest(P)[3])
                out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),*map(r,v),o,n])
                ab.append(v)
            rec={}
            for phase,err in zip(['V43','V44','surface43','surface44'],np.array(ab).T):
                rec[phase]=stats(err);rec[phase]['sup1']=int((np.abs(err)>1).sum())
            for vol in (21,22):
                j=(b[k]==vol)
                rec[str(vol)]={n:stats(e[j])for n,e in zip(('V43','V44'),np.array(ab).T)}
            print(zone,*(rec[N][q]for N in ('V43','V44','surface43','surface44')for q in ('abs','p90','sup1')),len(k))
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
    np.savetxt(rep/'passage.csv',J,fmt='%.5f',header='x,y,sol43,sol44,distance_ajouts_a_162cm,hauteur_libre,decalage',comments='',delimiter=',')
    resultats['passage']=dict(positions=len(J),sol_max=r(np.max(abs(J[:,2]-J[:,3]))),garde=r(np.min(J[:,5])),distance=r(np.min(J[:,4])),vides=int(np.isnan(J[:,:5]).sum()))
    (rep/'bilan.json').write_text(json.dumps(resultats,ensure_ascii=False,indent=1))
if __name__=='__main__':
    import sys
    calculer(sys.argv[1] if len(sys.argv)>1 else 'apres')
