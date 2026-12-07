"""Générer le texte de la galerie depuis les images présentes."""
from pathlib import Path as P
import json,sys
photos={r['id']:r for r in json.loads(P('References/index.json').read_text())}
C='Le chœur et la nef'
D='Le Grand Degré'
B='La crypte des Gros Piliers'
H='La salle des Hôtes'
S='Le cloître'
A='Le parvis'
sections=[
('F05','Sous le chœur',B,'Les colonnes massives se resserrent autour du bas-chœur. La lumière vient des baies du déambulatoire et, au-dessus, d’une ouverture dans la voûte.',7),
('Gardes','Une entrée voûtée','La salle des Gardes','Le visiteur monte de la porte fortifiée vers la grande cheminée. Au-dessus de l’entrée, les arcs de pierre rejoignent la croisée d’ogives.',1),
('Belle-Chaise','Au revers de la porte',D,'Un premier regard en arrière, entre les deux murs des logis.',2),
('Mâchicoulis','Sous le pont de pierre',D,'Le granit des marches se poursuit dans les murs et la voûte du passage suspendu.',2),
('Passerelle','La galerie de bois',D,'Un pont couvert enjambe les marches entre les bâtiments de l’abbaye.',2),
('Gaultier','La porte du bas-côté','Le Saut-Gaultier','Au sommet de la montée, le trumeau partage la porte en deux passages. Ils ouvrent sur le bas-côté sud de l’église.',2),
('Maquettes','Les Monts sous verre','La salle des Maquettes','Les petites constructions sous vitrine évoquent plusieurs états du monument. Ce sont des créations pour la visite.',3),
('Sud','Retour vers la terrasse',C,'Depuis le bas-côté sud, les battants ouverts laissent entrevoir le ciel au-dessus des logis.',4),
('Portail','La façade occidentale',A,'Derrière les deux colonnes engagées, on distingue déjà le sanctuaire au bout de la nef.',4),
('Franchir','À l’entrée de la nef',A,'La lumière du jour atteint les premiers bancs à travers le portail ouvert. Du parvis, le regard porte jusqu’aux fenêtres du chevet.',4),
('Nef','Les quatre travées',C,'Les grandes arcades romanes se superposent aux tribunes et aux fenêtres hautes. Les bancs laissent libre la perspective vers le chœur.',4),
('Sanctuaire','Au bord du pavement',C,'Les carreaux émaillés, les grandes verrières et les nervures dessinent trois rythmes différents autour du sanctuaire.',4),
('Retour','Par la même porte',C,'Le parvis et la baie apparaissent dans l’ouverture occidentale.',4),
('Descente','Dix marches vers le jardin',S,'Un escalier relie les deux portes de la maquette. Son dessin est une interprétation des plans et des niveaux extérieurs.',5),
('Voute','En remontant vers l’église',S,'Les appliques éclairent les nervures et les nez des marches. Au fond, on retrouve la pierre plus claire de l’église.',5),
('Merveille','Le jardin entre les colonnes',S,'À la sortie du passage voûté, les colonnettes de la galerie se découpent sur le gazon.',5),
('F01','Le double vaisseau',H,'Sous le réfectoire, une file de colonnes sépare les deux vaisseaux. Regardez la lumière des fenêtres traverser le dallage.',6),
('F02','Les deux cheminées',H,'Les grands foyers de pierre occupent le mur du fond.',6),
('F03','Les portes de la salle',H,'Toutes les embrasures n’ouvrent pas au même niveau. Des marches relient la salle aux différents passages.',6),
('F04','Le feuillage d’un chapiteau',H,'Les crochets sculptés se détachent à la naissance des ogives.',6),
('F06','Les marques du pavement',B,'Un carré de carreaux émaillés s’inscrit dans le granit, entre les bases moulurées des piliers.',7),
('F07','L’oculus',B,'Une petite ouverture grillagée relie la voûte de la crypte au sanctuaire situé au-dessus.',7),
('F08','Le déambulatoire',B,'Le parcours contourne les piliers sous de petites voûtes d’ogives.',8),
('F09','Le globe étoilé',B,'Dans une chapelle, la silhouette de la Vierge se détache sur la pierre. Son emplacement et les détails du manteau sont interprétés.',8),
]
vues=[]
for key,name,lieu,note,sp in sections:
 file='Vues/'+key+'.jpg'
 if 'partiel' in sys.argv and not P(file).exists():continue
 assert P(file).exists(),file
 i={'image':file,'titre':name,'lieu':lieu,'texte':note,'panorama':sp}
 comp=photos.get(key) or (photos.get('Nef') if key=='Franchir' else None)
 if comp:
  i.update(photo=comp['photo'],credit=comp['credit']+' · '+comp['licence'],source=comp['url'])
  assert P(i['photo']).is_file()
 vues.append(i)
projet=dict(scene='Traverse.blend',vues=vues)
if P('Essai.mp4').is_file():
 projet.update(film='Essai.mp4',filmTitre='De la baie au chœur',filmTexte='Un aller-retour de 86 secondes à hauteur de visiteur, sans coupe. La caméra et l’exposition sont animées dans Blender.')
P('graphie.js').write_text('window.traversee = '+json.dumps(projet,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(vues),'vues et',len(photos),'photographies')
