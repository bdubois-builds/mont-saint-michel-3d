"""Contrôle du chemin, des autres objets et des liaisons, après relecture."""
from mesurer import *
from passage import TESTS
import hashlib
def signature(v,f,m):
    a=hashlib.sha256()
    for x in (v,f,m):a.update(x.tobytes())
    return a.hexdigest()
def donnees(nom):
    return {n:signature(v,f,m) for _,n,v,f,p,m in geometrie(nom)}
base=donnees('avant')
nouveau=donnees('apres')
assert base.keys()<=nouveau.keys()
differents=[n for n in base if base[n]!=nouveau[n]]
print(differents)
assert set(differents)==set(TESTS)
assert len(nouveau)-len(base)==10
bilan=json.load(open(D/'Mesures/bilan.json'))
assert bilan['L08']['V42']['n']==155 and bilan['L14']['V42']['n']==108
for k in ['L08','L14','cadre']:
    assert bilan[k]['V42']['vides']==0
    assert bilan[k]['V42']['abs']<.10
    assert bilan[k]['V42']['p90']<bilan[k]['V41']['p90']
assert bilan['raccords']['bas']<.01 and bilan['raccords']['haut']<.01
assert .175<bilan['volee']['min']<=bilan['volee']['max']<.177
assert bilan['trajet']['distance_min']>.50 and bilan['trajet']['sol_max']==0.
assert bilan['trajet']['libre_min']>2.8 and bilan['trajet']['images']==453
rect=(36,52,39,55)
ts=np.loadtxt(D/'Mesures/Trajet-V26.csv',delimiter=',',skiprows=1)
trajet=np.loadtxt(D/'Mesures/camera.csv',delimiter=',',skiprows=1)
vieux,h0=arbre('avant',rect)
scene,h=arbre('apres',rect)
ajout,_=arbre('apres',rect,True)
controles=[]
for j in trajet:
    i=int(j[0])-1
    x,y,z=ts[i,4:7]
    dy,dx=(ts[i+1,4:6]-ts[i-1,4:6])[::-1]
    normal=np.array([-dy,dx])/np.hypot(dx,dy)
    for k in (-.22,0,.22):
        a,b=[x,y]+normal*k
        old=h0(a,b,z)[0];sol=h(a,b,z)[0]
        if abs(old-sol)>.002: print('écart sol',i+1,old,sol)
        assert abs(old-sol)<.002
        # Un rayon vertical par côté et un dans l'axe du passage.
        sous=ajout.ray_cast((a,b,old+.04),(0,0,1))[0]
        if sous:controles.append([i+1,k,old,sous.z-old])
assert min(i[3] for i in controles)>2.38
a={'objets_avant':len(base),'objets_apres':len(nouveau),'inchanges':len(base)-len(differents),'modifies':differents,
   'rayons_sol':3*len(trajet),'sous_ajouts':len(controles),'min_zone_44cm':r(min(i[3] for i in controles))}
print(a)
(D/'Mesures/controle.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
