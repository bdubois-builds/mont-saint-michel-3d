"""Tester le recoupement 3D des tablettes de 100 mm sur les murs de première génération."""
from murs import *
def lire(n):return list(csv.DictReader(open(n+'.csv')))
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
def check():
 A=arr([[0,0,0],[1,0,0],[1,.4,0],[0,.4,0]])
 assert abs(test(A,A+[0,.25,.02])[1]-.15)<1e-8
 assert test(A,A+[0,.5,0])[1]==test(A,A+[0,0,.101])[1]==0
 assert test(A,A+[1,0,0])[1]<1e-9
 assert abs(test(A[::-1],A)[1]-.4)<1e-8
 B=A.copy();B[[1,2],2]=.196
 assert abs(test(A,B)[1]-.2)<1e-8
check()
def analyse(phase,code):
 tab={'M'+str(int(row[0])):row[1:].reshape(4,3)for row in np.loadtxt('brut%d.txt'%phase)}
 pairs=lire('paires-'+code)
 f={s['cle']:s for s in lire('axes-'+code)}
 H=np.load('jardin.npz' if phase else 'v39.npz')['z']
 def degage(k):
    x,y,z,u,v,h=map(float,[f[k][i]for i in 'xyzuvh'])
    t=np.linspace(.1,.9,9)
    a=(1600+10*(x+(u-x)*t)).astype(int);b=(1500+10*(y+(v-y)*t)).astype(int)
    return np.mean(abs(H[b,a]*.01-(z+(h-z)*t))<.13)
 out=[]
 for p in pairs:
    a,b=p['a'],p['b']
    comparable=a in tab and b in tab
    xy,z=test(tab[a],tab[b]) if comparable else (0,0)
    p.update(projection_m2=round(xy,5) if comparable else '',collision_m2=round(z,5) if comparable else '',collision=int(z>.005) if comparable else '',expose1=r(degage(a)),expose2=r(degage(b)))
 for g in lire('zones-'+code):
    sub=[p for p in pairs if p['id']==g['id']]
    collisions=sum(p['collision']==1 for p in sub)
    mix=sum(p['collision']==''for p in sub)
    exposed=np.mean([min(p['expose1'],p['expose2'])for p in sub])
    g.update(collisions=collisions,mixte=mix,degagement=r(exposed))
    if collisions:decision='Intersection 3D'
    elif mix and g['nature']=='chevauchement':decision='Jonction à vérifier'
    elif g['nature']=='chevauchement':decision='Décalage de niveau'
    else:decision='Proximité'
    out.append(dict(**g,diagnostic=decision))
 write('contacts-'+code+'.csv',pairs)
 write('bilan-'+code+'.csv',out)
 print(code,collections.Counter(r['diagnostic']for r in out),sum(r['collisions'] for r in out),sum(r['mixte'] for r in out))
 print([(r['id'],r['collisions'],r['degagement'])for r in out if r['collisions']])
 return pairs
if __name__=='__main__':
 R,S=analyse(0,'A'),analyse(1,'M')
