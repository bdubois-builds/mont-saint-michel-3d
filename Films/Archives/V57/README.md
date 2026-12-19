# Le Mont-Saint-Michel en 3D · Atlas des reprises · V57

[Survol de 9 secondes](Drone-V57.mp4) · [Carnet de 25 pages](Mont-V57.pdf) · [Vue générale](Images/Grand-Ile.jpg) · [Extrait Blender](Atlas-V57.blend)

La V57 part de [la scène V56](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/cad7372f5464c784b1f54bed5368595ace46705f/Films/Archives/V56). Elle conserve les positions de la caméra du projet. Le film de contrôle emploie trois mouvements plus courts pour comparer les silhouettes, les matériaux et leurs raccords.

## Explorer sur un ordinateur

Télécharger **Mont-V57-Atelier.zip**, le décompresser sur le SSD et ouvrir **V57/Comparer.html** dans un navigateur. La visite fonctionne hors ligne. Conserver les sous-dossiers à côté du fichier HTML.

* **Avant / après** superpose 22 paires de vues. Faire glisser la séparation ou utiliser les flèches. Les vues fixes montrent plus de détails que le survol de travail en 640 × 360.
* **Carte et coupes** conserve les 54 repères de départ. La courbe verte est la maquette révisée, la courbe interrompue représente le relevé CMN et les points sont des échos du laser.
* **Murets** donne une coupe de six mètres pour chacun des 75 groupes de crêtes proches. Deux rives peuvent encadrer une circulation. Les flèches indiquent le sens de lecture de la coupe.
* **Survol** ouvre les chapitres de la baie, de Gabriel et du chevet. Les prises utilisent Cycles, une sélection du contexte et un éclairage de contrôle. Certains arbres sont écartés pour voir les ouvrages.

## Récupérer la scène sur SSD

Dans un dossier neuf, ouvrir un terminal à la racine du dossier décompressé **V57**. Python 3.9 ou plus récent suffit pour les téléchargements. Prévoir 2 Go libres en plus de l’archive. Une connexion est nécessaire au premier téléchargement.

```sh
python3 telecharger.py
```

Ouvrir **Atlas/Scenes/Mont-V57.blend** dans Blender 4.5. Garder **Tournage/Traverse-Tournage.blend** au même emplacement relatif. Le programme reconstitue les deux fichiers, environ 1,33 Go au total, et vérifie leurs empreintes. Un fichier de même nom et de contenu différent est préservé. La commande `python3 telecharger.py --verifier` contrôle les fichiers locaux ou les blocs distants quand les fichiers sont absents.

Pour examiner seulement les nouveaux ouvrages, exécuter `python3 recuperer_extrait.py`. Le fichier **Atlas-V57.blend** rassemble 92 maillages, 50 nouvelles matières procédurales et 23 caméras. Les ouvrages conservent leur position sur le Mont, espacés les uns des autres. Les anciens bâtiments, les corrections de l’existant et le terrain restent dans la scène intégrale. Les fenêtres réutilisées, par exemple, n’apparaissent que dans le contexte complet.

## Ce qui a changé

| Secteur | Reprise | Contrôle à poursuivre |
| --- | --- | --- |
| Fanils et Gabriel | Pavillon, cour, annexe et abri. Tambour, parapet, pierres et dallage ramenés au même rayon | Le pied du mur G004 et les dégagements de l’escalier restent à voir au niveau du sol |
| Grande Rue | Prolongement de trois débords au-dessus de la chaussée | Contrôler les sous-faces depuis la rue |
| Villa Saint-Michel | Deux terrasses, retours de pierre, seuils et mobilier | Vérifier les parties basses derrière les retours. Le mobilier est une proposition |
| Degré sud | Deux couronnements, bord d’escalier et petit comble sous les arbres | Vérifier les profils des murs côté jardin |
| Abbatiale et Merveille | Toiture arrondie au bras nord, pignon du réfectoire, chapelles rayonnantes, appuis et contreforts. Raccords au toit des logis et au passage nord | Descente du cloître, jonction avec les tribunes, parement très clair à droite du dernier plan du chevet et traces de photogrammétrie |
| Logis | Neuf matériaux de la V56 rapprochés de la courtine | Le nœud « V56 • Accord avec la courtine » permet de retrouver la couleur précédente en ramenant le facteur à zéro |

## Interpréter le contrôle

Sur les 54 zones initialement signalées, 42 restent détectées. Les deux bandes du LiDAR concordent pour 25 d’entre elles. Onze zones de bâti s’améliorent. La douzième sortie du classement, G004, reste ouverte car une vue verticale confond le sommet de la tour et son pied. Aucun nouveau groupe sans correspondance n’apparaît.

Sur les mêmes 201 627 points de bâti, le 90ᵉ centile des écarts absolus passe de **1,618 à 1,458 m**. Sur 209 340 points de sol, la médiane reste à **8,2 cm**, avec 44 dépassements supplémentaires du mètre. Les terrasses et les toits en surplomb expliquent la majorité des changements de première surface. Les données employées au calage ne constituent pas une validation indépendante.

Les pixels encore issus de surfaces photographiques passent de 100 473 à 49 222 sur 17 projections. La variation mesure leur visibilité dans ces vues. Elle ne donne pas la part du Mont achevée. Les vues extérieures laissent notamment 2 645 objets géométriques hors de vue. Les intérieurs, les parties sous toiture et la continuité de tous les passages restent à vérifier.

**À reprendre d’abord** · G012, la descente du cloître, se projette 4,46 m au-dessus du niveau relevé dans la cour. Comparer les coupes et les deux paliers avant de déplacer la voûte. Viennent ensuite G013 et G014 dans le bourg oriental, puis M003 au nord-ouest où le profil de la terrasse diffère du relevé.

[Mesures sur les mêmes points](Mesures/memes-points.json) · [Confrontation des trois surfaces](Mesures/trois-releves.csv) · [Correspondance des numéros](Mesures/correspondance.csv) · [Coupes de murets](Mesures/murs.csv) · [Inventaire](Mesures/scene-apres.csv) · [Reproduire le travail](Atelier/LISEZMOI.md)

[Conditions du projet](DROITS.md) · [Sources et licences](Droits/Atlas.md) · © IGN LiDAR HD 2026, Licence Ouverte 2.0 · Drones-Center pour le Centre des monuments nationaux 2022, CC BY 4.0.
