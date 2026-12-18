"""Sélection des maçonneries, des passages protégés et des limites de chaque reprise."""
from prepare import *
from shapely import Polygon, LineString, STRtree, Point, union_all, orient_polygons, get_parts
import shapely as sh

def sauver(file,items):
    with (mes/file).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=items[0])
        w.writeheader();w.writerows(items)

def axes(k):
    p=A[k]
    a,b,c,d,e,f,w=map(float,[p[i] for i in 'xyzuvh']+[p['largeur']])
    return np.array([[a,b,c],[d,e,f]]),w

def ruban(k):
    a,w=axes(k);return LineString(a[:,:2]).buffer(w*.5,cap_style='flat')
polys={i:Polygon(p[:,:2])for i,p in ref.items()}
labels=list(ref)
tree=STRtree(list(polys.values()))
def voisins(poly,d):
    return [labels[k]for k in tree.query(poly,predicate='dwithin',distance=d)]
def parallele(a,b):
    u,v=vect(*a),vect(*b)
    d=u+v*np.sign(u@v);d/=np.linalg.norm(d)
    z,t=sorted(a[:,:2]@d);x,y=sorted(b[:,:2]@d)
    L=max(z,x);R=min(t,y)
    if R<=L:return 0,None,None,None
    def recoupe(p):
        x,y=p[:,:2]@d
        return p[0]+((np.array([L,R])-x)/(y-x))[:,None]*(p[1]-p[0])
    p,q=recoupe(a),recoupe(b)
    return R-L,p,q,abs(u@v)

def joindre(i,j):
    a,b=ends[i],ends[j]
    l,p,q,d=parallele(a,b)
    if l<.12 or d<.946:return
    return sh.MultiPoint(np.vstack([p,q])[:,:2]).convex_hull

# Aucune jonction par traversée d'un palier. Le contact est évalué à l'altitude de la tablette.
def action(r):
    jeu,dz,dis=map(float,[r['jeu'],r['dz'],r['distance']])
    if r['a'][0]!='M':return 'palier'
    if r['b'][0]=='F' and dz>.4:return 'soutènement étagé'
    if r['b'][0]!='M':
        return 'raccord' if jeu<0 or r['id']=='M135' else 'rives séparées'
    if r['collision']=='1' or dis<.08 or jeu<0 or (jeu<.16 and dz<.4) or (jeu<.225 and dz<.24):return 'réunion'
    return 'rives séparées'

def selection():
    joins=set();mixtes=defaultdict(set)
    for r in links:
        act=action(r)
        if act=='réunion':
            joins.add(tuple(sorted(int(r[k][1:])for k in ('a','b'))))
        if act=='raccord':
            mixtes[int(r['a'][1:])].add(r['b'])
    # Reprendre les petits intervalles non détectés par le seuil longitudinal du diagnostic
    # et les coudes en bout de file, jusqu'au changement de niveau ou d'orientation.
    for i in ref:
        for j in voisins(polys[i],.16):
            if j<=i or (i,j) in joins:continue
            a,b=ends[i],ends[j];u,v=vect(*a),vect(*b)
            if abs(u@v)<.946:continue
            l,p,q,d=parallele(a,b)
            if l<.128:continue
            dist=np.linalg.norm((p-q)[:,:2].mean(0))
            gap=dist-(float(A[nom(i)]['largeur'])+float(A[nom(j)]['largeur']))/2
            dz=abs((p-q)[:,2].mean())
            if (gap<.16 and dz<.395) or (gap<0 and dz<.83) or dist<.07:
                joins.add((i,j))
    keep=set(mixtes).union(i for p in joins for i in p)
    # Un seul tronçon intermédiaire entre deux coupes, jamais une ouverture.
    for i in set(ref)-keep:
        adj=[[j for j,t in ind[key(n)] if j in keep and abs(ends[j][t,2]-n[2])<.1]for n in nodes(i)]
        if all(adj) and any(polys[i].distance(polys[j])<.3 and j not in adj[0]+adj[1] for j in voisins(polys[i],.3) if j in keep):
            keep.add(i)
    # Rentrer les angles à coupe franche dans le même solide quand les deux dessus se croisent.
    for tour in range(10):
        avant=len(keep)
        for i in sorted(keep):
            for j in voisins(polys[i],0):
                if j in keep:continue
                z=polys[i].intersection(polys[j])
                if z.area>.024 and abs(projection(i,z.centroid)-projection(j,z.centroid))<.16:
                    keep.add(j)
        if avant==len(keep):break
    # Grande Rue, dernier retour du quai supérieur avant la rupture du soutènement.
    keep.add(30217)
    return keep,sorted(joins),mixtes

