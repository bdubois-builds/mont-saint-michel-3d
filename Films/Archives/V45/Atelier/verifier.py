"""Tests après réouverture. Les triangles sont en coordonnées monde."""
from mesurer import *
from logis import LOGIS,SCAN,CAP,RETOUR,xy,ud,sol
from collections import Counter
rep=D/'Mesures'
j=json.loads((rep/'bilan.json').read_text())
src=json.loads((rep/'construction.json').read_text())
assert src['objets']==src['anciens']+13==6695
assert src['sommets_masques'][LOGIS]==1526 and src['sommets_masques'][CAP]==168
assert j['L21-stable']['V45']['n']==133 and j['L21-stable']['V45']['abs']<.05
for label in ('cour','L42','rive','chemin'):
    assert j[label]['V45']['abs']<.075 and j[label]['V45']['abs']<j[label]['V44']['abs']
for label in ('emprise','bati','cadre','facade','contrefort','sommet','degre','L21-stable'):
    assert j[label]['surface45']['abs']<j[label]['surface44']['abs']
    assert j[label]['surface45']['p90']<j[label]['surface44']['p90']
assert j['L42']['V45']['n']==40 and j['L42']['V45']['p90']<.16
assert j['passage']['sol_max']==0 and j['passage']['vides']==0 and j['passage']['garde']>2.7
def csvl(p):return np.loadtxt(rep/p,skiprows=1,delimiter=',')
assert np.allclose(csvl('passage.csv')[:,[0,1,2,3,5]],csvl('passage-V44.csv')[:,[0,1,3,3,5]],atol=.00002,rtol=0)
a={n:(v,f,p,m)for _,n,v,f,p,m in geometrie()}
b={n:(v,f,p,m)for _,n,v,f,p,m in geometrie('apres')}
assert set(a)-set(b)=={RETOUR}
nouveaux=sorted(set(b)-set(a))
assert len(nouveaux)==13
changes={n for n in set(a)&set(b) if not all(np.array_equal(A,B)for A,B in zip(a[n],b[n]))}
print('modifiés',sorted(changes))
assert changes=={LOGIS,CAP,SCAN}
# La tour en bout de mur et les autres contreforts sont conservés.
def signatures(w,n):
    v,f,_,_=w[n];T=v[f];T=T[T[:,:,1].min(1)>=27.34]
    return sorted(t.tobytes()for t in T)
assert signatures(a,LOGIS)==signatures(b,LOGIS)
# Les nouvelles couches de maçonnerie doivent avoir une liaison à une autre pièce.
def arbre_obj(n):
    v,f,_,_=b[n]
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
objets=[LOGIS,CAP,SCAN,'Châtelet • porte, tourelles et machicoulis','V44 • 01 · Parapet ouest','V44 • 05 · Dallage et collecte des eaux','V44 • 07 · Pignon et rive est']+nouveaux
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
K,_=arbre('apres',(33,56,11,39),True)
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
np.savetxt(rep/'seuil.csv',t,fmt='%.5f',delimiter=',',comments='',header='x,y,bas44,bas45,haut44_limite5747,haut45_limite5747')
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
rapport=dict(objets_extraits=len(b),anciens_identiques=len(a)-len(changes)-1,raccords=racc,masque=RETOUR,
             objets_modifies=sorted(changes),objets_neufs=nouveaux,contacts=len(liens),triangles_identiques=doublons,
             seuil=dict(positions=len(t),vides44=int(trous.sum()),vides45=int(new.sum()),ecart_bas_hors_vides=r(ecart[0]),ecart_haut=r(ecart[1])),
             camera=trajet('camera-master.csv',[1,2,3]),v26=trajet('Trajet-V26.csv',[4,5,6]))
print(rapport['camera'],rapport['v26'])
(rep/'controle.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=2))

