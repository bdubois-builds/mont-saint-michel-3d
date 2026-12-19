"""Volumes fermés, une unique peau de faîte. Géométries en mètres, repère natif V39."""
from traces import *

def plans(G,keep):
    # Appuis de bout conservés au niveau de leur coupe d'origine.
    appuis=[]
    for i in G:
        for k,n in enumerate(nodes(i)):
            if any(j not in keep and abs(ends[j][e,2]-n[2])<.05 for j,e in ind[key(n)]):
                appuis.append((i,k))
    return appuis

def ressauts(appuis):
    bas=set()
    for (i,j),(k,l) in combinations(appuis,2):
        a,b=nodes(i)[j],nodes(k)[l]
        if abs(a[2]-b[2])>2.08*np.linalg.norm(a[:2]-b[:2]):
            bas.add((i,j) if a[2]<b[2] else (k,l))
    return bas

def hauteur(G,appuis,xy):
    appuis=[p for p in appuis if p not in ressauts(appuis)]
    # Réduire les superpositions axiales au seul profil supérieur.
    T=np.array([ends[i]for i in G])
    a=T[:,0];v=T[:,1]-a
    L=np.linalg.norm(v[:,:2],axis=1)
    D=v[:,:2]/L[:,None]
    diff=xy[:,None,:]-a[None,:,:2]
    h=np.sum(diff*D,axis=2)
    t=h.clip(0,L)
    d=np.linalg.norm(diff-t[:,:,None]*D,axis=2)
    z=a[:,2]+t*v[:,2]/L
    # Interpolation des sections transversales. Priorité aux deux extrémités raccordées.
    w=np.exp(-((d/.29)**2))
    zz=z-3.6*d.clip(.175,None)
    maxz=zz.max(axis=1)[:,None]
    w*=np.exp(((zz-maxz)*3.5).clip(-30,0))
    for i,j in appuis:
        m=G.index(i)
        r=np.abs(h[:,m]-j*L[m])
        w[:,m]+=np.exp(-(r/.085)**2-(d[:,m]/.235)**6)*250
    assert np.all(w.sum(axis=1)>0)
    return np.sum(z*w,axis=1)/w.sum(axis=1)

def densifier(p):
    return sh.set_precision(sh.segmentize(p,.24),.0001)
def cle(a):return tuple(round(x,5)for x in a)
def contours(p):
    for poly in morceaux(orient_polygons(p)):
        for arc in [poly.exterior,*poly.interiors]:
            yield [cle(x)for x in list(arc.coords)[:-1]]

