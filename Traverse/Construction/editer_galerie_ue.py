"""Met à jour la galerie avec les seules prises effectivement livrées."""
from pathlib import Path as P
from PIL import Image
import json,os
os.chdir(P(__file__).resolve().parents[1])
out=P('Unreal')
noms=[
 ('Baie','Depuis le belvédère','Le parvis','Le début du trajet regarde vers la baie. Le paysage lointain est simplifié.',''),
 ('Portail','Les battants ouverts','Le parvis','La lumière de la nef se découvre entre les deux battants du portail occidental.','Portail'),
 ('Franchir','Au seuil de la nef','Le portail occidental','Le regard passe du parvis au vaisseau roman.','Franchir'),
 ('Nef','La nef romane','L’abbatiale','Les grandes arcades conduisent vers le chœur gothique.','Nef'),
 ('Sanctuaire','Le pavement du sanctuaire','Le chœur','Une vue à hauteur de visiteur du pavement, des piliers et des verrières.','Sanctuaire'),
 ('Voutes','Sous les voûtes','Le chœur','La vue verticale suit les piles jusqu’aux ogives.',''),
 ('Nervures','Les nervures','L’abbatiale','Les lignes des voûtes se rejoignent au-dessus du visiteur.',''),
 ('Retour','Retour vers le parvis','Le portail occidental','Le parcours revient à la lumière de la baie.','Retour')]
records=[]; links={}
images=[p for p in out.rglob('*') if p.is_file() and p.suffix.lower() in ('.jpg','.png') and not p.name.startswith('.')]
for key,titre,lieu,texte,blender in noms:
 p=next((p for ext in ('.jpg','.png') for p in images if p.stem==key and p.suffix.lower()==ext),None)
 if not p:continue
 a=dict(image=p.relative_to(out).as_posix(),titre=titre,lieu=lieu,texte=texte)
 with Image.open(p)as pic:pic.load();assert max(pic.size)==3840 and min(pic.size)>=2160,(p,pic.size)
 orig=next((x for x in images if x.suffix.lower()=='.png' and x.stem==key),None)
 if orig and orig!=p:a["original"]=orig.relative_to(out).as_posix()
 if blender and P("Vues",blender+'.jpg').is_file():
  a['blender']='../Vues/'+blender+'.jpg'
  links["Vues/"+blender+'.jpg']=len(records)+1
 records.append(a)
assert len(records)>=6
(out/'visuels.js').write_text('window.unreal='+json.dumps(dict(version='5.8.4',archive='MontUE.tar.gz',notice='ProjetUnreal.md',vues=records),ensure_ascii=False)+';\n')
prefix='window.traversee = '
p=P('graphie.js')
data=json.loads(p.read_text()[len(prefix):].strip().rstrip(';'))
for a in data['vues']:
 if a['image'] in links:a['unreal']=links[a['image']]
p.write_text(prefix+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(records),'rendus Unreal et',len(links),'rapprochements avec Blender.')
