"""Contre-visite à hauteur de marche après sauvegarde, y compris le décor.
Intersections géométriques sur une verticale, sans rayon de capsule ni jugement PMR.
"""
from commun import *
from voies import voies,famille
from collections import Counter

def marche(s):
 actif(s)
 dg=bpy.context.evaluated_depsgraph_get()
 traces, xyz, tang, largeurs, route, longueurs = voies()
 audit=lire('Controle/voies.json')['audit']
 Z=Vector((0,0,1))
 def voir(p):
  h0=Vector(p)+Z*1.80
  hit,pt,n,face,obj,M=s.ray_cast(dg,h0,-Z,distance=2.36)
  if not hit:return ['vide',None,'—',0]
  dz=round(pt.z-p[2],4)
  # Conserver aussi le nom de la surface lorsque celle-ci obstrue le rayon.
  typ='haut' if dz>.402 else 'bas' if dz<-.36 else 'pente' if abs(n.z)<.55 else 'sol'
  return [typ,dz,obj.name,round(n.z,3)]
 V=[]
 for i,p in enumerate(xyz):
  V.append(voir(p))
  if i%2000==0:print('Probes',i,flush=True)
 V0=Counter(t[0]for t in V)
 print('Bilan',V0,flush=True)
 par=[]
 for k,v in enumerate(traces):
  ix=np.flatnonzero(route==k)
  par.append(dict(id=v['id'],nom=v['nom'],points=len(ix),bilan=dict(Counter(V[i][0]for i in ix))))
 # Évaluation latérale de la fenêtre de passage des anciens axes.
 l={}
 for i in range(len(V)):
  if V[i][0]=='sol' and i not in {r[1]for r in audit['hors_fenetre']}:continue
  normal=np.array([-tang[i][1],tang[i][0],0])
  seq=[]
  for d in [-.72,-.60,-.48,-.36,-.24,-.12,0,.12,.24,.36,.48,.60,.72]:
   if abs(d)>largeurs[i]*.49:continue
   h=xyz[i]+d*normal
   q=V[i] if not d else voir(h)
   seq.append([d,*q])
  l[i]=[traces[route[i]]['id'],xyz[i].tolist(),seq]
 print('Croisements',len(l))
 return dict(bilan=V0,troncons=par,format=['id','xyz','liste de [décalage transversal, classe, dz, objet, normale z]'],detail=l,
  methode='Premier contact de la scène Blender depuis 1,80 m, sur 2,36 m. Sol possible si la verticale rencontre une face de pente modérée de −0,36 m à +0,402 m. Les murs, la végétation et les objets en hauteur sont inclus. La largeur de passage et les collisions continues entre stations ne sont pas déduites de ce sondage.')
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(P(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 print('Relecture',s.name,len(s.objects),flush=True)
 assert not any(x.is_missing for x in bpy.data.libraries)
 ecrire('Controle/parcours.json',marche(s))
