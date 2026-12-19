"""Tester les points signalés en rive de V62 entre l'axe et le bord effectif."""
from pathlib import Path
import sys,json,numpy as np,bpy
sys.path.insert(0,str(Path('Atelier').resolve()))
import reseau,laterales
p=Path('Village/Scenes/Voirie.blend')
bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
bpy.context.view_layer.update()
s=bpy.context.scene
refs={v['id']:reseau.axe(v) for v in json.load(open('Controle/reseau-apres.json'))['voies']}
lim=json.load(open('Controle/limites.json'))['limites']
A=np.array([refs[v['voie']][v['station'],0]for v in lim])
B=np.array([v['xyz']for v in lim])
H=[.20,.40,.60,.85,1.1,1.40,1.65]
Z=np.array([[0,0,z] for z in H])[None,:,:]
ha,hb=[(v[:,None,:]+Z).reshape(-1,3)for v in (A,B)]
contacts,_=laterales.collisions(s,ha,hb)
X=np.linspace(.0,1.,66)
P=A[:,None,:]+(B-A)[:,None,:]*X[None,:,None]
z,n,idx,nom=reseau.sonder(s,P.reshape(-1,3))
z=z.reshape(P.shape[:2])-A[:,2,None]
idx=idx.reshape(z.shape)
for j,v in enumerate(lim):
 d=float(np.linalg.norm(A[j]-B[j]))
 v['traversees']=[[h,round(float(t*d),4),o]for i,h in enumerate(H)for o,t in contacts.get(j*len(H)+i,[])]
 v['dessus']=[[round(float(x*d),4),round(float(y),4)if np.isfinite(y)else None,nom[k]]for x,y,k in zip(X,z[j],idx[j])]
reseau.enregistrer('berges',dict(berges=lim))
print('FIN',len(lim))
