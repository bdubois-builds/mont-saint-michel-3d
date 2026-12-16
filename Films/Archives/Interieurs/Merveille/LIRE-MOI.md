# La traversée de la Merveille

La visite commence dans la salle de la Roue, passe par Saint-Étienne et le grand degré, puis rejoint le promenoir des moines. Elle bifurque vers la salle des Chevaliers et emprunte la vis du massif nord-ouest pour rejoindre le Cellier et l’Aumônerie.

## Voir la visite

- **Visite-Merveille.blend** s’ouvre seul dans Blender 4.5 LTS. La scène 23 est active à l’image 1. En vue caméra, lancer la lecture avec la barre d’espace. Utiliser le mode solide pour le déplacement et Cycles pour la lumière et le verre. Les repères de la chronologie donnent accès aux paliers. Pour commencer directement à la nouvelle liaison, rejoindre l’image 1 882.
- **Parcours.html** embarque trente vues du même mouvement. Ouvrir le fichier téléchargé dans un navigateur. Choisir une étape, déplacer le curseur ou utiliser les flèches du clavier. Le lecteur s’ouvre dans les Chevaliers. La flèche du plan indique l’orientation de la caméra. L’altitude est celle de l’objectif dans la maquette. Les contours sont schématiques.
- **Carnet-Merveille.pdf** rapproche les deux plans après restauration et les images des passages. La dernière page donne le profil de la caméra sur les 212 secondes.
- **Mont-Saint-Michel-Merveille.blend** est le master lié. Les scènes générales 00 à 03 intègrent les ouvertures et les deux nouvelles liaisons. Les 26 scènes antérieures restent accessibles. La 22 descend à l’Aquilon et la 23 continue vers la Merveille. Le choix de la scène se fait dans le sélecteur de scènes de Blender.
- **Rendus** contient les 30 épreuves fixes de la caméra Cycles, dont quatre à 1 056 × 594 et 15 échantillons. Les autres sont à 560 × 315 et 7 échantillons. Les JPEG sont débruités et le flou de mouvement y est coupé. Les images sont intégrées dans Parcours.html. Aucun montage vidéo ni mixage sonore n’a été exporté.

L’archive Merveille-Atelier.zip rassemble les trente JPEG, les scripts, les extraits de plans, le registre et les contrôles. Les fichiers Blender, le lecteur et le carnet PDF sont fournis séparément. Le support de travail est presque plein. Pour conserver les versions successives ou calculer une séquence, choisir un volume disposant d’espace libre et changer le chemin de sortie, réglé par défaut sur le sous-dossier Rendus.

## Repères de caméra

| Temps | Secteur | Mouvement |
| --- | --- | --- |
| 0 à 19 s | Roue et Saint-Étienne | Sept marches sous l’arc biais, traversée de la chapelle et deux marches du seuil |
| 19 à 56 s | Galerie sous la terrasse | Descente dans le petit berceau, retour et remontée du grand degré |
| 56 à 78 s | Promenoir | Passage entre les colonnes vers la nef nord, le long de la trémie de l’Aquilon |
| 78 à 89 s | Vestibule oriental | À gauche devant le vantail, montée de quatre puis six hauteurs |
| 89 à 101 s | Galerie sud | Regard sur les vaisseaux, retour et descente vers les piles |
| 101 à 118 s | Chevaliers | Traversée de la salle vers la cheminée et la porte occidentale |
| 118 à 123 s | Massif d’angle | Approche de l’escalier par le couloir en biais |
| 123 à 159 s | Vis | Descente, avec un regard incliné vers les marches et le noyau |
| 159 à 165 s | Palier bas | Couloir de sortie et cinq marches du Cellier |
| 165 à 190 s | Cellier | Contournement des premières piles, traversée vers le seuil de l’Aumônerie |
| 190 à 212 s | Aumônerie | Ralentissement dans la nef, face au jour du fond |

## Comment les plans ont guidé la restitution

Les planches XV et XVIII de Paul Gout, transmises avec les travaux sur l’Aquilon, décrivent le niveau inférieur dans des états historiques. La planche XVI situe le promenoir. La figure 292 montre l’Aumônerie de la Merveille. Le parcours actuel de la maquette emprunte les décors déjà modélisés. Pour les passages, les deux plans après restauration de Gout, la figure 303, Corroyer et les vues du ministère de la Culture ont servi de points de comparaison.

1. **Galerie sud.** Le vestibule assure le changement de direction à l’est du promenoir. Les marches montent au niveau du passage en surplomb, à 1,86 m dans le modèle. Une ouverture en plein cintre rejoint la galerie existante. La répartition en deux volées, la banquette, la porte du fond et le détail du berceau sont interprétés.
2. **Vis du Cellier.** Corroyer situe l’escalier dans l’épaisseur du mur, p. 155. Les deux plans montrent les accès du massif nord-ouest. Le sol des Chevaliers se situe à 70,35 m et celui du Cellier à 61,79 m dans le projet. Cinq marches existantes absorbent 0,745 m. Les 7,815 m restants sont répartis en 45 hauteurs autour du noyau. Le sens de rotation, le diamètre de 38 cm du noyau, la forme des paliers, les trois jours, le verre, la main courante et le balisage constituent une hypothèse de travail.
3. **Cellier et Aumônerie.** Le passage de la scène 19 est repris avec ses deux tableaux ouverts. Les deux salles restent séparées par leur mur. Le trajet proposé passe par le Cellier. L’itinéraire du film et les accès historiques demandent encore une comparaison avec un relevé actuel du site. La petite ouverture de Notre-Dame-sous-Terre reste distincte de cette circulation.

