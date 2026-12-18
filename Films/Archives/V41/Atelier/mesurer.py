"""Contrôles en coordonnées monde sur les maillages évalués après réouverture."""
from secteur import *
import bpy,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def arbre(nom,bounds):
    V=[];F=[];I=[];names=[]
    u,v,r,t=bounds
    for i,n,w,f,p,m in geometrie(nom):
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
def mesures():
    x,y,z,c,num,b=laser();bilan={}
    cellules=list(csv.DictReader(open(D/'Mesures/cellules.csv')))
    rect=(119,150,-46,-10)
    data={name:arbre(name,rect) for name in ['avant','apres']}
    for code in ['L01','L02','L03']:
        C={(int(np.floor(float(l['x']))),int(np.floor(float(l['y']))))for l in cellules if l['id']==code}
        idx=np.flatnonzero((num==1)&(c==6)&(x>120)&(x<146)&(y>-44)&(y< -12))
        k=np.array([i for i in idx if (int(np.floor(x[i])),int(np.floor(y[i]))) in C])
        # Lot constant pour les deux versions, toutes les premières réponses bâti de ces cellules.
        E=np.array([[h(x[i],y[i])[0]-z[i]for i in k]for tree,h in data.values()])
        def couple(sel):return {nom:stats(e[sel])for nom,e in zip(data,E)}
        bilan[code]={'ensemble':couple(np.ones(len(k),bool)),'defaut':couple((E[0]>1) if code=='L01' else (E[0]<-1))}
        for j in [21,22]:bilan[code][str(j)]=couple(b[k]==j)
        print(code,bilan[code]['ensemble'])
    k=np.flatnonzero((np.hypot(x-139,y+34)<3.3)&(num==1))
    bilan['centreBasse']={nom:stats(np.array([h(x[i],y[i])[0]-z[i]for i in k]))for nom,(tree,h)in data.items()}
    T=np.loadtxt(D/'Mesures/trajet_V41.csv',delimiter=',',skiprows=1)[484:767]
    print('centre',bilan['centreBasse'])
    for nom,(tree,h)in data.items():
        C=T[:,4:7]
        z0=np.array([h(*p)[0]for p in C])
        el=np.array([tree.find_nearest(p)[-1]for p in C])
        bilan['passage'+nom]=dict(distance=r(el.min()),image=int(T[el.argmin(),0]),sol=[r(t)for t in np.nanpercentile(C[:,2]-z0,[0,50,100])],vides=int(np.isnan(z0).sum()))
        print('passage',nom,bilan['passage'+nom])
    # Contrôle des raccords du sommet sur toute la ligne et aux coupes.
    from emprise import ligne,S,N
    from basse import crete
    h=data['apres'][1];Y=np.linspace(S-.12,N+.12,1740)
    Z=np.array([h(ligne(y),y)[0]for y in Y])
    bilan['crete']=dict(n=len(Z),min=r(Z.min()),max=r(Z.max()),saut=r(np.max(np.abs(np.diff(Z)))),defauts=int((Z<17.6).sum()))
    print('coupe',bilan['crete'])
    del data
    # Boucle, sur les mêmes échos et par famille que le contrôle PR 40.
    from tour_boucle import zone
    data={name:arbre(name,(119,149,22,51)) for name in ['avant','apres']}
    G={'parapet':('Bastion • parapet','Bastion • chape','Bastion • couvertine'),'guérite':('Guérite',),'toit du logis':('Logis • couverture',)}
    M={k:[]for k in G};M['ronde']=[]
    for a,d,g,c0,rn,nr in np.load(D/'Mesures/boucle.npy'):
        if g<17.55 or not zone(float(a),float(d),.3):continue
        r1,n=data['apres'][1](a,d)
        if g<19:
            if 17.76<g<18.22 and 17.6<r1<18.35:M['ronde'].append([data['avant'][1](a,d)[0]-g,r1-g])
            continue
        for k,sub in G.items():
            if any(s in n for s in sub):M[k].append([data['avant'][1](a,d)[0]-g,r1-g])
    for key,v in M.items():
        if len(v):
            bilan[key]={nom:stats(q)for nom,q in zip(data,np.array(v).T)}
            print(key,bilan[key])
    (D/'Mesures/mesures.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2))
if __name__=='__main__':mesures()
