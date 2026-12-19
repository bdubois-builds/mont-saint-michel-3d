from relief import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
def vers(k,path,cal=False):
 dz,nz,ob,z=grid(cal);step=d['pas']
 def coords(i,j):return [i*step-123.,j*step-58.,z[j,i]]
 def pair(x,y):return round((x+123)/step),round((y+58)/step)
 ok=(nz>.65)&(dz<=.29)&(dz>=-.29)
 ok&=~np.isin(ob,[1,250,251])
 # la cour du moulin est contournée par le couronnement dallé
 if not cal: ok&=~(ob==106)
 mac=nd.binary_closing(ok,iterations=1)
 dist=nd.distance_transform_edt(mac)*step
 q=np.array(path)
 cumul=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 cible=CubicSpline(cumul,q)(np.linspace(0,cumul[-1],len(routes[k])))
 bonnes=[];ds=[];crit=[]
 for l,(x,y) in enumerate(cible):
  i,j=pair(x,y)
  v=[]
  for a in range(i-5,i+6):
   for b in range(j-5,j+6):
    if b<0 or a<0 or a>=w or b>=h or not ok[b,a]:continue
    X,Y,Z=coords(a,b)
    ecart=(X-x)**2+(Y-y)**2
    if cal :
     if abs(Z-routes[k][l,2])>.42:continue
     ecart+=.48*(Z-routes[k][l,2])**2
    cout=ecart+(.34-min(.34,dist[b,a]))**2*1.67
    if bonnes:
     old=bonnes[-1]; dd=np.linalg.norm(np.array(old[:2])-[X,Y])
     cout+=.25*(dd-cumul[-1]/len(cible))**2+6*max(abs(old[2]-Z)-.181,0)**2
    v.append((cout,a,b))
  if not v:raise ValueError((l,x,y))
  _,a,b=min(v)
  ds.append(dist[b,a])
  bonnes.append(coords(a,b))
  if ds[-1]<.2:crit.append(l)
 print(k,np.round([min(ds),max(abs(np.diff(np.array(bonnes)[:,2]))),max(np.linalg.norm(np.diff(np.array(bonnes)[:,:2],axis=0),axis=1))],3),crit)
 return np.round(bonnes,4)
g1='w41667881'
g2='w948249092'
visite={}
visite[g1]=vers(g1,[[-104.75,-48.45],[-105.65,-47.44],[-106.53,-46.34],[-107.25,-45.1],[-107.92,-44.25],[-108.85,-43.32],[-109.64,-42.75]],True)
visite[g2]=vers(g2,[[-109.65,-42.75],[-110.12,-42.48],[-110.83,-42.81],[-111.55,-42.82],[-113.4,-42.38],[-115.3,-42.66],[-117.53,-43.88],[-119.1,-45.4],[-119.97,-48.16],[-119.76,-50.42],[-118.86,-52.28],[-116.97,-54.04],[-114.41,-54.57],[-112.52,-54.22],[-111.15,-52.35],[-109.74,-51.15],[-107.37,-50.26],[-107.62,-48.68],[-108.98,-47.49],[-110.15,-46.94],[-111.35,-45.49],[-112.64,-45.32],[-112.57,-44.06],[-111.55,-42.82]])
montrer(True,visite,'corrige')
print(visite[g1].T[2])
print(visite[g1][-1],visite[g2][0],visite[g2][-1])
from collections import Counter
ee='w1279858824'
# Réunir la dernière station de la boucle à l'aller. Conserver le pied du degré.
visite[g1][0,:2]=routes[g1][0,:2]
visite[g2][-1]=visite[g2][np.argmin(np.linalg.norm(visite[g2][:16,:2]-visite[g2][-1,:2],axis=1))]
# Butée avant le couronnement de la tour Basse
for i,(k,p,v) in lire('Controle/parcours.json')['detail'].items():
 if k==ee:print('courtine',i,[r[:3]for r in v[4:9]])
deltas={};parcours=[];reseau={k:v.copy()for k,v in routes.items()};deb={};j=0
for k,v in routes.items():deb[k]=j;j+=len(v)
problemes=[]
idx=lire('Controle/parcours.json')['detail']
for i,a,b in d['sondes']:
 k,p,v=idx[str(i)]
 if k in [g1,g2,ee]:continue
 ind=i-deb[k]
 t0=next(vv for vv in v if vv[0]==0)
 if t0[1]=='sol':continue
 q=points[a:b]
 c=contacts[a:b]
 media=np.linalg.norm(q[:,:2]-xyz[i,:2],axis=1)
 postule=np.flatnonzero((abs(c[:,0])<=.27)&(c[:,1]>.65))
 if not len(postule):
  problemes.append([k,i,t0])
  continue
 j=postule[np.argmin(media[postule]+abs(c[postule,0])*.53)]
 v=q[j].astype(float)
 v[2]+=c[j,0]
 if ind==0 or ind==len(routes[k])-1:
  if media[j]>.09: print('raccord',i,k,t0[3],media[j])
 deltas[i]=[k,ind,v.round(4).tolist(),round(media[j],4)]
 reseau[k][ind]=v.round(4)
print('modifs',len(deltas),'manque',len(problemes),problemes[:5])
print('ecarts',sorted(deltas.items(),key=lambda k:-k[1][-1])[:4])

reseau.update(visite)
# Trois stations au bout de la branche sans issue sont derrière le nu du parapet.
reseau[ee]=routes[ee][:2].copy()
def contour(k,j,dec):
 for t,x,y in dec:reseau[k][t,:2]=routes[k][t,:2]+[x,y]
contour('w948635360',0,[(7,-.007,-.112),(8,-.03,-.34),(9,-.05,-.545),(10,-.0488,-.5679),(11,-.0488,-.5679),(12,-.03,-.39),(13,-.02,-.17)])
def depart(k,seq):
 for j,l in seq:
  n=np.gradient(routes[k][:,:2],axis=0)[j]
  reseau[k][j,:2]=routes[k][j,:2]+l*np.array([-n[1],n[0]])/np.linalg.norm(n)
depart('w949680064',[(8,.057),(9,.19),(10,.39),(11,.64),(12,.72),(13,.72)])
depart('w41669745',[(22,-.1),(23,-.24),(24,-.36),(25,-.36),(26,-.36),(27,-.24),(28,-.12)])
depart('w948342896',[(5,-.09),(6,-.23),(7,-.36),(8,-.36),(9,-.36),(10,-.36),(11,-.23),(12,-.1)])
# Un seul nœud à chaque raccord antérieur, même si une marche se trouve sous deux tronçons.
coord={}
for k in reseau:
 for j,p in enumerate(reseau[k]):
  cle=tuple(routes[k][j])
  if not np.array_equal(p,routes[k][j]):coord.setdefault(cle,p)
for k in reseau:
 for j in range(len(reseau[k])):
  cle=tuple(routes[k][j])
  if cle in coord:reseau[k][j]=coord[cle]
r={};probes=[]
for k,new in reseau.items():
 if np.array_equal(new,routes[k]):continue
 new[:]=new.round(4);r[k]=new.round(4).tolist()
 for j,p in enumerate(new):
  if not np.array_equal(p,routes[k][j]) or k==ee:probes.append([k,j,*p.round(4)])
src=lire('Atelier/voies-axes.json')
ecrire('Atelier/chemins.json',dict(licence=src['licence'],roles='Axes pour la visite, estimés sur les surfaces V59. Les courbes sont masquées au rendu. Elles ne remplacent ni les données géographiques ni un calcul de navigation en continu.',revisions=r,relecture=probes))
print('Sondes à rejouer',len(probes),len(r))

