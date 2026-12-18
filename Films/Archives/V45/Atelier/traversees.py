"""Contrôle transversal des anciens volumes de logis et des deux parements."""
from mesurer import *
from logis import pt,xy,ud,LOGIS,RETOUR,CAP
from collections import Counter
from math import sqrt
rep=D/'Mesures'
def arbres(phase):
    obs={}
    for i,n,v,f,p,m in geometrie(phase):
        if n in (LOGIS,RETOUR) or n.startswith(('V45 • 02','V45 • 03')):
            obs[n]=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    return obs
A=arbres('avant');B=arbres('apres')
assert RETOUR not in B
def compte(obj,u,z):
    start=pt(u,1.95,z)
    e=Vector(pt(u,-2.5,z))-Vector(start)
    r=obj.ray_cast(start,e.normalized(),e.length)
    return r[0] is not None
# Extrémités exclues au droit des deux tours, maillage régulier de 5 cm.
l=[]
core=next(n for n in B if '02 ·' in n)
for u in np.arange(-.283,5.411,.05):
    for h in np.arange(53.689,71.227,.05):
        k=sum(int(compte(o,u,h))for o in A.values())
        q=int(compte(B[LOGIS],u,h))
        r=int(compte(B[core],u,h))
        l.append([u,h,k,q,r])
P=np.array(l)
print(len(P),P[:,2:].sum(0))
np.savetxt(rep/'traversees.csv',P,fmt=('%.3f','%.3f','%d','%d','%d'),header='u,z,anciens_objets_touches44,ancien_logis_touche45,nouveau_mur_touche45',comments='',delimiter=',')
# Contrôler la façade dans la direction de sa normale en plus du plus proche triangle.
from logis import D as normale
V=Vector(normale)
rapport={}
G,_=arbre('avant',(35,48,14,32))
H,_=arbre('apres',(35,48,14,32))
T=[]
for j in csv.DictReader(open(rep/'residus.csv')):
    if j['zone']!='facade':continue
    x,y,z=[float(j[p])for p in ('x','y','laser')];u,d=ud(x,y)
    L=[]
    for g in (G,H):
        hit=g.ray_cast(pt(u,1.95,z),-V,4.45)
        L.append((1.95-hit[3])-d if hit[0] is not None else np.nan)
    T.append([x,y,z,int(j['bande']),u,d,*L])
P2=np.array(T)
np.savetxt(rep/'normales.csv',P2,fmt='%.5f',header='x,y,z,bande,u,d,decalage44,decalage45',comments='',delimiter=',')
for label,k in [('tous',P2[:,3]>0),('21',P2[:,3]==21),('22',P2[:,3]==22)]:
    rapport[label]={'V44':stats(P2[k,-2]),'V45':stats(P2[k,-1])}
rapport['lignes']=len(P)
rapport['ancien_touche44']=int((P[:,2]>0).sum())
rapport['ancien_touche45']=int(P[:,3].sum())
rapport['nouveau_touche45']=int(P[:,4].sum())
print(rapport)
(rep/'traversees.json').write_text(json.dumps(rapport,indent=1))

# Distinguer les contacts avec la tour conservée d'un fragment de l'ancien mur.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_,_,v,f,_,_=next(item for item in geometrie('apres')if item[1]==LOGIS)
edges=np.vstack([f[:,[0,1]],f[:,[1,2]]])
_,labels=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v))),directed=False)
tour=set()
for u,z,k,q,t in P:
    if q:
        ray=B[LOGIS].ray_cast(pt(u,1.95,z),-V,4.45)
        tour.add(labels[f[ray[2],0]])
assert len(tour)==1 and P[:,4].min()==1
T=v[labels==tour.pop()]
assert np.allclose(T.min(0),[37.76,25.60,39.],atol=.01) and np.allclose(T.max(0),[43.86,31.70,75.46],atol=.01)
assert rapport['tous']['V45']['abs']<.08
rapport['tour']=dict(sommets=len(T),contacts=int(P[:,3].sum()),autres=0)
print(rapport['tour'])
(rep/'traversees.json').write_text(json.dumps(rapport,indent=1))
