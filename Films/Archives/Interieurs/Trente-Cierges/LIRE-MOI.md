# Notre-Dame des Trente-Cierges et son avant-salle

La scène 28 ouvre un passage depuis le vestibule oriental du promenoir. Elle rejoint le sanctuaire en passant au nord de la colonne de la petite salle. Les volumes sont une proposition de restitution, avec un mobilier contemporain inspiré des photographies.

## Explorer

- [La visite en ligne](https://bdubois-builds.github.io/mont-saint-michel-3d/visite-trente-cierges.html) ou le fichier **Parcours.html** du [dossier complet](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Trente-Cierges-Atelier.zip) permettent de parcourir les dix vues fixes, les six dessins et trois plans historiques. Les flèches changent de vue. Les planches et les images sont intégrées au HTML. Les liens vers le dépôt nécessitent Internet.
- [Visite-Trente-Cierges.blend](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Trente-Cierges/Visite-Trente-Cierges.blend) s’ouvre sans dépendance dans Blender 4.5 LTS. Lancer la lecture à l’image 1. La caméra animée dure 32 s à 24 i/s. Pour une vue fixe, choisir l’une des dix caméras dans la collection TC 09, puis Ctrl + pavé numérique 0. En vue solide, les vitrages et les éclairages ne sont pas évalués. Passer en mode rendu ou utiliser F12.
- Le [carnet](Carnet-Trente-Cierges.pdf) comporte huit pages. Le [tiré à part](Plan-et-coupes.pdf) regroupe l’implantation, les superpositions et les coupes. Imprimer sur A3 à 100 %. Les [six dessins DXF](Plans) sont exprimés en mètres.
- Le [registre](Inventaire-3D.xlsx) prolonge celui du cloître. Le raccord **PM-TC** est détaillé dans [Passages.json](Passages.json). L’entrée dans la chapelle se fait de plain-pied, l’autel est surélevé.

## Retrouver l’abbaye complète

Le master **Mont-Saint-Michel-Trente-Cierges.blend** a besoin des neuf bibliothèques du projet. Pour l’installer dans un dossier vide ou compléter une version antérieure, conserver le dossier Trente-Cierges dans sa racine de salles. Exécuter depuis cette racine avec Python 3.9 ou supérieur et environ 1 Go libre.

```sh
python3 Trente-Cierges/restaurer_visite.py --dossier .
python3 Trente-Cierges/restaurer_visite.py --dossier . --verifier
```

Ouvrir ensuite **Trente-Cierges/Mont-Saint-Michel-Trente-Cierges.blend**. Les 32 scènes incluent les variantes de travail. La scène 00 réunit les décors et ouvre le vantail vers la nouvelle salle. La scène 28 contient la branche de visite, le vestibule et les volumes propres à la chapelle. La scène 27 conserve le parcours du cloître à l’Aumônerie. Le fichier **Vestibule.blend** est le fragment intermédiaire qui sert à reconstruire la visite avec les scripts.

## État de la restitution

Les percements, l’appui central, les quatre voûtes, les deux travées et l’abside répondent aux documents de Corroyer et de Gout. Le grand doubleau porte une interprétation du décor publié par Gout. Les ébrasements du mur nord prennent un jour indirect simulé. La baie orientale est vitrée en verre clair sur un réseau de plombs. La statuaire, les icônes, le dallage et le mobilier sont des évocations en volume. Aucune date précise d’ensoleillement n’est simulée.

Le calage emploie les matrices de l’[atlas du master précédent](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html#Trente-Cierges). Il subsiste un écart particulièrement marqué à l’emplacement de la colonne et du vestibule selon les planches. Les hauteurs, l’épaisseur des murs, le plan du couloir et les niveaux sont des choix de maquette. Seul le départ du retour sud est représenté. L’ancien degré reste condamné et le deuxième soupirail mentionné par Gout reste à situer. La prise de jour sur les Chevaliers se termine sur un renvoi lumineux. Ces trois endroits ne sont pas praticables. Aucun accès inédit vers les Gros Piliers n’est affirmé.

Le [contrôle](Controle.txt) teste les 768 poses de la caméra dans les deux scènes sur les mailles avant biseau. Les [sondages](Sondages.csv) comparent les deux grilles de l’atlas. Ils indiquent la présence de géométrie, sans mesurer la justesse du plan historique. Les cotes du [tableau](Cotes.csv) sont en mètres de maquette. Le sol local est à 70,35 m dans le master. Le repère local pointe vers le chevet en X et vers la Merveille en Y.

[Sources et crédits](References.csv) · [Réutilisation](Credits-modele.md) · [Licences](Licences-modele.md) · [Reproduire les fichiers](Atelier/REPRODUIRE.md)

