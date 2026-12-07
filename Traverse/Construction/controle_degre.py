"""Compare chaque écho LiDAR sur le parcours extérieur à l'altitude du modèle.
En ligne de commande, fournir le chemin du fichier COPC LAZ d'origine IGN HD."""
import degre_nav as D
import numpy as np
import laspy,sys
label_data={D.H:[],D.J:[]}
f=laspy.open(sys.argv[1])
for k in f.chunk_iterator(700_000):
 x,y,z=k.x-367760.,k.y-6846810.,np.asarray(k.z)
 x,y=D.local(x,y)
 keep=(x>0)&(x<63)&(y<-9)&(y>-26)&(z>=63.1)&(z<=80.6)
 for X,Y,Z in zip(x[keep],y[keep],z[keep]):
  p=float(X),float(Y)
  for a,b,l,h,label in D.grid.get(D.key(*p),[]):
   if label not in label_data or not D.inside(p,a,b):continue
   if any(D.block(p,u,v,t+.25) for u,v,t in D.walls):break
   label_data[label].append(Z-D.height(p,a,b,l,h))
   break
for label,dz in label_data.items():
 z=np.abs(dz)
 print(label,'Échos en emprise',len(z),'entre 63,1 et 80,6 m NGF')
 print('Échos à plus de 1 m du sol modélisé',sum(z>1.))
 z=z[z<=1.]
 print('Échos retenus',len(z),'écart absolu médian',round(np.median(z),3),'m, 90e centile',round(np.quantile(z,.90),3),'m')
