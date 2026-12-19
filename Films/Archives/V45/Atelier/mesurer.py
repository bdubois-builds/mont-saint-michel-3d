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
    rect=(33,57,10,39)
    ancien,avant=arbre('avant',rect)
    actuel,apres=arbre(nom,rect)
    neuf,ajouts=arbre(nom,rect,True)
    resultats={}
    from logis import ud
    u,d=ud(x,y)
    M=(num==1)&(u>=-3.15)&(u<6.61)&(d>=-5.29)&(d<1.36)
    # Les classes 1 et 6 sont prises en compte, y compris les retours de paroi.
    zones={
        'emprise':M,
        'bati':M&(c==6),
        'cour':M&(d< -2.14)&(d> -4.76)&(u<5.46)&(u>=-2.3),
        'rive':M&(d> -1.95)&(d< -1.058)&(z>=71.88)&(z<=72.67),
        'chemin':M&(d> -1.)&(d< -.47)&(u>=-.22)&(u<5.65)&(z>=71.18)&(z<71.59),
        'facade':M&(u>-.38)&(u<6.1)&(d>-.475)&(z>53.7)&(z<71.25),
        'contrefort':M&(u>2.505)&(u<4.1)&(d>.21)&(z>53.7)&(z<71.25),
        'sommet':M&(z>71.)&(z<73.)&(d>=-2.),
        'tour':(num==1)&(x>=38.4)&(x<43.22)&(y>=27.2)&(y<=31.2),
        'cadre':(num==1)&(x>=36)&(x<46)&(y>=16)&(y<28),
        'seuil44':(num==1)&(x>=43.52)&(x<46.85)&(y>=18)&(y<21)&(c==6)}
    cellules=[(int(float(l['x'])),int(float(l['y']))) for l in csv.DictReader(open(rep/'cellules.csv')) if l['id']=='L42']
    zones['L42']=(c==6)&(num==1)&np.any([(x>=a)&(x<a+1)&(y>=q)&(y<q+1) for a,q in cellules],axis=0)
    zones['degre']=(num==1)&(u>=-3.98)&(u<4.2)&(d>=-6.44)&(d< -4.82)
    fixe=list(csv.DictReader(open(rep/'L21-V44.csv')))
    with (rep/'residus.csv').open('w')as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['zone','x','y','bande','laser','delta44','delta45','distance44','distance45','surface44','surface45'])
        for zone in [*zones,'L21-stable']:
            if zone=='L21-stable':
                k=[]
                for l in fixe:
                    ids=np.flatnonzero((abs(x-float(l['x']))<.001)&(abs(y-float(l['y']))<.001)&(abs(z-float(l['laser']))<.001)&(b==int(l['bande'])))
                    assert len(ids)==1
                    k.append(ids[0])
            else:k=np.flatnonzero(zones[zone])
            ab=[]
            for i in k:
                P=(x[i],y[i],z[i])
                a,o=avant(*P[:2]);d,n=apres(*P[:2])
                v=(a-z[i],d-z[i],ancien.find_nearest(P)[3],actuel.find_nearest(P)[3])
                out.writerow([zone,r(x[i]),r(y[i]),int(b[i]),r(z[i]),*map(r,v),o,n])
                ab.append(v)
            rec={}
            for phase,err in zip(['V44','V45','surface44','surface45'],np.array(ab).T):
                rec[phase]=stats(err);rec[phase]['sup1']=int((np.abs(err)>1).sum())
            for vol in (21,22):
                j=(b[k]==vol)
                rec[str(vol)]={n:stats(e[j])for n,e in zip(('V44','V45'),np.array(ab).T)}
            print(zone,*(rec[N][q]for N in ('V44','V45','surface44','surface45')for q in ('abs','p90','sup1')),len(k))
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
    np.savetxt(rep/'passage.csv',J,fmt='%.5f',header='x,y,sol44,sol45,distance_ajouts_a_162cm,hauteur_libre,decalage',comments='',delimiter=',')
    resultats['passage']=dict(positions=len(J),sol_max=r(np.max(abs(J[:,2]-J[:,3]))),garde=r(np.min(J[:,5])),distance=r(np.min(J[:,4])),vides=int(np.isnan(J[:,:5]).sum()))
    (rep/'bilan.json').write_text(json.dumps(resultats,ensure_ascii=False,indent=1))
if __name__=='__main__':
    import sys
    calculer(sys.argv[1] if len(sys.argv)>1 else 'apres')
