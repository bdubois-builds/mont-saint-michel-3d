# Mont-Saint-Michel 3D · Le jardin haut et la cour du degré

[Ouvrir le carnet de huit pages](Mont-V46.pdf) · [Vue du Châtelet](Images/Matiere-Liaison.jpg) · [Degré](Images/Matiere-Degre.jpg) · [Puits](Images/Matiere-Margelle.jpg) · [Huit carrés](Images/Matiere-Jardin.jpg) · [Palier](Images/Matiere-Palier.jpg)

## Examiner le modèle

* **[Jardin-et-degre.blend](Jardin-et-degre.blend)** est l'extrait de travail de 54,8 Mo. Il contient les 22 objets V46 (224 503 faces avant triangulation), les 13 objets V45 qui les supportent, trois caméras, les matériaux et leurs textures. Il s’ouvre indépendamment dans Blender 4.5. Les autres ailes du Mont se trouvent dans la scène complète.
* **[Mont-V46-Atelier.zip](Mont-V46-Atelier.zip)** rassemble l’extrait, les cinq rendus, les deux témoins V45, le carnet, les scripts, les mesures et les crédits. Après extraction, ouvrir **Comparer.html** dans un navigateur pour faire glisser le séparateur avant/après. **Coupes.html** permet de parcourir 800 coupes et de distinguer les deux bandes du LiDAR.
* **Le Mont complet** est conservé en blocs contrôlés avec la bibliothèque de tournage V19. Dans le dossier V46 extrait du ZIP, lancer `python3 telecharger.py` avec Python 3.9 ou plus récent, puis `python3 telecharger.py --verifier`. Garder ensemble `Cours/Scenes/Mont-V46.blend` et `Tournage/Traverse-Tournage.blend` sous le même répertoire racine. Prévoir 2 Go libres. Le ZIP ne contient ni le master ni sa bibliothèque volumineuse.

## Ce qui a été repris

Le jardin en terrasse derrière les créneaux possède un soutènement à trois contreforts, une arase en granit, une margelle ouverte, un portique à quatre montants avec poulie et une clôture. Huit carrés de plantation, des allées en grave et un arbre composent le jardin. Le logis du fond reçoit des baies, des ardoises, une corniche et une tourelle. Une photographie communiquée en cours de réalisation a guidé la forme du puits et le port des végétaux. Elle reste hors du dépôt.

En bas, les marches et le revers du logis V45 restent en place. Deux masques locaux déposent le tronçon de garde qui fermait le virage et les anciens pans du toit. Les quatre marches du retour conduisent vers la porte de la courette. Trois autres masques réversibles dégagent le relevé antérieur. La jardinière, la toiture en ardoises avec sa descente et le pignon sont modélisés.

Le master est dérivé de la [V45 de la PR 46](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/46), commit `be56631437248bc7ed70410f88a1cefafdd434e9`, SHA-256 de la scène `b93493222087d3b2bb97d490c65b6cf366578c40d9476a6173585926ed339470`. Les 2 304 positions de la caméra sont contrôlées après réouverture. Les rendus Cycles de contrôle utilisent une extraction des bâtiments du secteur et un ciel de travail. L’éclairage de la scène principale est conservé.

## Comparaison géométrique

Les mêmes premiers retours, toutes classes, sont comparés à la surface triangulée la plus proche dans les deux versions. Les colonnes de distances sont en centimètres. Les zones se recouvrent, donc leurs effectifs ne s’additionnent pas. Le rectangle élargi inclut des bâtiments voisins.

| Emprise | Retours | Médiane V45 | Médiane V46 | P90 V45 | P90 V46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ensemble des deux emprises | 2 113 | 14,1 | 3,4 | 34,4 | 21,7 |
| Jardin haut | 1 637 | 14,4 | 3,6 | 37,1 | 22,4 |
| Soutènement | 228 | 13,4 | 6,4 | 24,7 | 15,6 |
| Courette | 172 | 17,4 | 3,7 | 25,4 | 15,6 |
| Appentis | 304 | 10,4 | 2,6 | 23,2 | 17,9 |
| Volée du degré | 212 | 3,1 | 2,9 | 10,7 | 10,6 |
| Rectangle élargi | 7 780 | 10,6 | 5,7 | 26,3 | 23,2 |