def familles(keep,joins):
    parent={i:i for i in keep}
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def fusion(i,j):
        x,y=sorted((root(i),root(j)));parent[y]=x
    for i,j in joins:fusion(i,j)
    for i in keep:
        for j in voisins(polys[i],.001):
            if j>=i or j not in keep:continue
            p=polys[i].intersection(polys[j]).centroid
            if p.is_empty: continue
            if abs(projection(i,p)-projection(j,p))<.82:fusion(i,j)
    groups=defaultdict(list)
    for i in sorted(keep):groups[root(i)].append(i)
    return sorted(groups.values(),key=lambda G:(min([{'M12':0,'M63':1,'M57':2}.get(r['id'],3)for r in links if r['a'][0]=='M' and int(r['a'][1:]) in G]+[4]),min(G)))
def projection(i,p):
    a,b=ends[i];d=b-a
    return a[2]+d[2]*np.clip((np.array(p.coords[0])-a[:2])@d[:2]/(d[:2]@d[:2]),0,1)

def consignes(mixtes):
    # Les profils V24, V26, V29 et V33 sont prioritaires, ainsi que leurs petits joints.
    # Prolonger le plan de coupe uniquement sur le même ouvrage déjà identifié.
    coupe={}
    for i,K in mixtes.items():
        famille={A[k]['ouvrage']for k in K}
        candidat=[ruban(k) for k in A if A[k]['ouvrage'] in famille and ruban(k).distance(polys[i])<.42]
        coupe[i]=union_all(candidat).buffer(.008,join_style='mitre').buffer(-.008,join_style='mitre')
    return coupe

def nettoie(p):
    return sh.set_precision(p,.0002).simplify(.002)
def morceaux(P):
    return [p for p in get_parts(P)if p.geom_type=='Polygon' and p.area>.0001]
def emprise(G,joins,coupe):
    s=set(G)
    ponts=[joindre(i,j) for i,j in joins if i in s]
    P=union_all([polys[i] for i in G]+ponts)
    # Les vides très étroits sur un retour sont bouchés, les cours ouvertes sont préservées.
    P=P.buffer(.052,join_style=2,mitre_limit=1.5).buffer(-.052,join_style=2,mitre_limit=1.5)
    P=union_all([Polygon(q.exterior,[k for k in q.interiors if Polygon(k).area>.32 or Polygon(k).buffer(-.205).area>.002])for q in morceaux(P)])
    # Retailler au droit de l'appareil conservé. Le perron garde son ouverture complète.
    C=union_all([coupe[i]for i in G if i in coupe])
    if not C.is_empty:
        P=P.difference(C)
        P=union_all([q for q in morceaux(P) if q.buffer(-.041).area>.001])
    return nettoie(P)

if __name__=='__main__':
    keep,joins,mixtes=selection();cs=familles(keep,joins);coupe=consignes(mixtes)
    print(Counter(action(r) for r in links),len(keep),len(joins),len(cs),len(mixtes))
    print('max',sorted(map(len,cs))[-10:])
    for k,G in enumerate(cs):
        P=emprise(G,joins,coupe)
        if k<7 or any(i in mixtes for i in G) or P.is_empty:
            print(k,len(G),G[:2],len(morceaux(P)),[round(i,2)for i in P.bounds],round(P.area,2))
