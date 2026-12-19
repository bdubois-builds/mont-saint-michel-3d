"""Contrôle du fichier rouvert, des emprises et des jonctions avec la porte."""
from mesurer import *
from barbacane import MURETS, EST, OUEST, cour, ext, bord, gauche, droite, Y0, Y1, G, N
from collections import Counter
import hashlib

rep=D/'Mesures'
b=json.loads((rep/'bilan.json').read_text())
k=json.loads((rep/'construction.json').read_text())
assert k['sommets_masques'][MURETS]==16*len(EST+OUEST)==352
for zone in ['L15','est','ensemble']:
    assert b[zone]['V43']['abs']<b[zone]['V42']['abs']
    assert b[zone]['surface43']['p90']<b[zone]['surface42']['p90']
    assert b[zone]['V43']['vides']==0
for vol in ('21','22'):
    assert b['L15'][vol]['V43']['abs']<.1
assert b['L15']['V43']['n']==135 and b['L15']['V43']['p90']<.20
assert b['passage']['sol_max']==b['pied']['sol_max']==0.
assert b['passage']['garde']>2.7 and b['passage']['vides']==0
for vol in ['degre1','degre2']:
    assert .16<b[vol]['min']<=b[vol]['max']<.20 and b[vol]['jonction']<.01
# Vérifier que seules les îles désignées ont disparu, avec leurs chaperons.
def jours(nom):
    e={};blocs={}
    for i,n,V,F,p,m in geometrie(nom):
        if n.startswith('V43 •'):continue
        if n!=MURETS:
            e[n]=[hashlib.sha256(a.tobytes()).hexdigest()for a in (V,F,p,m)]
            continue
        adj=[set()for _ in V]
        for face in F:
            for j in face:adj[j].update(face)
        seen=set()
        for j in range(len(V)):
            if j in seen:continue
            local=set();q=[j]
            while q:
                a=q.pop()
                if a in local:continue
                local.add(a);q.extend(adj[a]-local)
            seen.update(local)
            W=V[sorted(local)]
            h=tuple(sorted(map(tuple,W)))
            assert h not in blocs
            blocs[h]=W.mean(0)
    return e,blocs
E,A=jours('avant');F,B=jours('apres')
assert E==F, [n for n in E if E[n]!=F.get(n)]
assert B.keys()<=A.keys()
P=[A[q] for q in A.keys()-B.keys()]
assert len(P)==44
with (rep/'emprises.csv').open('w')as f:
    q=csv.writer(f,lineterminator='\n');q.writerow(['rive','centre_x','centre_y','z_corps','z_couronnement'])
    for cote,points in [('ouest',OUEST),('est',EST)]:
        for x,y in points:
            Z=sorted(r(z)for a,b0,z in P if abs(x-a)<.005 and abs(y-b0)<.005)
            assert len(Z)==2
            q.writerow([cote,x,y,*Z])
scene,test=arbre('apres',(40,56,18,39))
ajouts,_=arbre('apres',(40,56,18,39),True)
trajet=np.loadtxt(rep/'camera-master.csv',delimiter=',',skiprows=1)
dist=np.array([ajouts.find_nearest(t[1:])[3] for t in trajet])
assert dist.min()>.5
# Tester en travers le noyau porteur des deux côtés et ses appuis sous le niveau haut.
S=[]
for y0 in np.linspace(21.83,33.48,181):
    for t in (.15,.45,.75):
        x0=cour(y0)*(1-t)+ext(y0)*t
        S.append([x0,y0,test(x0,y0)[0],test(x0,y0,55.35)[0]])
for y0 in np.linspace(30.81,33.475,96):
    for t in (.15,.45,.75):
        x0=44.30*(1-t)+bord(y0)*t
        S.append([x0,y0,test(x0,y0)[0],test(x0,y0,55.35)[0]])
S=np.array(S)
assert np.all(S[:,2]>55.26)
# Profils raccordés aux deux extrémités de la porte, hors axe de son arc.
L=[]
for u in np.r_[np.arange(44.51,47.87,.02),np.arange(51.71,52.94,.02)]:
    for v in np.arange(33.345,34.379,.005):
        L.append([float(u),float(v),test(u,v)[0]])
X=np.array(L)
print('couverture',X[X[:,2].argmin()],len(X[X[:,2]<55.25]))
assert np.min(np.array(L)[:,2])>55.25
bilan=dict(camera=k['camera'],images=len(dist),distance_min=r(dist.min()),image=int(trajet[dist.argmin(),0]),
           objets_inchanges=len(E),troncons=len(P)//2,iles_retirees=len(P),appuis=len(S),
           couverture_porte=len(L),minimum_porte=r(np.min(np.array(L)[:,2])))
print(bilan)
(rep/'controle.json').write_text(json.dumps(bilan,indent=2,ensure_ascii=False)+'\n')
