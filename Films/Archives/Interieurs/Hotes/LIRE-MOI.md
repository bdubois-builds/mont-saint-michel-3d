# Des Hôtes à l’Aumônerie

La scène 25 prolonge la visite par la salle des Hôtes, la volée proche des cheminées et l’entrée nord de la crypte des Gros Piliers. La caméra gagne ensuite Saint-Martin, la Roue, Saint-Étienne, le grand degré nord-sud, le promenoir des moines, les Chevaliers, le Cellier et l’Aumônerie. La branche de l’Aquilon reste disponible dans la scène 22 du master.

## Voir la restitution

- **Visite-des-Hotes.blend** est le fichier autonome. Ouvrir dans Blender 4.5 LTS, passer en vue caméra si nécessaire et lancer la lecture avec la barre d’espace. Le mode solide facilite le déplacement. Le rendu Cycles permet d’examiner la lumière et le verre. La caméra parcourt 340,15 m en 5 min 54 s à 24 i/s.
- **Parcours.html** s’ouvre localement dans un navigateur. Cinq coupes suivent les étages. Choisir un point ou parcourir les vues avec les flèches du clavier. Le bouton de comparaison permet de faire glisser la photo H031 sur le rendu du mur sud. Le diaporama fait défiler 70 vues fixes à raison d’une vue toutes les quatre secondes. Le temps sous chaque vue correspond à la caméra dans Blender.
- **Carnet-Hotes.pdf** présente le tracé, deux extraits de plans anciens, les photographies et les rendus, le profil de la visite et les limites de la restitution.
- **Mont-Saint-Michel-Hotes.blend** est le master lié. La visite 25 et la scène générale 00 intègrent les variantes. Les séquences précédentes conservent leurs propres décors et leurs trajectoires. Les sept bibliothèques sont nécessaires au master.
- **Inventaire-3D.xlsx** et **Passages.json** répertorient vingt liaisons. La visite commence par V07-08. La fiche V06-07, du réfectoire aux Hôtes, reste à vérifier avant d’étendre le début du parcours.

## Chronologie

| Temps depuis le début | Image | Repère de la scène 25 |
| --- | --- | --- |
| 0 s | 1 | Paire de lancettes du midi et banc |
| 12,58 s | 303 | Traversée de la nef vers les baies du nord |
| 26,67 s | 641 | Les trois portes et le refend |
| 33,88 s | 814 | Volée ouest |
| 39,29 s | 944 | Arrivée au palier |
| 44,46 s | 1 068 | Les doubleaux du passage |
| 47,38 s | 1 138 | Entrée nord de la crypte |
| 1 min 06 s | 1 585 | Pose 1 de la scène 24, au déambulatoire |
| 2 min 22 s | 3 409 | Pose 1 de la scène 23, de la Roue à Saint-Étienne |
| 5 min 53,96 s | 8 496 | Dernière pose dans l’Aumônerie |

## Ce que les documents permettent d’établir

Le registre References.csv décrit les extraits du plan du niveau du promenoir après restauration de Paul Gout, tome II, et de la figure 16 d’Édouard Corroyer. La notice POP AP56P00514 documente ce niveau. Les plans donnent la position des salles et des retours. Les photographies H017 et H031 de Jorge Láscar, consultables dans Sources avec leurs liens et leur licence CC BY 2.0 dans le registre, montrent les départs de marches, les trois portes ouvertes et la mince saillie entre deux d’entre elles. H004, H013 et H033 ont servi à lire les baies, les foyers et le double vaisseau.

Le master contenait déjà la montée, le palier et les deux arcs du passage. Ces objets ont été intégrés à la visite. Les joues de marche, les rampants, le refend, les supports des arcs et les assises du nouveau berceau ont été modélisés pour la scène 25. Les battants des deux grandes volées changent de côté. La troisième porte, à gauche sur H031, pivote et découvre un petit escalier. Quatre marches ont été ajoutées après les cinq premières pour suggérer le retour visible. Aucun itinéraire n’est validé au-delà de ce retour. Les profils, les détails de taille, la serrurerie et les balises relèvent de la restitution. Cette étude décrit la maquette et ne fournit pas d’itinéraire de visite sur place.

