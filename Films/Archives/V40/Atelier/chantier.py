"""Préparer le jeu de volumes et le journal de dépose à partir des mesures et des maillages V39."""
from verification import *


def moellons(keep,C):
    # Affecter la pierre entière par le centre de son dos, en respectant sa normale.
    blocks=np.load(root/'pare.npz')['pts'].reshape(-1,20,3).astype(float)
    front=blocks[:,10:];back=blocks[:,:10];B=back.mean(axis=1)
    U=front.mean(axis=1)-B
    U=U[:,:2]/np.linalg.norm(U[:,:2],axis=1)[:,None]
    p,j=tree.query(sh.points(B[:,:2]),predicate='dwithin',distance=.012)
    I=np.array(labels)[j]
    T=np.array(list(ends.values()))[j]
    D=T[:,1]-T[:,0];L=np.linalg.norm(D[:,:2],axis=1)
    D/=L[:,None];N=np.c_[-D[:,1],D[:,0]]
    S=B[p,:2]-T[:,0,:2]
    R=(S*D[:,:2]).sum(1)
    W=np.array([float(A[nom(i)]['largeur'])for i in labels])[j]
    delta=abs(abs((S*N).sum(1))-(W*.5-.0425-.0038))
    e=delta+.25*(1-abs((U[p]*N).sum(1)))+np.maximum(0,np.maximum(-R,R-L))
    haut=T[:,0,2]+R*D[:,2]
    ok=(e<.033)&(B[p,2]<haut-.04)
    score=np.full(len(B),np.inf);np.minimum.at(score,p[ok],e[ok])
    est=ok&(e<score[p]+.0004)
    affect=defaultdict(set)
    for n,i in zip(p[est],I[est]):affect[i].add(int(n))
    autres=set().union(*(affect[i]for i in ref if i not in keep))
    caches=set();studies=set()
    for G,P,sup,segs in C:
        idx=sorted(set().union(*(affect[i]for i in G))-autres)
        if not idx:continue
        studies.update(idx)
        if P.is_empty:caches.update(idx);continue
        # Dos sans appui ou pierres passant le dessus du nouveau mur. Les pierres
        # qui traversent le raccord sont conservées tant que leur dos reste en prise.
        a=back[idx]
        appui=sh.contains_xy(P.buffer(.002),a[:,:,0],a[:,:,1])
        for n in np.flatnonzero(appui.sum(1)<3):caches.add(idx[n])
        for i in range(0,len(idx),150):
            t=idx[i:i+150]
            Z=hauteur(G,sup,back[t,:,:2].reshape(-1,2)).reshape(-1,10)
            for h in np.flatnonzero(np.max(back[t,:,2]-Z,axis=1)>-.035):caches.add(t[h])
    print('moellons',len(studies),'déposés',len(caches))
    return sorted(caches)

def produire():
    K,J,M,C=relever()
    joints=controle(C,K)
    assert all(r['contact_xy']==1 and (r['appui']=='ressaut' or r['dz_m']<.002)for r in joints)
    hide=masques(K)
    stones=moellons(K,C)
    lots=[];ix={};stats=[]
    for n,(G,P,sup,ml) in enumerate(C):
        for i in G:ix[i]=n
        zones=sorted({r['id']for r in links for col in ('a','b') if r[col][0]=='M' and int(r[col][1:]) in G})
        zone=next((v for v in ['M12','M63','M57'] if v in zones),zones[0] if zones else 'Retour')
        meta=dict(lot=n,zone=zone,secteurs=' '.join(zones),troncons=len(G),sources=' '.join(map(str,G)),surface=round(P.area,5),appuis=len(sup),ressauts=len(ressauts(sup)))
        stats.append(meta)
        for l,(q,V,f,m) in enumerate(ml):
            lots.append((n,l,zone,V,f,m))
    print(len(K),'profils repris',len(C),'lots',len(lots),'volumes')
    sauver('lots.csv',stats)
    suivi=[]
    for r in links:
        groupes=[ix[int(r[j][1:])]for j in ('a','b') if r[j][0]=='M'and int(r[j][1:])in K]
        mode=action(r)
        if r['b'][0]=='M' and len(groupes)==2 and groupes[0]==groupes[1]:mode='réunion'
        if r['collision']=='1':assert mode=='réunion'
        suivi.append(dict(**r,reprise=mode,lots=' '.join(map(str,sorted(set(groupes))))))
    sauver('decisions.csv',suivi)
    print(Counter(r['reprise']for r in suivi))
    return sorted(K),hide,stones,lots

if __name__=='__main__':produire()
