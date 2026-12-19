"""Audit des axes du Mont. Les candidats signalés sont à arbitrer par comparaison visuelle."""
import numpy as np,csv,json,math,collections,re
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
import scipy.sparse as sp
D=Path(__file__).parent/'Sources'

def write(path,rows,keys=None):
 with open(path,'w',newline='')as f:
    w=csv.DictWriter(f,fieldnames=keys or list(rows[0]))
    w.writeheader();w.writerows(rows)
def arr(a):return np.array(a,float)
def r(x):return round(float(x),4)
def ajoute(n,code,a,b,w):
    assert code not in ids
    ids.add(code);axes.append(dict(cle=code,ouvrage=n,x=r(a[0]),y=r(a[1]),z=r(a[2]),u=r(b[0]),v=r(b[1]),h=r(b[2]),largeur=r(w)))
def ligne(n,code,p,rot=0):
    p=np.roll(p,-rot,0)
    a=(p[0]+p[3])/2;b=(p[1]+p[2])/2
    ajoute(n,code,a,b,np.linalg.norm(p[0,:2]-p[3,:2]))
def extract(phase):
 noms=json.load(open('controle.json'))['noms']
 q=np.load('dessus.npz')['q']
 global axes,ids
 ids=set();axes=[]
 for row in np.loadtxt('brut%d.txt'%phase):
    ligne('Murets, terrasses et garde-corps','M'+str(int(row[0])),row[1:].reshape(4,3))
 # Tracés d’exécution des parements sculptés.
 for j,(n,points) in enumerate(json.load(open(D/'Axes.json')).items()):
    w=[.285,.285,.285,.712,.285,.713,.61,.606,.325,.39][j]
    n="V29 • Parement • "+n.split(' • ')[-1]
    assert n in noms
    for k,(a,b) in enumerate(zip(points,points[1:])):
        ajoute(n,'P%d-%d'%(j+1,k),a,b,w+(.06 if j in (0,1,2,4,8)else .104))
 for j,row in enumerate(csv.DictReader(open(D/'Profils.csv'))):
    n=row['mur'];h=row['dessus']
    assert any(name.startswith('V33 • ') and name.endswith(' • '+n)for name in noms),n
    ajoute('V33 • '+n,'T%d'%(j+1),[row['x'],row['y'],h],[row['u'],row['v'],h],float(row['epaisseur'])+.099)
 # Faces des couvre-murs. Les sous-couches restent exclues.
 for i in np.unique(q[:,0]):
    n=noms[int(i)];rot=0
    if n.startswith('V25 • Couvre-murs') and n.endswith('arêtes'):pass
    elif n.startswith('V26 • Jardin') and n.endswith('arêtes') and any(x in n for x in ('mur de soutènement','premier épaulement','parement sous la promenade')):pass
    elif n.startswith('V24 • 02   Chaperons'):rot=1
    elif n.startswith('Parapets de la terrasse'):pass
    elif phase and n=='Sud • Chaperons à coupe commune':rot=1
    elif n=='Courtines et mâchicoulis':pass
    else:continue
    for v in q[q[:,0]==i]:
        p=v[2:].reshape(4,3)
        if n=='Courtines et mâchicoulis' and not (.34<np.linalg.norm((p[3]-p[0])[:2])<.75 and np.linalg.norm((p[1]-p[0])[:2])>.56):continue
        ligne(n,'F%d-%d'%(i,v[1]),p,rot)
 return axes
def vec(A,B):return np.sum(A*B,axis=1)
def paires(U,V,portee=.9):
 # Diviser le domaine de recherche par longueur puis comparer les projections longitudinales.
 L=np.linalg.norm(V-U,axis=1);assert min(L)>.001
 c=(U+V)*.5
 tree=cKDTree(c)
 a,b=tree.query_pairs(L.max()+portee,output_type='ndarray').T
 keep=vec(c[a]-c[b],c[a]-c[b])<((L[a]+L[b])*.5+portee)**2
 a,b=a[keep],b[keep]
 direction=(V-U)/L[:,None]
 dot=vec(direction[a],direction[b])
 a,b=a[abs(dot)>.978],b[abs(dot)>.978]
 dot=vec(direction[a],direction[b])
 d=direction[a]+direction[b]*np.sign(dot[:,None])
 d/=np.linalg.norm(d,axis=1)[:,None]
 t=vec(c[b]-c[a],d)
 i=vec(V[a]-U[a],d)*.5;j=vec(V[b]-U[b],d)*.5
 l=np.maximum(-i,t-abs(j));h=np.minimum(i,t+abs(j));m=(l+h)*.5
 u=(m/i+1)*.5;v=((m-t)/j+1)*.5
 A=U[a]+(V[a]-U[a])*u[:,None];B=U[b]+(V[b]-U[b])*v[:,None]
 distance=np.linalg.norm(A-B,axis=1)
 return a,b,A,B,distance,h-l,u,v,dot,L