La médiane absolue en hauteur sur les deux emprises passe de 39,1 à 28,0 cm. Son P90 passe de 464,9 à 481,5 cm. Sur les parois et sous l’arbre, un rayon vertical peut atteindre une autre surface. Les écarts de hauteur des retours isolés restent à examiner. Les points de calage servent aussi aux mesures, en particulier pour la couronne de l’arbre. Ces mesures ne garantissent aucune précision historique ou absolue.

Sur chaque cadrage de la demande, une grille de 600 × 360 rayons est testée contre les objets visibles du volume de contrôle. Après reprise, aucune sonde ne touche de vide, de terrain, de socle ou de fragment brut. 56 025 rayons atteignent les nouvelles pièces sur la vue du Châtelet et 80 559 sur la vue du degré. Le reste de chaque image correspond au bâti conservé. Ce constat vaut pour les deux vues échantillonnées.

Les 4 545 positions du virage donnent un ressaut maximal de 17,8 cm pour une hauteur libre testée jusqu’à 2,125 m. Le contrôle des triangles des 22 nouvelles pièces ne trouve aucun doublon au dixième de millimètre. Les 20 925 positions du seuil sont stables. Les 2 177 points du chemin public et les 17 837 positions du degré, du fond de cour et du chemin de ronde restent dans les plages prévues. Les tests ne couvrent pas toutes les intersections possibles du Mont.

Les parements et l’implantation s’appuient sur le relief de la scène précédente, les vues communiquées et le LiDAR. Le nombre et le profil des marches, l’huisserie, les moulures, les ferrures, la profondeur du puits, les essences et la végétation sont interprétés. Les espaces intérieurs ne sont pas restitués ici.

## Recalcul de l’atelier

Depuis le dossier V46, avec Blender Python 4.5.17, NumPy et Shapely 2.1, utiliser successivement les scripts ci-dessous. Le chemin de la bibliothèque V19 est relatif à chaque scène. Choisir une nouvelle destination vide pour la construction.

```sh
python3 Atelier/extraire.py chemin/vers/Mont-V45.blend avant
python3 Atelier/integrer.py chemin/vers/Mont-V45.blend Cours/Scenes/Mont-V46.blend
python3 Atelier/integrer.py Cours/Scenes/Mont-V46.blend
python3 Atelier/cadrages.py
python3 Atelier/mesurer.py
python3 Atelier/verifier.py
python3 Atelier/joint.py
python3 Atelier/profils.py
python3 Atelier/coupes.py
python3 Atelier/matieres.py Cours/Scenes/Mont-V46.blend 1450 7 Liaison Degre
python3 Atelier/matieres.py Cours/Scenes/Mont-V46.blend 1024 8 Margelle
python3 Atelier/matieres.py Cours/Scenes/Mont-V46.blend 1210 7 Jardin Palier
python3 Atelier/carnet.py
```

La dernière commande utilise Pillow, ReportLab, Open Sans et Liberation Serif. `Atelier/nuage.py` peut réextraire le fichier `lidar46.npz` livré ici depuis la dalle source avec laspy et lazrs. `Atelier/extrait.py` exporte l’atelier autonome depuis le master et le relit si le script est relancé sans argument. Les deux tests JavaScript s’exécutent sous Node depuis le dossier V46. Les mesures utilisent X et Y en Lambert-93, origine locale (367760, 6846810) m et Z en IGN69.

© IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Les conditions des travaux en cours et les licences antérieures sont précisées dans [DROITS.md](DROITS.md) et [Droits](Droits/).
