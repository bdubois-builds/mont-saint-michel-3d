# Des Gros Piliers à l’Aumônerie

La scène 24 commence sous le chœur de l’abbaye. Elle traverse Saint-Martin, rejoint la Roue et poursuit la visite par Saint-Étienne, le grand degré nord-sud, le promenoir, la salle des Chevaliers, le Cellier et l’Aumônerie. La branche qui mène à l’Aquilon reste accessible dans la scène 22 du master. Les deux parcours bifurquent au promenoir.

## Ouvrir la visite

- **Visite-des-cryptes.blend** contient le décor, les lumières, les matériaux et la caméra animée dans un fichier autonome vérifié avec Blender 4.5.17 LTS. Ouvrir la vue caméra et lancer la lecture avec la barre d’espace. Les repères de la chronologie situent les seuils. Utiliser le mode solide pour le déplacement et Cycles pour apprécier la lumière et le verre.
- **Parcours.html** contient vingt épreuves fixes des 76 secondes ajoutées. Ouvrir ce fichier téléchargé dans un navigateur. Les étapes, les points du plan, le curseur et les flèches du clavier changent la vue. Un clic sur une image l’agrandit. La coupe suit les niveaux et l’éventail indique la direction du regard.
- **Carnet-Cryptes.pdf** présente deux plans anciens, le tracé tiré des maillages, les épreuves et le profil d’altitude de l’objectif. Les légendes donnent les minutes, les secondes et l’image dans la seconde à 24 i/s.
- **Mont-Saint-Michel-Cryptes.blend** contient 28 scènes. Les scènes 00 à 03 incluent les raccords. La scène 23 conserve l’ancien départ à la Roue. Les bibliothèques sont référencées par chemins relatifs dans le projet, avec la même arborescence que celle du dossier de travail.
- **Inventaire-3D.xlsx** et **Passages.json** répertorient 20 liaisons à différents stades. Les deux mises à jour portent les identifiants GP-SM et SM-RO. Chaque ligne distingue l’état de la maquette des points à documenter.

## Images repères

| Image | Repère |
| --- | --- |
| 1 | Sous le chœur, près des piles du déambulatoire |
| 391 | Porte et passage coudé vers le transept sud |
| 638 | Les cinq marches vers la nef de Saint-Martin |
| 846 | Retour du regard sur l’abside, la baie axiale et l’autel |
| 1 021 | Porte méridionale du revers occidental |
| 1 193 | Palier haut et bifurcation vers le nord |
| 1 322 | Descente sous le berceau rampant |
| 1 521 | Approche de la porte basse de la Roue |
| 1 736 | Revers du treuil, vue de la corde |
| 1 825 | Reprise exacte du mouvement de la scène 23 |
| 6 912 | Fin dans l’Aumônerie |

## Sources et hypothèses

Le plan du niveau du promenoir après restauration de Paul Gout, tome II, et la figure 16 d’Édouard Corroyer situent le coude du chevet, le vestibule et le massif de la Roue. Le chevet de Saint-Martin est en haut sur l’extrait de Gout et à droite chez Corroyer. Les figures 54 et 244 de Gout appartiennent à l’étude des deux faces de Saint-Martin. Le registre References.csv distingue les notices, les empreintes des fichiers de référence et celles des extraits. Les plans des états médiévaux servent à lire la chronologie du site. Le grand escalier extérieur T et le passage de visite sont distincts.

Les niveaux dépendent des seuils déjà modélisés. La nef de Saint-Martin est à 71,05 m dans le repère de l’assemblage. On descend de 0,76 m depuis les Gros Piliers par cinq marches existantes. Les neuf hauteurs du revers ouest ramènent la caméra à un palier situé 1,225 m au-dessus de la nef. Le sol de la Roue est 1,14 m en dessous du sol de Saint-Martin. L’écart total de 2,365 m a été réparti sur quinze hauteurs et des girons de 30 cm. Le tracé dans le massif, les baies, les voûtes des raccords, les marches et les luminaires sont des restitutions. Un relevé des seuils et des profils de marches reste nécessaire pour les confirmer.

Le platelage, le recul de 41 cm du portillon nord côté corde et la grille coulissante en position ouverte sont des adaptations pour laisser passer la caméra derrière le treuil. La scène 23 conserve ses fermetures antérieures. Cette étude décrit la maquette et n’indique aucun accès autorisé dans le monument.

## Vérifications

La caméra suit 266,04 m en 288 secondes, à raison de 24 images par seconde. Les positions et rotations sont enregistrées image par image avec une interpolation linéaire entre les images. Trajectoire.csv est exprimé dans le repère des Chevaliers. Coupe.json emploie le repère de Saint-Martin pour le nouveau tronçon, jusqu’au premier point commun inclus.

Les contrôles des maillages après réouverture sont détaillés dans Controle-master.txt et Controle-visite.txt. Chaque position est testée au sol et au plafond sur l’axe et à 26,2 cm de part et d’autre. Le contrôle vérifie aussi les ressauts, le déplacement frontal à quatre hauteurs et la proximité dans la direction de visée. Deux secteurs se recouvrent sur une seconde à la jonction. Sur la partie ajoutée, seize directions radiales sont sondées à quatre hauteurs. Les minima mesurés sont de 29,8 cm par rapport à l’axe et de 2,04 m de hauteur libre. Ces calculs portent sur les maillages de base et des points échantillonnés. Les microreliefs des shaders et les biseaux appliqués au rendu peuvent différer.

Les 5 088 dernières poses coïncident avec les courbes de la scène 23. L’exposition et l’intensité du ciel n’ont aucun écart numérique sur ces images. Les nouveaux volumes et sources locales peuvent néanmoins modifier les rebonds de lumière près du raccord. Un seul soleil est actif. Le master a été rouvert avec ses six bibliothèques et le fichier autonome sans bibliothèque ni image externe.

## Rendu et espace disque

La scène est réglée pour Cycles, 2 560 × 1 440, PNG 16 bits, 192 échantillons maximum, échantillonnage adaptatif et flou de mouvement. Les vingt épreuves du dossier Rendus sont des JPEG débruités sans flou de mouvement, seize à 576 × 324 et sept échantillons, quatre à 1 024 × 576 et quinze échantillons. Le film complet reste à calculer et à sonoriser. Le disque de travail est presque plein. Avant le rendu de l’animation, choisir un autre volume de sortie dans les propriétés de Blender.

L’archive Cryptes-Atelier.zip réunit les scripts, les notices, les deux extraits, les vingt images et le registre de contrôle. Les fichiers Blender, le PDF et le lecteur sont distribués séparément.

## Bibliothèques du master

Conserver ces fichiers aux chemins ci-dessous depuis le dossier Cryptes.

- ../Merveille/Mont-Saint-Michel-Merveille.blend
- ../Degre-nord-sud/Mont-Saint-Michel-Galerie.blend
- ../Degre-nord-sud/Galerie-nord-sud.blend
- ../Aquilon/Mont-Saint-Michel-Aquilon.blend
- ../Aquilon/Aquilon-et-Promenoir.blend
- ../Mont-Saint-Michel-Notre-Dame.blend

Les crédits de la maquette et les licences se trouvent dans Credits-modele.md, Licences-modele.md et GPL-3.0.txt.