def groupes(XY,rayon):
    edges=cKDTree(XY).query_pairs(rayon,output_type='ndarray')
    a,b=edges.T
    g=sp.coo_matrix((np.ones(len(a)),(a,b)),shape=(len(XY),)*2)
    return connected_components(g,directed=False)
def trier(axes,phase):
    x,y,z,u,v,h,w=arr([[o[k]for k in 'x y z u v h largeur'.split()]for o in axes]).T
    U=np.c_[x,y];V=np.c_[u,v]
    a,b,A,B,d,l,fa,fb,dot,L=paires(U,V)
    ma=z[a]+(h[a]-z[a])*fa;mb=z[b]+(h[b]-z[b])*fb
    dz=abs(ma-mb);jeu=d-(w[a]+w[b])*.5
    sel=(l>.25)&(l>.35*np.minimum(L[a],L[b]))&(jeu<.38)&(dz<.82)
    # Deux segments consécutifs n'ont que 28 mm de recouvrement.
    # Garder les extrémités confondues si les portées se superposent sur la longueur.
    sel|=(d<.08)&(l>.68*np.minimum(L[a],L[b]))&(abs(dot)>.997)
    rows=[]
    for k in np.flatnonzero(sel):
        p=axes[a[k]];q=axes[b[k]]
        if p['ouvrage']==q['ouvrage'] and not p['cle'].startswith('M'):continue
        xx,yy=.5*(A[k]+B[k])
        rows.append(dict(a=p['cle'],b=q['cle'],x=r(xx),y=r(yy),z1=r(ma[k]),z2=r(mb[k]),dz=r(dz[k]),distance=r(d[k]),jeu=r(jeu[k]),longueur=r(l[k]),angle=r(np.degrees(np.arccos(min(1,abs(dot[k]))))),ouvrage1=p['ouvrage'],ouvrage2=q['ouvrage']))
    return rows
def synth(rows,prefix):
    groupesloc=[]
    for type_,lst in [('chevauchement',[r for r in rows if r['jeu']<-.025]),('rapprochement',[r for r in rows if r['jeu']>=-.025])]:
        if not lst:continue
        n,labels=groupes(arr([[r[k]for k in ('x','y','z1')]for r in lst]),2.25)
        for a in range(n):
            part=[p for p,b in zip(lst,labels)if b==a]
            length=r(sum(q['longueur']for q in part))
            median=lambda key:r(np.median([q[key]for q in part]))
            X=median('x');Y=median('y')
            t=min(part,key=lambda q:(q['x']-X)**2+(q['y']-Y)**2)
            groupesloc.append((dict(nature=type_,paires=len(part),x=t['x'],y=t['y'],z=t['z1'],cumul_m=length,jeu_median=median('jeu'),dz_median=median('dz'),distance_mediane=median('distance'),cle1=t['a'],cle2=t['b'],ouvrage1=t['ouvrage1'],ouvrage2=t['ouvrage2']),part))
    groupesloc.sort(key=lambda g:(g[0]['nature'],-g[0]['cumul_m']))
    out=[];pairs=[]
    for j,(g,part) in enumerate(groupesloc,1):
        id=prefix+'%02d'%j
        out.append(dict(id=id,**g))
        for p in part:pairs.append(dict(id=id,**p))
    write('zones-'+prefix+'.csv',out);write('paires-'+prefix+'.csv',pairs)
    print(prefix,collections.Counter(o['nature'] for o in out),len(pairs))
    for g in out[:12]:print(*[g[k] for k in ('id','paires','x','y','cumul_m','jeu_median','dz_median','cle1','cle2')])
    return pairs
if __name__=='__main__':
 sets=[]
 for phase,prefix in [(0,'A'),(1,'M')]:
    axes=extract(phase)
    print('segments',len(axes),collections.Counter(r['cle'][0]for r in axes))
    write('axes-'+prefix+'.csv',axes)
    pairs=synth(trier(axes,phase),prefix)
    sets.append({(r['a'],r['b'])for r in pairs})
 print('retraits',len(sets[0]-sets[1]),'nouveaux',len(sets[1]-sets[0]))
