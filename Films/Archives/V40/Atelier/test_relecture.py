"""Contrôle indépendant sur les maillages évalués de Mont-V40 après relecture."""
from traces import *
def arr(p):return np.array(p,float)
def aire(Q):
 if len(Q)<3:return 0.
 x,y=Q.T
 return abs(x@np.roll(y,1)-y@np.roll(x,1))*.5
def couper(P,v):
 if len(P)<3:return np.empty((0,2))
 p=[]
 for i,b in enumerate(P):
    a=P[i-1];l=v[i-1];r=v[i]
    if (l>0)!=(r>0):p.append(a+(b-a)*l/(l-r))
    if r>=0:p.append(b)
 return np.array(p).reshape(-1,2)
def clip(P,Q):
 for i,b in enumerate(Q):
    a=Q[i-1];u=b-a;N=arr([-u[1],u[0]])
    if (Q.mean(axis=0)-a)@N<0:N=-N
    P=couper(P,(P-a)@N)
 return P
def plan(P):
 return np.linalg.lstsq(np.c_[P[:,:2],np.ones(len(P))],P[:,2],rcond=None)[0]
def test(p,q):
 # Un jeu vertical de 2 mm entre les limites du test et l'épaisseur écarte les simples contacts.
 P=clip(p[:,:2],q[:,:2]);a=aire(P)
 normal=plan(p)-plan(q)
 for sign in (1,-1):
    v=.098-(P@normal[:2]+normal[2])*sign
    P=couper(P,v)
 return a,aire(P)
K={int(i)for r in table('lots.csv')for i in r['sources'].split()}
base=np.loadtxt(mes/'restants.txt')
assert len(base)+len(K)==len(ref)
assert np.max(np.abs(raw[~np.isin(raw[:,0],list(K)),1:]-base[:,1:]))<.000002
surfaces=[];groupes=[]
for i in sorted(set(ref)-K):
    surfaces.append(ref[i]);groupes.append('M'+str(i))
lots=table('lots.csv')
z=np.load(mes/'volumes.npz')
identites=json.loads((mes/'ordre.json').read_text())
for n in range(len(z.files)//3):
    v,j,f=(z[str(n)+k]for k in ['pts','ids','p'])
    for a,b,c in f:
        if b!=3 or c!=1:continue
        q=v[j[a:a+b]].astype(float)
        if np.cross(q[1]-q[0],q[2]-q[0])[2]>0:
            surfaces.append(q);groupes.append('V'+str(identites[n]))
P=[Polygon(t[:,:2]) for t in surfaces]
ind=STRtree(P)
a,b=ind.query(P,predicate='intersects')
zones=defaultdict(float)
for i,j in zip(a,b):
    if i>=j or groupes[i]==groupes[j] or j<len(base):continue
    if P[i].intersection(P[j]).area<.000001:continue
    x,h=test(surfaces[i],surfaces[j])
    zones[(groupes[i],groupes[j])]+=h
    assert h<=x+.000001
t=[dict(a=i,b=j,aire_m2=round(s,6))for (i,j),s in sorted(zones.items(),key=lambda e:-e[1]) if s>.005]
J={(int(r['lot']),int(r['voisin']))for r in table('appuis.csv')}
for r in t:
    assert r['a'].startswith('M') and r['b'].startswith('V')
    i=int(r['a'][1:]);k=int(r['b'][1:])
    if (k,i) in J:
        r['type']='about'
    else:
        candidats=[int(j) for j in lots[k]['sources'].split() if polys[i].intersects(polys[int(j)])]
        assert candidats and all(abs(vect(*ends[i])@vect(*ends[j]))<.1 for j in candidats)
        r['type']='retour transversal'
print(Counter(r['type']for r in t))
if t:sauver('contacts_about.csv',t)
print('recouvrements',len(t),'supérieurs à 0,05 m²',sum(r['aire_m2']>.05 for r in t),'max',t[:4])
print('entre volumes',len([r for r in t if r['a'].startswith('V')]))
for k,p,q in [('Perron',(66.555,63.343),(65.59,63.13)),('Galerie',(58.38,60.27),(60.18,60.27))]:
    l=LineString([p,q])
    N=ind.query(l,predicate='intersects')
    assert all(i<len(base) for i in N)
    print(k,l.length,'surfaces ajoutées',sum(i>=len(base)for i in N))
