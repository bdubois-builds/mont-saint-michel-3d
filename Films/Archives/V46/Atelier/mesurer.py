"""Contrôles en coordonnées monde sur les maillages évalués après réouverture."""
from secteur import *
import bpy,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def arbre(nom,bounds,ajouts=False):
    V=[];F=[];I=[];names=[]
    u,v,r,t=bounds
    for i,n,w,f,p,m in geometrie(nom):
        if ajouts and not n.startswith('V46 •'):continue
        if not len(f) or 'feuilles' in n or 'Buisson' in n or 'Arbre' in n:continue
        X=w[f,:2]
        k=(X[:,:,0].min(1)<v)&(X[:,:,0].max(1)>u)&(X[:,:,1].min(1)<t)&(X[:,:,1].max(1)>r)
        if not k.any():continue
        j,a=np.unique(f[k].ravel(),return_inverse=True)
        F.extend((a.reshape(-1,3)+len(V)).tolist());V.extend(w[j].tolist());I.extend([len(names)]*int(k.sum()));names.append(n)
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    def hit(x,y,z=105):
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
    rect=(20,57,6,39)
    ancien,avant=arbre('avant',rect)
    actuel,apres=arbre(nom,rect)
    neuf,ajouts=arbre(nom,rect,True)
    resultats={}
    from cours import ud,nord,front,sud,ouest,toit
    u,d=ud(x,y)
    couverture=(u>5.582-.078*(d+5))&(u<9.508-.078*(d+5))&(d>-6.283)&(d< -3.244)
    jardin=(u>sud(d)+.2)&(u<nord(d))&(d> -15.039)&(d<front(u))
    cour=(u>2.73)&(u<9.146)&(d>ouest(u))&(d< -6.34)
    zones={
        'ensemble':jardin|cour|couverture,
        'jardin':jardin,
        'allees':jardin&(z>73.11)&(z<73.24),
        'margelle':(u+2.543)**2+(d+11.954)**2<.69**2,
        'front':(u> -6.1)&(u<2.72)&(d>front(u)-.376)&(d<front(u)+.252)&(z<74.9),
        'nord':cour,
        'couverture':couverture,
        'toitHorsTour':couverture&(d< -3.835),
        'degre':(u> -4)&(u<4.26)&(d>-6.446-.104*u)&(d< -5.151-.104*u),
        'cadre':(u> -10)&(u<10)&(d> -17)&(d<0),
    }
    with (rep/'residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['zone','x','y','bande','laser','delta45','delta46','distance45','distance46','surface45','surface46'])
        for zone,mask in zones.items():
            k=np.flatnonzero(mask&(num==1))
            ab=[]
            for i in k:
                P=(x[i],y[i],z[i])
                a,o=avant(*P[:2]);d,n=apres(*P[:2])
                v=(a-z[i],d-z[i],ancien.find_nearest(P)[3],actuel.find_nearest(P)[3])
                out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),*map(r,v),o,n])
                ab.append(v)
            rec={}
            for phase,err in zip(['V45','V46','surface45','surface46'],np.array(ab).T):
                rec[phase]=stats(err);rec[phase]['sup1']=int((np.abs(err)>1).sum())
            for vol in (21,22):
                j=(b[k]==vol)
                rec[str(vol)]={n:stats(e[j])for n,e in zip(('V45','V46'),np.array(ab).T)}
            print(zone,*(rec[N][q]for N in ('V45','V46','surface45','surface46')for q in ('abs','p90','sup1')),len(k))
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
    np.savetxt(rep/'passage.csv',J,fmt='%.5f',header='x,y,sol45,sol46,distance_ajouts_a_162cm,hauteur_libre,decalage',comments='',delimiter=',')
    resultats['passage']=dict(positions=len(J),sol_max=r(np.max(abs(J[:,2]-J[:,3]))),garde=r(np.min(J[:,5])),distance=r(np.min(J[:,4])),vides=int(np.isnan(J[:,:5]).sum()))
    (rep/'bilan.json').write_text(json.dumps(resultats,ensure_ascii=False,indent=1))
if __name__=='__main__':
    import sys
    calculer(sys.argv[1] if len(sys.argv)>1 else 'apres')
