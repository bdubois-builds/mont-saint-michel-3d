"""Tests après réouverture. Les triangles sont en coordonnées monde."""
from mesurer import *
from tourelles import *
from collections import Counter
rep=D/'Mesures'
j=json.loads((rep/'bilan.json').read_text())
src=json.loads((rep/'construction.json').read_text())
assert src['objets']==src['anciens']+12==6682
assert src['sommets_masques'][PORTE]==376
assert src['sommets_masques'][LOGIS]==6
assert j['L21-stable']['V44']['n']==133
for bande,N in [('21',66),('22',67)]:
    g=j['L21-stable'][bande]
    assert g['V44']['n']==N and g['V43']['med']==2.15 and g['V44']['abs']<.05
for zone in ('L21-stable','L21','ouest','est','toit','couronne','enveloppe','front','cadre','tous'):
    assert j[zone]['surface44']['abs']<j[zone]['surface43']['abs']
    assert j[zone]['surface44']['p90']<j[zone]['surface43']['p90']
assert j['L21-stable']['V44']['p90']<.15 and j['L21-stable']['V44']['sup1']<=1
for zone in ('L30','L33'):
    assert j[zone]['V43']==j[zone]['V44']
assert j['passage']['sol_max']==0 and j['passage']['vides']==0 and j['passage']['garde']>2.7
def csvl(p):return np.loadtxt(rep/p,skiprows=1,delimiter=',')
assert np.allclose(csvl('passage.csv')[:,[0,1,2,3,5]],csvl('passage-V43.csv')[:,[0,1,3,3,5]],atol=.00002,rtol=0)
a={n:(v,f,p,m)for _,n,v,f,p,m in geometrie()}
b={n:(v,f,p,m)for _,n,v,f,p,m in geometrie('apres')}
assert set(a)<=set(b)
nouveaux=sorted(set(b)-set(a))
assert len(nouveaux)==12
changes={n for n in a if not all(np.array_equal(A,B)for A,B in zip(a[n],b[n]))}
print('modifiés',sorted(changes))
assert changes=={PORTE,ASSISES,ETOFFES,LOGIS,*SCANS}
assert np.array_equal(a[ETOFFES][1],b[ETOFFES][1])
assert abs(a[ETOFFES][0]+DEPLACEMENT-b[ETOFFES][0]).max()<.00001
def uniques(w,n,maxi):
    v,f,_,_=w[n]
    T=v[f];T=T[T[:,:,2].max(1)<=maxi]
    return sorted(t.tobytes()for t in T)
assert uniques(a,PORTE,57.47)==uniques(b,PORTE,57.47)
for n in (*SCANS,LOGIS):assert uniques(a,n,69.2)==uniques(b,n,69.2)
# Les nouvelles couches de maçonnerie doivent avoir une liaison à une autre pièce.
def arbre_obj(n):
    v,f,_,_=b[n]
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
objets=[PORTE,ASSISES,ETOFFES,LOGIS]+nouveaux
arbres={n:arbre_obj(n)for n in objets}
liens=[];contacts=set()
for n in nouveaux:
    for q in objets:
        if q==n or (q in nouveaux and q<n):continue
        k=len(arbres[n].overlap(arbres[q]))
        if k:
            liens.append([n,q,k]);contacts.add(n);contacts.add(q)
with (rep/'contacts.csv').open('w')as f:
    C=csv.writer(f);C.writerow(['objet','voisin','paires_triangles']);C.writerows(liens)
print('sans voisin',set(nouveaux)-contacts)
assert all(n in contacts for n in nouveaux)
# Un contrôle des doublons porte sur toutes les nouvelles faces triangulées,
# quel que soit l'ordre des sommets ou la normale.
def signature(t):return tuple(sorted(tuple(p)for p in np.rint(t*10000).astype(int)))
sigs=Counter()
for n in nouveaux:
    v,f,_,_=b[n]
    sigs.update(signature(t)for t in v[f])
doublons=sum(q-1 for q in sigs.values())
print('doublons',doublons)
# Continuité du dessus de la porte et des deux nez de parement à la jonction.
A,ha=arbre('avant',(40,56,11,39))
B,hb=arbre('apres',(40,56,11,39))
K,_=arbre('apres',(40,56,11,39),True)
# La zone sous la porte est contrôlée à 1 cm, sur toute la largeur utile.
# Les deux colonnes ne font pas partie du couloir. La tranche supérieure
# du test s'arrête à la naissance de l'encorbellement.
points=[]
for t in np.linspace(-.08,.84,93):
    for u in np.linspace(-1.12,1.12,225):
        d=np.array([.9963,.086]);d/=np.linalg.norm(d)
        x,y=np.array([48.06,19.36])+u*d+t*np.array([-d[1],d[0]])
        z=ha(x,y,55.47)[0];Z=hb(x,y,55.47)[0]
        P=(x,y,55.47);h=A.ray_cast(P,(0,0,1),2)[0];H=B.ray_cast(P,(0,0,1),2)[0]
        points.append([x,y,z,Z,h.z if h else 57.47,H.z if H else 57.47])
t=np.array(points)
trous=(t[:,2]<53.20)
new=(t[:,3]<53.20)
ecart=np.max(abs(t[~trous][:,(2,4)]-t[~trous][:,(3,5)]),0)
print('porte',len(t),np.nanmin(t,axis=0),ecart,trous.sum(),new.sum())
assert np.isfinite(t).all() and not new.any() and trous.sum()>100
assert (t[:,4]==t[:,5]).all() and doublons==0
assert np.min(t[:,3]-t[:,2])>=-.0001
np.savetxt(rep/'seuil.csv',t,fmt='%.5f',delimiter=',',comments='',header='x,y,bas43,bas44,haut43_limite5747,haut44_limite5747')
def trajet(p,cols):
    P=csvl(p)[:,cols]
    return dict(images=len(P),distance_min_m=r(min(K.find_nearest(tuple(q))[3]for q in P)))
rapport=dict(objets_extraits=len(b),anciens_identiques=len(a)-len(changes),
             objets_modifies=sorted(changes),objets_neufs=nouveaux,contacts=len(liens),triangles_identiques=doublons,
             seuil=dict(positions=len(t),vides43=int(trous.sum()),vides44=int(new.sum()),ecart_bas_hors_vides=r(ecart[0]),ecart_haut=r(ecart[1])),
             camera=trajet('camera-master.csv',[1,2,3]),v26=trajet('Trajet-V26.csv',[4,5,6]))
print(rapport['camera'],rapport['v26'])
(rep/'controle.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=2))

