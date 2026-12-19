"""Murets V61 évalués après masques. Deux superpositions du jardin sud et abouts en T.

Les faces de la V40 déjà masquées ne sont jamais déposées une seconde fois.
On conserve les substructions des anciennes rives au droit du degré V57.
"""
import numpy as np

RESEAU='Murets, terrasses et garde-corps'
SUD='V57 • Jardin sud • Chaperons et joints d’angle'
M78='Murs • 078.0 • M157'

def unit(v):return v/np.linalg.norm(v)
def normal(d):return np.array([-d[1],d[0]])
def lire(o):
    m=o.data
    M=np.array(o.matrix_world)
    v=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',v)
    xyz=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    return xyz,[list(f.vertices)for f in m.polygons],np.array([p.material_index for p in m.polygons])

def caler_uv(m,F,ancien,nouveau):
    """Continuer les UV affines des parements et des dalles jusque dans la coupe."""
    if not m.uv_layers:return 0
    change=np.any(ancien!=nouveau,axis=1)
    indices=[i for i,f in enumerate(F)if any(change[j]for j in f)]
    for j in indices:
        f=m.polygons[j]
        ids=F[j]
        A=ancien[ids]
        B=nouveau[ids]
        delta=(B-A)@np.linalg.pinv(A-A.mean(axis=0),rcond=1.e-4)
        for couche in m.uv_layers:
            uv=np.array([couche.data[k].uv[:] for k in f.loop_indices])
            for k,p in zip(f.loop_indices,uv+delta@uv):
                couche.data[k].uv=p
    return len(indices)

def appliquer(o,V):
    """Ne toucher à aucun index de face, attribut ou îlot UV."""
    m=o.data
    W=np.linalg.inv(np.array(o.matrix_world))
    local=V@W[:3,:3].T+W[:3,3]
    m.vertices.foreach_set('co',np.ascontiguousarray(local,dtype=np.float32).ravel())
    m.update()

def profils(V,F,M):
    j=np.array([i for i,(f,t) in enumerate(zip(F,M))if t==2 and len(f)==4])
    A=V[np.array([F[i]for i in j])]
    z=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])[:,2]
    k=z>.000001
    return j[k],A[k]

