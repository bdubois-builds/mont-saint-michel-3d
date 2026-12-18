from pathlib import Path
import numpy as np,csv,math,json
from collections import defaultdict,Counter
from itertools import combinations
root=Path(__file__).resolve().parents[1]
mes=root/'Mesures'
raw=np.loadtxt(mes/'brut1.txt')
def table(n):return list(csv.DictReader((mes/n).open()))
ref={int(row[0]):row[1:].reshape(4,3) for row in raw}
nom=lambda i:'M'+str(i)
A={r['cle']:r for r in table('axes-M.csv')}
links=table('contacts-M.csv')
zones={r['id']:r for r in table('bilan-M.csv')}
def ext(p):
 u,v=(p[0]+p[3])*.5,(p[1]+p[2])*.5
 return np.array([u,v])
def vect(a,b):
 d=b[:2]-a[:2];return d/np.linalg.norm(d)
ends={i:ext(p)for i,p in ref.items()}
def nodes(k):
 a,b=ends[k].copy()
 d=vect(a,b)*.014;a[:2]+=d;b[:2]-=d
 return a,b
def key(pt):return tuple(np.round(pt[:2],3))
ind=defaultdict(list)
for i in ref:
 for j,x in enumerate(nodes(i)):ind[key(x)].append((i,j))
def diffpts(i,j):
 a,b=nodes(i);u,v=nodes(j)
 return min(np.linalg.norm(x-y) for x in(a,b)for y in(u,v))
def components(keep):
 near=defaultdict(set)
 for p in links:
    if p['a'][0]=='M' and p['b'][0]=='M':
        i,j=int(p['a'][1:]),int(p['b'][1:])
        if i in keep and j in keep:near[i].add(j);near[j].add(i)
 for lst in ind.values():
    for (i,b),(j,v) in combinations(lst,2):
        if i in keep and j in keep and abs(ends[i][b,2]-ends[j][v,2])<.86:
            near[i].add(j);near[j].add(i)
 S=set(keep);c=[]
 while S:
    q=[S.pop()];g=[]
    while q:
        k=q.pop();g.append(k)
        for j in near[k]:
            if j in S:q.append(j);S.remove(j)
    c.append(sorted(g))
 return sorted(c,key=lambda x:(-len(x),x[0]))
def actifs():
 return {int(r[k][1:])for r in links for k in ('a','b')if r[k][0]=='M'}
if __name__=='__main__':
 print('faces',len(ref),len(ind),Counter(map(len,ind.values())))
 print('lignes',len(actifs()))
 C=components(actifs())
 print('groupes',len(C))
 for c in C[:14]:
    X=np.vstack([ends[i]for i in c])
    print(len(c),X.min(0).round(1),X.max(0).round(1),sorted(set(r['id']for r in links if r['a']in set(map(nom,c))))[:10])
 print('Spéciaux',[(p['id'],p['a'],p['b'])for p in links if p['a'][0]!='M'])