Les cotes de la maquette donnent 69,36 m pour les Hôtes et 71,81 m pour les Gros Piliers. Les quatorze hauteurs d’environ 17,4 cm montent de 2,44 m. La dalle de la crypte est environ 1 cm plus haute que le palier. La cote exacte des seuils et le nombre actuel de marches demandent un relevé sur place.

## Comparaison du mur sud

Comparaison-H031.jpg est un rendu indépendant du trajet. Le fichier Calage-H031.csv donne les points visés dans la référence de 800 × 534 pixels, leurs projections calculées et les distances entre ces points. La pose et la focale sont estimées par ajustement robuste de 18 pointés manuels, en gardant le fût de la nef à l’écart de l’axe de la porte ouest. Le calcul aboutit à une focale équivalente de 22,77 mm pour un capteur de 36 mm. La hauteur atteint la borne choisie de 1,85 m. L’écart médian atteint 17,4 pixels et le maximum 36,2 pixels à la base de la colonne. L’estimation dépend des points choisis, des dimensions de la maquette et de l’optique supposée. Elle ne mesure pas l’erreur réelle en centimètres. Le fût visible au premier plan à droite du rendu ne figure pas sur H031. Son implantation et le point de vue restent à recaler avant toute modification de la file de colonnes.

## Lumière et vérifications

Les deux verres du mur sud avaient un poids de transmission nul. Le matériau clair passe à 0,247 et l’émeraude à 0,315, avec un indice de 1,501. Ces paramètres du shader sont des choix de rendu. L’émission vue en direct est réduite pour conserver la lecture des plombs. Une part de l’éclairage reste simulée. Des sources locales éclairent les marches et le retour du palier. Un seul soleil reste actif.

Les 1 584 nouvelles images couvrent 66 s et 74,10 m jusqu’au point de reprise inclus. Les 6 912 poses suivantes sont celles de la scène 24. Les contrôles comparent position, rotation, exposition et intensité du ciel image par image. Les rebonds lumineux près de la nouvelle géométrie peuvent varier. Les 21 vues dans Rendus sont issues de la scène 25. Le lecteur ajoute 19 vues de la scène 24 et 30 de la scène 23 aux mêmes poses. Leur provenance est indiquée sous chaque image.

Controle-master.txt et Controle-visite.txt donnent les résultats après réouverture. Les maillages de base sont sondés au sol et au plafond, sur l’axe et à 26,2 cm de chaque côté. Les contrôles portent également sur les ressauts et les mouvements entre images. Sur le tronçon ajouté, seize directions à quatre hauteurs donnent une proximité minimale de 29,7 cm entre l’axe et une pile. La hauteur libre minimale est de 2,23 m sur le début ajouté et de 2,04 m dans l’ensemble. Les microreliefs de rendu et les positions intermédiaires peuvent présenter de faibles écarts. Les trois baies font l’objet d’un test local complémentaire avec les biseaux évalués. Trajectoire.csv et Coupe.json utilisent le repère des Chevaliers, dont la cote d’origine vaut 70,35 m.

## Bibliothèques du master

Conserver ces chemins à partir du dossier Hotes.

- `../Cryptes/Mont-Saint-Michel-Cryptes.blend`
- `../Merveille/Mont-Saint-Michel-Merveille.blend`
- `../Degre-nord-sud/Mont-Saint-Michel-Galerie.blend`
- `../Degre-nord-sud/Galerie-nord-sud.blend`
- `../Aquilon/Mont-Saint-Michel-Aquilon.blend`
- `../Aquilon/Aquilon-et-Promenoir.blend`
- `../Mont-Saint-Michel-Notre-Dame.blend`

## Production

La scène 25 est réglée pour Cycles en 2 560 × 1 440, PNG 16 bits, 192 échantillons maximum, échantillonnage adaptatif et flou de mouvement. Le calcul de toutes les images du film, le montage et le mixage restent à faire. Le dossier Rendus contient les épreuves de contrôle en JPEG débruitées sans flou de mouvement. Seize sont à 576 × 324 et sept échantillons, cinq à 1 024 × 576 et quinze échantillons. Avant le calcul de la séquence complète, changer le dossier de sortie vers un volume suffisamment grand. Le disque de projet dispose de très peu d’espace libre.

Le dossier Atelier contient les scripts et les instructions de reconstruction. Les fichiers de licence et de crédits de la maquette accompagnent cette édition. Les deux photographies H017 et H031 restent sous leur licence d’origine.
