# Grandes arcades et triforium de l’abbatiale

## Références et périmètre

Les photographies [de la nef](../../References/Nef.jpg) et [du sanctuaire](../../References/Sanctuaire.jpg) montrent les deux rouleaux des grands arcs romans, les baies géminées des tribunes, puis les grandes arcades brisées du chœur et la galerie ajourée du triforium. Elles servent à identifier les parties pleines et les jours à conserver. Les cotes de montage sont celles des générateurs [de la nef](../../Historique/Abbatiale/scripts/nef.py) et [du chœur](../../Historique/Abbatiale/scripts/choeur.py). Elles ne constituent pas un relevé des pierres du monument.

La vérification porte sur **51 objets de la livraison précédente, soit 905 650 faces**. Elle inclut les huit travées romanes, leurs huit piles composées, huit doubleaux des bas-côtés, les deux grands arcs de la croisée, les deux supports du transept, les onze élévations du chœur et les douze piles gothiques. Les vues `ArcadeNord`, `ArcadeSud`, `TribuneNord` et `RondPoint` de [vues.py](vues.py) ont servi au contrôle des perspectives. Le défaut sombre dans le vitrage du bas-côté nord relève d’un autre contrôle. [arcades.py](arcades.py) laisse les vitrages et les plombs intacts.

## Nef romane

Les portées des huit travées suivent une trame de 5,725 m. La distance longitudinale entre chaque extrémité théorique de travée et l’axe de la pile ou de l’arc triomphal correspondant reste inférieure à 0,01 mm dans le modèle. La vérification des intersections confirme un contact aux deux extrémités des huit travées. Les petites arcades des tribunes présentent bien quatre jours par travée. Les pierres et les impostes conservent leur place.

Les joints de chaux des piédroits s’arrêtaient **2 mm avant la maçonnerie**. Certains intervalles entre les assises donnaient ainsi une vue traversante depuis la nef. Le module prolonge la chaux de 3 mm vers la pierre voisine aux deux jambages de chaque grand arc et de chaque baie haute. Les 128 sommets déplacés appartiennent exclusivement à la chaux. Les dimensions des ouvertures sont inchangées.

Le test envoie des rayons perpendiculaires au mur de chaque travée tous les 3 mm de hauteur. Les coordonnées locales horizontales sont ±2,559 m de 0,005 à 4,75 m de hauteur, ±1,022 m de 11,39 à 14,79 m, puis ±0,032 m et ±2,362 m de 7,95 à 9,75 m aux tribunes. Les rayons partent à 3,50 m de l’axe de la nef et parcourent 2,40 m au maximum.

| Joints testés sur les huit travées | Rayons traversants avant | Après |
|---|---:|---:|
| Grandes arcades | 1 024 | 0 |
| Baies hautes | 672 | 0 |
| Petites arcades des tribunes | 0 | 0 |

## Chœur gothique

Les onze grandes arcades et leurs montants rejoignent les faisceaux de piles de part et d’autre. Sur les élévations, **198 volumes fermés présentaient des faces orientées vers l’intérieur**. Le défaut concernait les onze arcs moulurés, 161 éléments de jambage, 22 bandeaux encadrant le triforium et quatre petites pierres de l’élévation numérotée `07`. Un rendu recto verso peut rendre cette anomalie discrète. Elle affecte l’orientation des normales de surface et la visibilité lorsque le moteur écarte les faces arrière.

La correction teste chaque ensemble de sommets reliés. Toute arête doit appartenir à deux faces parcourues en sens opposés. Sur les volumes fermés, le signe de la somme des volumes des tétraèdres de la triangulation Blender donne le sens du maillage. Les 65 358 faces des volumes de signe négatif ont été retournées. Les positions des sommets du chœur sont identiques avant et après. Les simples panneaux du verre et les surfaces ouvertes à la croisée restent exclus de ce traitement.

En projection orthogonale des élévations 00 à 02 et des piles 00 à 03, **84 131 rayons sur 898 079** rencontraient d’abord le revers d’une face opaque avant correction, **aucun après**. La grille suit un pas de 11 mm dans le repère de l’église, de −0,10 à 10,05 m en abscisse et de 15,70 à 5 m en hauteur, de y = 3 à y = 7 m. Cette mesure est un contrôle de l’orientation des faces sur ces trois travées. Les onze élévations ont été vérifiées en volume.

## Intégrité du fichier

La validation Blender des 19 maillages retouchés ne demande aucune réparation. Le nombre d’arêtes, de sommets et de faces, les affectations de matériaux, le lissage, les attributs `Patine` et `Nuance`, les coordonnées et les indices des vitrages et des plombs sont inchangés. Une deuxième exécution de `appliquer()` ne produit aucune modification. Les surfaces ouvertes, les superpositions d’assises et les minuscules fragments de verre issus de la découpe des losanges restent présents. Cette vérification ne garantit pas la fermeture de chaque objet à la croisée.
