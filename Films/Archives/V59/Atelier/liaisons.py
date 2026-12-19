"""Axes de visite du village, indépendants des surfaces. Les chemins sont des courbes éditables."""
from commun import *
from collections import Counter
def poser(s):
 d=lire(D/'chemins.json')
 r=lire(D/'voies-axes.json')['voies']
 C=groupe(s,'Itinéraires • contrôle')
 C.hide_render=True
 for fiche in r:
  k=fiche['id'];pts=d['revisions'].get(k,fiche['xyz'])
  nom=k+' • '+(fiche['nom']or fiche['type'])
  m=bpy.data.curves.new(nom,'CURVE')
  m.dimensions='3D'
  line=m.splines.new('POLY');line.points.add(len(pts)-1)
  for a,b in zip(pts,line.points):b.co=(*a,1.)
  ob=bpy.data.objects.new(nom,m)
  ob.hide_render=True;C.objects.link(ob)
  ob['source']=k;ob['V59']=k in d['revisions'];ob['largeur indicative']=fiche['largeur']
  ob.color=(.87,.34,.11,1)if ob['V59']else(.21,.51,.49,1)
 C.hide_viewport=True
 print('Courbes',len(C.objects),flush=True)
def verifier(s):
 d=lire(D/'chemins.json')
 dg=bpy.context.evaluated_depsgraph_get()
 Z=Vector((0,0,1))
 sondes=[]
 def voir(k,j,h):
  hit,p,n,f,o,m=s.ray_cast(dg,h+Z*1.80,-Z,distance=2.36)
  code='vide' if not hit else 'haut' if p.z-h.z>.402 else 'bas' if p.z-h.z<-.36 else 'pente' if abs(n.z)<.55 else 'sol'
  return [k,j,code,o.name if o else None,round(p.z-h.z,5) if hit else None,round(n.z,3)]
 for k,j,x,y,z in d['relecture']:sondes.append(voir(k,j,Vector((x,y,z))))
 # Rechercher un retour de parapet au milieu des segments corrigés du moulin.
 entre=[]
 for k in ('w41667881','w948249092'):
  points=list(map(Vector,d['revisions'][k]))
  for j,(a,b)in enumerate(zip(points,points[1:])):entre.append(voir(k,j+.5,(a+b)*.5))
 print('Résultat',Counter(v[2]for v in sondes),Counter(v[2]for v in entre),flush=True)
 assert not any(a[2]=='haut'for a in sondes+entre if a[0]=='w948249092')
 ecrire('Controle/liaisons.json',dict(sondes=sondes,intervalles=entre,format=['tronçon','rang','qualification','contact','écart vertical','normale Z'],bilan=Counter(v[2]for v in sondes),intermediaires=Counter(v[2]for v in entre),lignes_modifiees=len(d['revisions']),limites='Sondage vertical des seuls points modifiés, de la butée de la tour Basse et des milieux de la montée et de la boucle Gabriel. Ni la largeur piétonne, ni un accès public ne sont garantis.'))
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(P(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 verifier(s)