Les nouveaux matériaux de granit, les joints, la variation des assises, l’usure des nez de marche, les pentures et le balisage sont construits dans Blender. Un seul soleil et un ciel sont utilisés dans la visite. L’exposition et la puissance du ciel évoluent dans le temps. Les petites baies de la vis ont des feuillures, des fers, du verre et un fond lumineux simulé. Elles ne donnent pas sur un paysage restitué. Les effets de lumière relèvent de la mise en scène.

## Contrôles et limites

Les contrôles comparent les maillages et la trajectoire de la maquette. Les résultats ne valent pas certification du monument ou de son accessibilité.

- **Controle-master.txt** et **Controle-visite.txt** consignent la réouverture, la présence des ressources, les vitesses et les contrôles de dégagement. Le parcours de 196,05 m est échantillonné à raison de 24 positions par seconde. Sur chaque passage, 15 264 paires de rayons verticaux contrôlent le sol et la couverture, au centre et à ±26,2 cm. Des sondages latéraux et entre positions successives complètent le test. La plus petite hauteur libre mesurée est de 2,04 m au droit des portes jumelles du promenoir.
- **Controle-structure.txt** reprend le test sur les transformations locales et la hiérarchie des objets, y compris hors de la couche affichée. Ce contrôle complémentaire prend en compte 7 084 668 triangles dans les volumes autour du trajet.
- **Trajectoire.csv** indique les coordonnées locales de l’objectif et les angles d’Euler XYZ en radians dans le repère des Chevaliers. Ajouter 70,35 m à la coordonnée verticale pour retrouver les altitudes de projet. Les positions arrondies à six décimales sont comparées aux courbes d’animation de la visite autonome.
- **Passages.json** décrit 20 liaisons, leurs seuils théoriques et leur état. **Inventaire-3D.xlsx** met à jour les fiches des pièces, les passages et les sources. **References.csv** contient les douze références d’étude. Les photographies de comparaison ne sont pas redistribuées.

## Bibliothèques du master

Les cinq liens sont relatifs. Conserver cette organisation pour déplacer le master. Le fichier Visite-Merveille.blend reste indépendant de cette arborescence.

~~~
Mont-Saint-Michel-Notre-Dame.blend
Aquilon/
    Aquilon-et-Promenoir.blend
    Mont-Saint-Michel-Aquilon.blend
Degre-nord-sud/
    Galerie-nord-sud.blend
    Mont-Saint-Michel-Galerie.blend
Merveille/
    Mont-Saint-Michel-Merveille.blend
~~~

## Reproduction

Le parcours est réglé dans Cycles à 2 560 × 1 440, à 24 images/s. La sortie de production est une séquence PNG 16 bits, avec un maximum de 192 échantillons adaptatifs, débruitage, cinq rebonds diffus et sept rebonds de transmission.

Les fichiers s’ouvrent directement dans Blender. Pour reconstruire le trajet depuis les sources du projet dans une copie, utiliser Python 3.11, bpy 4.5.17, NumPy 1.26.4, SciPy 1.17.1 et Shapely 2.1.2. Depuis le dossier Merveille, avec les bibliothèques en place, exécuter les commandes suivantes.

~~~sh
python3 Atelier/assembler.py --sortie Master-copie.blend
python3 Atelier/controle.py Master-copie.blend --trajet Trajet-copie.csv
python3 Atelier/controle.py Master-copie.blend --structure
python3 Atelier/extraire.py Master-copie.blend Visite-copie.blend
python3 Atelier/controle_visite.py Visite-copie.blend Trajet-copie.csv
python3 Atelier/rendus.py Visite-copie.blend Essais 1056 15 23-2032 23-2528 23-3088 23-4152
~~~

Le script compacter.py emploie zstandard pour recompresser le flux Blender par blocs indexés et comparer son empreinte décompressée. Cette étape est facultative. Les scripts de documentation s’appuient sur les noms de fichiers de la livraison. Ils utilisent les inventaires des étapes antérieures, openpyxl, Pillow, ReportLab et les polices Noto Sans et Noto Serif.

## Crédits

Projet Mont-Saint-Michel 3D, bdubois-builds. Cette édition modifie la distribution des accès, les escaliers, les matériaux et l’éclairage des raccords et la trajectoire de visite. Crédits et licences du projet dans Credits-modele.md, Licences-modele.md et GPL-3.0.txt.

Les deux extraits dans Sources et dans le carnet sont tirés de Paul Gout, *Le Mont-Saint-Michel*, tome II, 1910, doubles pages numérisées 392–393 et 388–389, domaine public. Ils sont recadrés et réorientés. Les annotations du carnet indiquent les correspondances proposées. Les notices POP renvoient au ministère de la Culture, Médiathèque du patrimoine et de la photographie.
