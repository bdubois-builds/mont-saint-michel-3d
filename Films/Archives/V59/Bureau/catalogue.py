from fond import *
from PIL import Image
titres={
 'R02':'Devant la porte du Roy','R03':'Le front rouge de l’auberge','R06':'Le retour vers le Mouton Blanc',
 'R11':'La ruelle du Cimetière','R12':'Le zinc et l’ardoise','R14':'Dans le creux des toits','R17':'Le chemin des Remparts','R21':'Les fenêtres sur la cour',
 'H02':'La cuisine ouverte sur la salle','H03':'Sous les solives de la salle basse','S04':'La chapelle latérale'}
legendes={
 'R01':('toitures','Les maisons s’étagent entre la courtine et les jardins. Suivre la ligne des faîtages pour lire les changements de pente et de matériau.'),
 'R02':('mere-poulard','Les menuiseries de l’auberge bordent la cour du Boulevard. Les chaînes du pont et la grande porte donnent l’axe de la traversée.'),
 'R03':('mere-poulard','La galerie vitrée surplombe les baies du rez-de-chaussée. La trame rouge de la devanture passe derrière une chaîne du pont-levis.'),
 'R04':('grande-rue','Au droit de la poste, le pavage se resserre vers la maison qui enjambe la rue. Le passage central ouvre sur les devantures suivantes.'),
 'R05':('grande-rue','Entre les enseignes en fer, les petits bois des vitrines et les colombages, le passage le plus fréquenté dessine une bande plus claire.'),
 'R06':('facades','Les arcs de granite portent les étages en saillie. La photographie témoin montre un autre exemple de baies en arc dans le village.'),
 'R07':('escalier','Les nez de marche prennent la lumière entre les deux façades. Les parapets de pierre guident la montée vers les arbres.'),
 'R08':('venelle','Les grilles et la maçonnerie laissent peu de jour dans la ruelle. L’exposition de la caméra a été relevée pour lire les ouvertures latérales.'),
 'R10':('venelle','Sur la pente, le muret fait face aux baies basses. Les grilles et les appuis donnent la mesure du passage.'),
 'R11':('venelle','Le toit bas passe sous le regard tandis que les appuis de la façade suivent le niveau supérieur. Le muret sépare les deux plans.'),
 'R12':('toitures','Au premier plan, les joints debout du zinc contrastent avec les rangs courts de l’ardoise. À l’arrière, le clocher domine les bas-côtés.'),
 'R13':('toitures','Les mitrons en terre cuite prolongent les souches. Les lucarnes et les solins interrompent les rangs d’ardoise.'),
 'R14':('toitures','Le pan de zinc révèle les rives de deux cours étroites. Châssis et détails d’appui restent une interprétation des faces peu documentées.'),
 'R15':('saint-pierre','Le degré conduit au porche de Saint-Pierre. Le changement de scène permet de franchir le seuil et de découvrir la nef.'),
 'R16':('escalier','Du côté des jardins, le feuillage déborde du mur sur la montée. Le logis est repéré dans ce quartier à titre indicatif.'),
 'R17':('escalier','Le chemin de ronde retrouve la ligne des toits. Rives, fil d’eau et parapet permettent de situer la circulation haute.'),
 'R18':('venelle','Le mur de soutènement et la façade forment un couloir jusqu’à la baie de l’église. La lumière rasante détache le granite de la végétation.'),
 'R19':('escalier','L’escalier tourne entre les pignons. Les ressauts des marches et le changement d’altitude du chemin rythment la descente.'),
 'R20':('escalier','Une volée très courte franchit la rupture de pente au débouché de la venelle.'),
 'R21':('toitures','Dans cette cour, les jardinières accompagnent les baies. Les garde-corps forgés et les voilages varient d’une ouverture à l’autre.'),
 'R22':('saint-pierre','À l’arrière de la rue, la toiture du bourg descend vers le rempart au-delà de l’église.'),
 'R23':('grande-rue','Les fixations des enseignes, les baies et les vitrines se succèdent à l’échelle du piéton.'),
 'R24':('toitures','La lumière dessine les lignes de faîtage et les souches qui ponctuent les versants.'),
 'H01':'Devant l’âtre, les poêlons de cuivre reposent sur le billot. Les deux rangs d’ustensiles et le passe carrelé reprennent la vue de la cuisine.',
 'H02':'Le passage entre le feu, l’horloge et les tables est une hypothèse. Les documents retenus montrent la cuisine et la façade.',
 'H03':'Boiseries rouges, nappes claires et portraits encadrés composent la salle imaginée à partir des vues de l’auberge. La disposition des tables est libre.',
 'H04':'Les manches s’allongent au-dessus du feu. La brique du foyer, la suie et les cuivres sont travaillés dans des matériaux distincts.',
 'T01':'La travée du lit est calée entre les solives. Le baldaquin et le dais brodé reprennent les grands motifs des photographies du musée.',
 'T02':'L’armure, le coffre sculpté et les colonnes torses sont des objets en volume. La figurine du foyer est une interprétation.',
 'T03':'Le coffre sous la croisée et la niche latérale suivent la photographie du logis. Le vitrage diffuse le jour sur la pierre.',
 'T04':'Les deux meubles et le siège s’inscrivent dans un cabinet boisé. La communication avec la chambre reste hypothétique.',
 'S01':'La nef sous les caissons mène au retable. Deux lustres et les bancs rythment l’allée centrale. La tribune se trouve derrière le regard.',
 'S02':'Les arcades séparent le vaisseau principal du bas-côté. Les profils des arcs et le nombre de travées sont interprétés.',
 'S03':'L’état avec la croix du chœur a été retenu. Les baies de verre coloré sont reconstruites pièce par pièce. Les figures restent stylisées.',
 'S04':'La niche de pierre, les cierges et les petites statues encadrent la verrière. Les inscriptions et une partie de la statuaire restent à documenter.'}
seuils={'H':[35.845,-110.876,8.40],'S':[101.173998,10.310116,23.795],'T':[85.7,27.2,27.0]}
def vues(ids,local=True):
 refs=lire('Bureau/temoins.json');rows=[]
 for k in ids:
  f=P('Photos',k+'.jpg');meta=f.with_suffix('.json')
  if local:
   q=lire(meta)
   with Image.open(f)as im:
    assert list(im.size)==q['taille']==[3840,2160]
    im.verify()
   assert h(f)==q['sha256'] and q['id']==k
   copie(f);copie(meta,'Donnees/Prises/'+meta.name)
  else:
   if k.startswith('R'):q=next(q for q in lire('Atelier/exterieurs.json') if q['id']==k)
   else:q=lire(meta)
  q['titre']=titres.get(k,q['titre'])
  if k.startswith('R'):
   r,l=legendes[k]
   q['ev']=lire('Atelier/exposition.json')[k]
  else:r=k;l=legendes[k];q['seuil']=seuils[k[0]]
  q['legende']=l
  q['temoins']=refs[r]
  rows.append(q)
 return rows
intérieurs=[k+str(j).zfill(2)for k in 'HTS'for j in range(1,5)]
if __name__=='__main__':
 ids=P('Controle/selection.txt').read_text().split()+intérieurs
 rows=vues(ids)
 assert set(ids)=={p.stem for p in P('Photos').glob('*.jpg')}
 ecrire(out/'Donnees/Vues.json',rows)
 csv_table('Donnees/Cameras.csv',rows,'id titre lieu eye look mm shift exposition ciel soleil spp secondes sha256'.split())
