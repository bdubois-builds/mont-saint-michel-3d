"""Tests après réouverture. Les triangles sont en coordonnées monde."""
from mesurer import *
from cours import TESTS,NOMS,CAP,OUEST,SCAN,ABB,LOGIS,xy,ud,bord
from collections import Counter
rep=D/'Mesures'
j=json.loads((rep/'bilan.json').read_text())
src=json.loads((rep/'construction.json').read_text())
assert src['objets']==src['anciens']+len(NOMS) and src['anciens']==6695
assert all(src['sommets_masques'][v] for v in TESTS)
assert j['passage']['sol_max']==0 and j['passage']['vides']==0 and j['passage']['garde']>2.7
def csvl(p):return np.loadtxt(rep/p,skiprows=1,delimiter=',')
assert np.allclose(csvl('passage.csv')[:,[0,1,2,3,5]],csvl('passage-V44.csv')[:,[0,1,3,3,5]],atol=.00002,rtol=0)
a={n:(v,f,p,m)for _,n,v,f,p,m in geometrie()}
b={n:(v,f,p,m)for _,n,v,f,p,m in geometrie('apres')}
assert set(a)-set(b)==set()
nouveaux=sorted(set(b)-set(a))
assert len(nouveaux)==len(NOMS)
changes={n for n in set(a)&set(b) if not all(np.array_equal(A,B)for A,B in zip(a[n],b[n]))}
print('modifiés',sorted(changes))
assert changes==set(TESTS)
# Les nouvelles couches de maçonnerie doivent avoir une liaison à une autre pièce.
def arbre_obj(n):
    v,f,_,_=b[n]
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
objets=[*TESTS,"V45 • 11 · Dalles du fond de cour","Merveille • logis et contreforts à l’est",'Châtelet • porte, tourelles et machicoulis','V44 • 01 · Parapet ouest','V44 • 05 · Dallage et collecte des eaux','V44 • 07 · Pignon et rive est']+nouveaux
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
A,ha=arbre('avant',(33,56,11,39))
B,hb=arbre('apres',(33,56,11,39))
K,_=arbre('apres',(20,56,5,39),True)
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
assert np.isfinite(t).all() and not new.any() and not trous.any() and np.max(ecart)<.00001
assert (t[:,4]==t[:,5]).all() and doublons==0
assert np.min(t[:,3]-t[:,2])>=-.0001
np.savetxt(rep/'seuil.csv',t,fmt='%.5f',delimiter=',',comments='',header='x,y,bas45,bas46,haut45_limite5747,haut46_limite5747')
# Balayer les assises en continu. Les masques doivent écarter aussi les
# deux anciens contreforts et toutes les anciennes ogives.
chemin=[];rive_toit=[]
for zone,us,ds,limite in [
 ('ronde',np.arange(-2.8,5.74,.04),np.arange(-.925,-.475,.035),72.),
 ('cour',np.arange(-2.7,4.72,.04),np.arange(-4.47,-2.09,.04),63.),
 ('degre',np.arange(-2.11,4.03,.03),np.arange(-1.14,-.38,.04),67.35)]:
 for u in us:
    for d in ds:
        v=d if zone!='degre' else -5.151-.104*u+d
        x,y=xy(u,v)
        z,n=hb(x,y,limite)
        if zone=='ronde' and n in ('V44 • 08 · Couverture à deux versants','V44 • 09 · Faîtage et solins'):
            # En bout de galerie, distinguer le débord de toiture du sol sous la gouttière.
            assert u< -2.61 and z<71.7
            rive_toit.append([x,y,z,n])
            z,n=hb(x,y,71.421)
        chemin.append([zone,x,y,u,v,z,n])
with open(rep/'raccords.csv','w')as f:
    c=csv.writer(f);c.writerow(['secteur','x','y','abscisse','profondeur','z','objet']);c.writerows(chemin)
racc={'sous_rive':len(rive_toit)}
with open(rep/'rive.csv','w')as f:
    c=csv.writer(f);c.writerow(['x','y','dessus','objet']);c.writerows(rive_toit)
for zone,lo,hi in [('ronde',71.25,71.42),('cour',61.09,61.49),('degre',64.55,67.09)]:
    pts=[p for p in chemin if p[0]==zone]
    h=np.array([p[5]for p in pts])
    nb=int((~np.isfinite(h)|(h<lo)|(h>hi)).sum())
    racc[zone]=dict(points=len(h),min=r(h.min()),max=r(h.max()),hors_plage=nb)
    print(zone,racc[zone])
    assert nb==0
def trajet(p,cols):
    P=csvl(p)[:,cols]
    return dict(images=len(P),distance_min_m=r(min(K.find_nearest(tuple(q))[3]for q in P)))
rapport=dict(objets_extraits=len(b),anciens_identiques=len(a)-len(changes),raccords=racc,masques=list(TESTS),
             objets_modifies=sorted(changes),objets_neufs=nouveaux,contacts=len(liens),triangles_identiques=doublons,
             seuil=dict(positions=len(t),vides45=int(trous.sum()),vides46=int(new.sum()),ecart_bas_hors_vides=r(ecart[0]),ecart_haut=r(ecart[1])),
             camera=trajet('camera-master.csv',[1,2,3]))
print(rapport['camera'])
# Traversée à hauteur d'homme dans le virage puis jusqu'au seuil de la porte.
P=[(2.31,-6.27,66.9),(3.521,-6.372,66.971),(3.521,-8.061,66.985),(3.521,-9.397,67.701),(4.295,-9.397,67.70),(5.79,-9.342,67.705)]
traj=[]
for k,(a,e) in enumerate(zip(P,P[1:])):
    for i in range(101):
        u,d,h=np.array(a)+(np.array(e)-a)*i/101.
        for off in np.linspace(-.262,.262,9):
            x,y=xy(u+(off if k in (1,2) else 0),d+(off if k not in (1,2) else 0))
            z,n=hb(x,y,h+.45)
            q=B.ray_cast((x,y,z+.025),(0,0,1),2.10)[0]
            traj.append([k,i,off,x,y,z,q.z-z if q else 2.125,n])
with (rep/'virage.csv').open('w')as f:
    C=csv.writer(f);C.writerow(['troncon','point','ecart','x','y','z','libre_limite','objet']);C.writerows(traj)
T=np.array([a[:-1]for a in traj])
rapport['virage']=dict(positions=len(traj),min=r(T[:,5].min()),max=r(T[:,5].max()),hauteur_testee=r(T[:,6].min()),ressaut=r(np.max(abs(np.diff(T[:,5].reshape(-1,9),axis=0)))))
print(rapport['virage'])
assert np.all(np.isfinite(T)) and np.min(T[:,6])>2 and np.max(abs(np.diff(T[:,5].reshape(-1,9),axis=0)))<.21

(rep/'controle.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=2))