def abouts(V,F,M):
    from scipy.spatial import cKDTree
    ids,A=profils(V,F,M)
    T=np.stack([(A[:,0]+A[:,3])*.5,(A[:,1]+A[:,2])*.5],axis=1)
    L=np.linalg.norm(T[:,1,:2]-T[:,0,:2],axis=1)
    D=(T[:,1,:2]-T[:,0,:2])/L[:,None]
    W=np.linalg.norm(A[:,0,:2]-A[:,3,:2],axis=1)
    Q=T.copy()
    Q[:,0,:2]+=.014*D;Q[:,1,:2]-=.014*D
    stations=cKDTree(Q.reshape(-1,3));centres=cKDTree(T.mean(1)[:,:2])
    def standard(i):
        e=ids[i]
        return (min(abs(W[i]-.37),abs(W[i]-.475))<.0001 and
                e>=9 and all(len(f)==4 for f in F[e-9:e+1]) and
                all(M[e-9:e-4]<2)and all(M[e-4:e+1]==2) and
                np.max(np.abs(V[F[e-5],2]-A[i,:,2]+.10))<.0001)
    # Les angles à bout commun sont réservés à la taille en onglet.
    res=[]
    for i,ends in enumerate(T):
        if not standard(i):continue
        for k,p in enumerate(ends):
            if len(stations.query_ball_point(Q[i,k],.002))!=1:continue
            v=D[i]*(1-2*k)
            for j in centres.query_ball_point(p[:2],1.1):
                if j==i or not standard(j):continue
                t=T[j,0,:2];u=D[j];n=normal(u)
                if abs(v@n)<.30:continue
                if v@n<0:n=-n
                if not .08<(p[:2]-t)@u<L[j]-.08:continue
                if abs((p[:2]-t)@n)>W[j]/2:continue
                coins=A[i,[1,2]if k else [0,3]]
                d=((W[j]-.085)/2-(coins[:,:2]-t)@n)/(v@n)
                if min(d)<.006 or max(d)>L[i]-.042:continue
                along=(coins[:,:2]+np.outer(d,v)-t)@u
                if min(along)<.002 or max(along)>L[j]-.002:
                    # About très oblique. Exiger un deuxième support exactement colinéaire.
                    if min(along)<-.26 or max(along)>L[j]+.26:continue
                    e=int(max(along)>L[j]-.002)
                    if not any(b//2!=j and abs(D[b//2]@u)>.999999 and
                               abs(W[j]-W[b//2])<.0001
                               for b in stations.query_ball_point(Q[j,e],.002)):continue
                dz=coins[:,2]+d*(ends[1-k,2]-p[2])/L[i]-(T[j,0,2]+along*(T[j,1,2]-T[j,0,2])/L[j])
                # La branche arrive soit dans le fût du mur filant, soit au ras du dessus.
                niveau=max(abs(dz))<.018
                if not niveau and not (max(dz)<-.118 and min(dz)>-2.2):continue
                res.append((int(ids[i]),k,int(ids[j]),p,v,L[i],(ends[1-k,2]-p[2])/L[i],
                            t,n,W[j],niveau))
                break
    return len(ids),res

def uniques(F):
    compte=np.bincount([j for f in F for j in f])
    def bloc(e):
        ii=[i for f in F[e-9:e+1] for i in f]
        jj,n=np.unique(ii,return_counts=True)
        assert np.all(compte[jj]==n),(e,'Sommets partagés')
        return jj
    return bloc

def tailler(V,F,M):
    nb,postes=abouts(V,F,M)
    bloc=uniques(F)
    rep=[]
    for e,k,vers,p,v,L,pente,t,n,w,niveau in postes:
        verts=bloc(e)
        corps={i for f in F[e-9:e-4]for i in f}
        entaille=[]
        for i in verts:
            r=V[i]
            if abs((r[:2]-p[:2])@v)>.0001:continue
            # Appui du bout contre le nu du support, réservation de 2 mm dans le joint.
            retrait=(w-(.085 if i in corps or not niveau else 0))/2-.002
            d=(retrait-(r[:2]-t)@n)/(v@n)
            assert .0005<d<L-.025,(e,d)
            r[:2]+=d*v
            if r[2]>.6:r[2]+=d*pente
            entaille.append(d)
        assert len(entaille)==8,(e,len(entaille))
        rep.append(dict(face=e,extremite=k,appui=vers,niveau=bool(niveau),point=p.round(4).tolist(),
                        retrait_min_m=round(min(entaille),4),retrait_max_m=round(max(entaille),4)))
    return nb,rep

def bosquet(V,F,M,dalles):
    # L'ancienne extrémité débouche sur le premier chaperon du retour V57.
    # Sa position et sa hauteur sont reprises sur les sommets du chanfrein existant.
    ids,A=profils(V,F,M)
    def sommet(x,y):
        i=np.linalg.norm(A.mean(1)[:,:2]-[x,y],axis=1).argmin()
        assert np.linalg.norm(A[i].mean(0)[:2]-[x,y])<.02
        return int(ids[i]),A[i]
    i,amont=sommet(51.1065,-34.305)
    j,ancien=sommet(50.2655,-35.2685)
    assert j==i+10
    o=np.array([50.762,-34.72])
    q=dalles[np.linalg.norm(dalles[:,:2]-o,axis=1)<.275]
    h=q[:,2].max()
    assert abs(h-40.052)<.001
    d=unit(np.array([49.232,-36.639])-o);n=normal(d)
    bloc=uniques(F)
    tete=(amont[1]+amont[2])/2
    debut=(ancien[0]+ancien[3])/2
    for iv in bloc(i):
        p=V[iv]
        if np.linalg.norm(p[:2]-tete[:2])>.25:continue
        cote=np.sign((p[:2]-tete[:2])@n)
        haut=np.linalg.norm(p[:2]-tete[:2])>.16
        p[:2]=o+n*cote*(.25 if haut else .206)+.003*d
        if p[2]>.6:p[2]+=h-tete[2]
    # Le fût initial conserve son emprise de fondation. Son ancien couvre-mur
    # et le haut des joues entrent dans le blocage du seul parement conservé.
    cap={k for f in F[j-4:j+1] for k in f}
    for iv in bloc(j):
        p=V[iv]
        if p[2]<.6:continue
        t=.018 if np.linalg.norm(p[:2]-debut[:2])<.25 else 1.312
        p[:2]=o+d*t+n*np.sign((p[:2]-debut[:2])@n)*(.155 if iv in cap else .133)
        p[2]-=.318
    return [*o.tolist(),round(float(h),4)]

def retour(v):
    # La seconde tête V40 longe la rive droite du nouvel escalier.
    # Conserver le talon à 0,5 m et ramener le faîte sous le blocage récent.
    a=np.array([53.663,-41.357]);d=unit(np.array([55.976,-43.829])-a)
    n=normal(d)
    sommets=v[:,2]>.6
    c=(v[sommets,:2]-a)@n
    assert 0.84<np.ptp(c)<.87 and min(v[sommets,2])>37.4
    v[sommets,:2]-=.69*np.outer(c,n)
    v[sommets,2]-=.228
    return [55.34,-43.15,37.81]

def construire(a):
    principale=a.murs(RESEAU);ret=a.murs(M78)
    V,F,M=lire(principale);R,_,_=lire(ret)
    ancien=V.copy()
    nb,r=tailler(V,F,M)
    p=bosquet(V,F,M,lire(a.obj(SUD))[0]);q=retour(R)
    n=caler_uv(principale.data,F,ancien,V)
    appliquer(principale,V);appliquer(ret,R)
    return dict(uv_recales=n,profils=nb,jardin=[p,q],fourches=r,points=[p,q]+[t['point'] for t in r])