def mailler(Q,G,appuis,affleure=False):
    # Pierre de taille, débord 42,5 mm sur la maçonnerie. Ne pas creuser les retours très minces.
    P=densifier(Q)
    B=densifier(Q.buffer(-.0425,join_style=2,mitre_limit=1.4).simplify(.001))
    if affleure or B.is_empty or not sh.contains_properly(P,B):B=P
    ids={};f=[];mat=[]
    def no(a,k):
        return ids.setdefault((a,k),len(ids))
    def plage(p,k,sens,m,inner=None):
        for tri in orient_polygons(sh.constrained_delaunay_triangles(p)).geoms:
            xyz=list(tri.exterior.coords)[:-1]
            ns=[no(cle(a),k if inner is None or cle(a) not in inner else 'corps') for a in xyz]
            f.append(ns[::sens]);mat.append(m)
    def flanc(p,bas,haut,m):
        for R in contours(p):
            for x,y in zip(R[-1:]+R[:-1],R):
                f.append([no(x,bas),no(y,bas),no(y,haut),no(x,haut)])
                mat.append(m)
    plage(P,'haut',1,1)
    if B is P:
        flanc(P,'socle','bord',0)
    else:
        couronne=sh.difference(P,B,grid_size=.0001)
        plage(couronne,'bord',-1,1,{x for r in contours(B) for x in r})
        flanc(B,'socle','corps',0)
    flanc(P,'bord','haut',1)
    plage(B,'socle',-1,0)
    xy=np.array([a for a,k in ids])
    z=hauteur(G,appuis,xy)
    V=np.array([(x,y,.5 if k=='socle' else z[j]-(.1 if k!='haut'else 0))for ((x,y),k),j in ids.items()])
    # Sur la ligne d'assemblage, donner à l'axe son propre sommet au niveau exact du voisin.
    points=V.tolist()
    for i,j in appuis:
        if (i,j) in ressauts(appuis):continue
        a=nodes(i)[j]
        if P.distance(Point(a[:2]))>1e-5:continue
        for k,ids3 in enumerate(f):
            if mat[k]!=1 or len(ids3)!=3:continue
            A,B,C=np.array([points[n] for n in ids3])[:,:2]
            if abs(np.linalg.det(np.array([B-A,C-A])))<1.e-9:continue
            r,t=np.linalg.solve(np.array([B-A,C-A]).T,a[:2]-A)
            if min(r,t,1-r-t)<.0005:continue
            h=len(points)
            points.append(a.tolist())
            x,y,w=ids3
            f[k]=[x,y,h];f.extend([[y,w,h],[w,x,h]]);mat.extend([1,1])
            break
    V=np.array(points)
    # Régulariser les triangles longs dans les angles rentrants. Les nœuds de raccord
    # restent fixes. Reporter ensuite l'altitude sur la rive et sur le fruit du mur.
    faces=np.array([t for t,u in zip(f,mat) if u==1 and len(t)==3])
    X=V[faces]
    N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])
    top=faces[N[:,2]>0]
    pin=np.arange(len(V))>=len(ids)
    XY=V[top,:2]
    T=np.linalg.inv(np.concatenate((XY-XY.mean(axis=1,keepdims=True),np.ones((len(top),3,1))),axis=2))[:,:2]
    for step in range(440):
        vec=np.einsum('ijk,ik->ij',T,V[top,2])
        pente=np.linalg.norm(vec,axis=1)
        I=pente>2.34
        if not np.any(I):break
        A1=top[I];L=vec[I]/pente[I,None]
        u=np.einsum('ij,ijk->ik',L,T[I])*(~pin[A1])
        corr=(2.31-pente[I])/np.maximum(.0001,(u*u).sum(1))
        poids=np.bincount(A1.ravel(),minlength=len(V))
        V[:,2]+=np.bincount(A1.ravel(),weights=(u*corr[:,None]).ravel(),minlength=len(V))/np.maximum(poids,1)
    if pente.max()>2.6:
        # Finir par moindres carrés sur le voisinage des triangles trop raides.
        for essai in range(8):
            vec=np.einsum('ijk,ik->ij',T,V[top,2])
            pente=np.linalg.norm(vec,axis=1)
            critique=pente>2.42
            if not np.any(critique):break
            L=top[critique];ix=np.unique(L)
            W=np.zeros((2*len(L),len(ix)))
            for j in range(3):
                W[np.arange(len(L))*2,np.searchsorted(ix,L[:,j])]=T[critique,0,j]
                W[np.arange(len(L))*2+1,np.searchsorted(ix,L[:,j])]=T[critique,1,j]
            R=vec[critique]*(1.99/pente[critique,None]-1.)
            move=~pin[ix]
            V[ix[move],2]+=np.linalg.lstsq(W[:,move],R.ravel(),rcond=1.e-4)[0].clip(-.12,.12)
    for (pt,role),index in ids.items():
        if role=='bord':V[index,2]=V[ids[(pt,'haut')],2]-.1
    coeur=np.array([idx for (pt,role),idx in ids.items() if role=='corps'],dtype=int)
    for i in coeur:
        a,b,c=V[top].transpose(1,0,2)
        u=b-a;v=c-a;S=V[i,:2]-a[:,:2]
        den=u[:,0]*v[:,1]-v[:,0]*u[:,1]
        r=(S[:,0]*v[:,1]-S[:,1]*v[:,0])/den
        t=(u[:,0]*S[:,1]-u[:,1]*S[:,0])/den
        h=np.maximum.reduce((-r,-t,r+t-1))
        ix=np.argmin(h);assert h[ix]<1.e-6
        V[i,2]=a[ix,2]+r[ix]*u[ix,2]+t[ix]*v[ix,2]-.1
    # Vérifier l'orientation de toutes les demi-arêtes avant Blender, talon compris.
    compte=Counter((i,j)for ns in f for i,j in zip(ns[-1:]+ns[:-1],ns))
    erreurs=[(u,v)for (u,v),n in compte.items() if n!=1 or compte[(v,u)]!=1 or u==v]
    assert not erreurs,(G[0],len(erreurs),erreurs[:2])
    return V,f,mat

def masques(keep):
    # L’ancien générateur a soudé certaines cloisons. Le tronçon 16247 commence
    # après des faces partagées appartenant au mur voisin. Contrôler le dernier chaperon.
    m=np.load(root/'mur.npz')
    p,t,V=(m[k] for k in ('p','ids','pts'));X=V[t.reshape(-1,4)]
    I=np.where((p[:,2]==2)&(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,1])[:,2]>0))[0]
    debut=dict(zip(I,np.r_[0,I[:-1]+1]))
    assert all(np.max(abs(X[i]-ref[i]))<1e-5 for i in ref)
    faces=[j for i in keep for j in range(max(i-9,debut[i]),i+1)]
    assert set(faces).intersection(ref)==keep
    return sorted(faces)

def relever():
    keep,J,M=selection()
    C=familles(keep,J);coupes=consignes(M)
    groupes=[]
    for k,G in enumerate(C):
        P=emprise(G,J,coupes)
        sup=plans(G,keep)
        segments=[]
        for q in morceaux(P):
            # Sur trois contre-fruits aigus, le débord traverse le dessous de la tablette.
            V,f,m=mailler(q,G,sup,affleure=k in (9,23,95))
            segments.append((q,V,f,m))
        groupes.append((G,P,sup,segments))
    return keep,J,M,groupes

if __name__=='__main__':
    keep,J,M,C=relever()
    print(len(keep),len(masques(keep)),len(C))
    print(sum(len(m)for G,P,sup,l in C for q,V,f,m in l),'faces')
    print('appuis',sum(len(sup)for G,P,sup,l in C))
