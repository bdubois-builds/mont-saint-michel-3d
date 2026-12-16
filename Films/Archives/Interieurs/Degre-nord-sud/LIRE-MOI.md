# De la Roue à l’Aquilon

La galerie nord-sud relie désormais Saint-Étienne au promenoir dans le master de visite. Le trajet continue vers la salle de l’Aquilon, puis s’arrête dans l’amorce de la galerie basse.

## Pour voir le résultat

- **Parcours.html** contient 21 images de la même caméra, leur position sur le plan et leur numéro dans Blender. Ouvrir le fichier téléchargé dans un navigateur. Les flèches du clavier et le curseur passent d’un photogramme au suivant. Tous les éléments sont intégrés au fichier, sans requête réseau. Le plan affiche le nord en haut et décale la descente pour distinguer les deux étages.
- **Carnet-galerie.pdf** réunit le rapprochement photo et rendu, le tracé superposé aux volumes, la coupe développée et douze photogrammes. Sur la page 3, le nord se trouve à gauche comme sur l’extrait de Gout.
- **Galerie-nord-sud.blend** s’ouvre seul dans Blender 4.5 LTS. Dans la scène **21 • Galerie nord-sud • Vues**, les dix caméras sont réunies dans **NS • Dix cadrages**. Cette version d’étude comporte des fonds provisoires aux extrémités. Pour apprécier le verre et l’éclairage, utiliser le rendu Cycles.
- **Mont-Saint-Michel-Galerie.blend** est le master lié à 26 scènes. Choisir **22 • De la Roue à l’Aquilon • 112 s**, revenir à l’image 1, puis passer en vue caméra et lancer la lecture. Les marqueurs de la chronologie indiquent les paliers. Les scènes générales 00 à 03 contiennent la géométrie raccordée. La scène 22 est celle du parcours éclairé.
- **Rendus** contient 10 vues de l’étude à 944 × 590 et 21 photogrammes de la visite à 480 × 270. Ce sont des épreuves Cycles à 10 et 5 échantillons, respectivement. Dans Blender, le réglage final est de 192 échantillons maximum avec débruitage. La scène 22 est configurée pour 2 560 × 1 440 à 24 images/s, en séquence PNG 16 bits. La caméra est animée sur 2 688 images. Aucun film complet ni aucune bande-son n’ont été exportés pour cette étape.

## Arborescence à conserver

Le master de visite utilise **quatre bibliothèques relatives**. Les trois fichiers de l’édition antérieure restent à leur emplacement. Pour déplacer la visite, copier ensemble les cinq fichiers Blender en conservant cette organisation, ou ouvrir le master sur le poste où les liens sont résolus et employer les fonctions de gestion des bibliothèques de Blender.

```
Mont-Saint-Michel-Notre-Dame.blend
Aquilon/
    Mont-Saint-Michel-Aquilon.blend
    Aquilon-et-Promenoir.blend
Degre-nord-sud/
    Galerie-nord-sud.blend
    Mont-Saint-Michel-Galerie.blend
```

Les deux fichiers de cette édition sont distribués séparément de l’archive légère de travail. L’archive contient la documentation technique, les scripts, les crédits, les deux pièces de comparaison, les registres et les contrôles. Le PDF et le lecteur sont proposés à part. Choisir un volume disposant d’espace libre pour les sauvegardes et la sortie du rendu. Le volume de travail était presque plein lors de l’assemblage.

## Repères pour la visite

| Temps approximatif | Lieu | Mouvement |
| --- | --- | --- |
| 0 à 5 s | Roue | Sept hauteurs sous l’arc biais vers la chapelle |
| 5 à 19 s | Saint-Étienne | Traversée et remontée de deux marches au seuil nord |
| 19 à 30 s | Retour 8′ | Virage à gauche et douze marches en descente |
| 30 à 55 s | Galerie 7′ | Virage à droite, trois premières marches, repos puis montée jusqu’aux portes |
| 55 à 80 s | Promenoir | Passage par la porte sud, deux nefs et demi-tour face aux arcades |
| 80 à 107 s | Aquilon | Descente en trois volées, arrivée sous les voûtes |
| 107 à 112 s | Galerie 7 | Neuf hauteurs sous le plein cintre et arrêt au seuil bas |

Le master conserve les scènes précédentes. La **18** descend du promenoir à l’Aquilon. La **19** va du Cellier à l’Aumônerie et reste indépendante. La **20** revient de la chapelle à la Roue. La suite logique est de documenter le palier vers les Chevaliers, puis de le relier au Cellier. L’inventaire distingue les passages fonctionnels, les seuils fermés et les raccords à examiner.

## Lecture des sources et hypothèses

Le projet privilégie l’état visible dans les photographies de visite. Les planches XV et XVIII de Paul Gout, transmises avec les documents sur l’Aquilon, correspondent au niveau inférieur. La planche XVI situe le promenoir. Pour tracer le raccord, le plan après restauration au niveau du promenoir, la figure 284 de Saint-Étienne, la figure 60, les dessins de Corroyer et le plan POP AP56P00514 ont été rapprochés des vues récentes. La galerie 7′ est distincte de la galerie 7. La figure 292 montre l’Aumônerie de la Merveille. Les clichés AP07R06567 et AP43LE00224 renseignent l’escalier de l’Aquilon à l’autre extrémité du promenoir.

| Repère de maquette | Altitude approximative | Origine |
| --- | --- | --- |
| Chapelle | 68,74 m | Ancien master |
| Palier de la porte nord | 69,05 m | Deux marches du modèle |
| Point bas sous la terrasse | 67,05 m | Hypothèse de raccord |
| Promenoir | 70,35 m | Ancien master |
| Aquilon | 63,99 m | Ancien master |

L’espace intérieur du grand berceau mesure environ 29,0 × 3,07 m dans la restitution. La petite volée comporte 12 hauteurs de 16,6 cm et le grand degré 24 hauteurs d’environ 13,7 cm, réparties en 3, 4, 11 et 6. Ces chiffres permettent de joindre les sols du projet. Ils n’ont pas la précision d’un relevé du monument. La porte latérale côté Notre-Dame-sous-Terre et l’autre prolongement du petit berceau restent fermés.

Les nez des marches intègrent une usure centrale. Le granit, le mortier, la chaux altérée et les irrégularités du verre sont procéduraux. Les trois baies ont chacune un vitrage découpé à la forme de l’ouverture. Un fond de jour diffus placé en retrait remplace la vue extérieure. Les lumières d’appoint, le balisage et la variation d’exposition participent à la mise en scène. L’ensemble ne constitue pas une simulation solaire mesurée.

## Contrôles

Après réouverture dans Blender 4.5.17, les quatre bibliothèques et les caméras des 26 scènes ont été retrouvées. Le parcours de 107,16 m a été vérifié dans le master 00 et la visite 22. Les 2 688 poses proviennent des courbes de la caméra. Chaque scène a fait l’objet de 8 064 paires de sondages sol et plafond, avec des contrôles latéraux et longitudinaux complémentaires. Le minimum de hauteur libre calculé est de 2,04 m à l’image 1 372 sous les huisseries. Ces contrôles échantillonnent les maillages visibles avant modificateurs sur le trajet prévu. Ils ne couvrent pas les autres chemins ni toutes les situations de navigation.

- **Controle-master.txt** et **Controle-galerie.txt** consignent les vérifications du master et de la galerie autonome.
- **Trajectoire.csv** donne les positions optiques et les angles d’Euler XYZ en radians dans le repère local du promenoir. Pour la hauteur du modèle, ajouter 70,35 m à la colonne `z_m`.
- **Passages.json** décrit les seuils nominaux au sol et les repères de chaque raccord. **Inventaire-3D.xlsx** rassemble les 20 liaisons et les sources.
- **References.csv** recense les 30 fichiers consultés pour cette étape, leurs notices, licences, chemins et empreintes, dont 8 photos Commons, 2 plans de repérage, 7 dessins de Corroyer, 5 extraits de Gout et 8 documents POP. Plusieurs sont des vues de contexte.

## Reproduction technique

Les fichiers Blender s’ouvrent sans installation Python. Pour régénérer les scènes dans une copie du projet, utiliser Python 3.11 avec `bpy==4.5.17`, `numpy==1.26.4`, `scipy==1.17.1` et `shapely==2.1.2`. Les scripts de documentation emploient openpyxl, Pillow, ReportLab et les polices Noto Sans et Noto Serif. La vérification globale dans Atelier/verification.py emploie aussi PyMuPDF. La variable d’environnement NOTO permet de désigner leur dossier. Lancer depuis le dossier Degre-nord-sud.

```sh
python3 Atelier/construire.py Galerie-copie.blend
python3 Atelier/controle_galerie.py Galerie-copie.blend
python3 Atelier/assembler.py --module Galerie-copie.blend --sortie Mont-copie.blend
python3 Atelier/controle.py Mont-copie.blend --trajet Trajectoire-copie.csv
python3 Atelier/rendus.py Galerie-copie.blend Essais 944 10 1 2 3 4 5 6 7 8 9 10
python3 Atelier/rendus.py Mont-copie.blend Essais 480 5 22-005 22-134 22-380 22-440 22-457 22-502 22-610 22-712 22-994 22-1270 22-1338 22-1413 22-1682 22-1780 22-1840 22-1858 22-1898 22-1992 22-2273 22-2560 22-2656
```

Pour reconstruire la documentation dans une copie, utiliser les noms de la livraison pour le master, le journal et le CSV, puis placer les images dans Rendus. Exécuter `Atelier/inventaire.py`, `Atelier/carnet.py` et `Atelier/lecteur.py` avec Python. Le registre s’appuie sur les fichiers de l’édition Aquilon.

## Crédits

Projet Mont-Saint-Michel 3D, bdubois-builds. Modifications de cette édition sur la galerie, les matériaux, l’éclairage, les découpes de raccord et la caméra. Voir Credits-modele.md, Licences-modele.md et GPL-3.0.txt. Les notices de photographies et les documents d’archives conservent leurs droits propres.

- [Mont Saint-Michel – Abbaye – Escalier Nord Sud](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Escalier_Nord_Sud.jpg), AlSepPhoenix, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Sources/P035.jpg est une version réduite issue du dossier salles-diverses. Le registre indique l’empreinte du fichier de référence de la zone escalier-nord-sud.
- Paul Gout, *Le Mont-Saint-Michel*, 1910, tome II, double page numérisée 392–393, domaine public. Sources/G392.jpg est un extrait recadré et réorienté pour comparer les deux galeries.

