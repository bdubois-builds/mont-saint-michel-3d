# Les trois arches du Saut-Gaultier

[D064](../photos/D064.jpg) et [D027](../photos/D027.jpg) regardent le mur par en dessous. [D021](../photos/D021.jpg) montre la dissymétrie de l’arc ouest. La vue rapprochée du drone situe cet ensemble sous le parapet du Grand Degré, entre la tour et les logis.

## Coupes et profils

Sur la surface existante « Tribunes et bâtiments monastiques », des rayons parallèles à Y sont lancés depuis le sud à intervalles de 5 cm. Sur le nu du parapet, Y est proche de −30,045 + 0,055 (X + 15). On cherche la rupture du parement à 19 cm en arrière, puis on ajuste un cercle aux points de chaque branche. L’axe horizontal X et l’altitude Z sont ceux de la maquette.

| Élément | Axe X du sommet | Départ Z | Sommet Z | Rayon | Claveaux |
|---|---:|---:|---:|---:|---:|
| Arc dissymétrique du plan incliné | −21,671 | 75,03 | 78,79 | 3,764 | 22 |
| Arc brisé du centre | −14,746 | 75,22 | 78,58 | 3,592 | 28 |
| Arc brisé contre le logis | −9,226 | 75,23 | 78,63 | 3,650 | 19 |

Les largeurs des branches sont harmonisées autour du sommet. Le dernier rouleau s’arrête dans le retour du logis, qui masque une partie de la travée. Les largeurs de joints, les pierres et les chanfreins restent une interprétation. Les piles suivent le fruit du contrefort, avec un débord au bandeau et au tailloir. Les assises reçoivent une texture de pierre taillée projetée au mètre.

La matière ajoute du relief aux joints sur 5 638 faces du relevé. Elle mélange la carte de moellons de la scène et la couleur initiale au moyen d’un masque de sommets. Les données originales du relevé sont préservées. La pente et les végétaux en bas à droite gardent leur modélisation d’origine.

## Vérifications

Le module [gaultier.py](gaultier.py) teste les arêtes, l’aire des faces et deux grilles de rayons sur les nouveaux blocs. 11 400 trajectoires au droit du plan incliné et 574 devant le jour étroit ne rencontrent aucune des pierres ajoutées. Les soubassements du plan incliné et la machinerie ne sont pas repris.

La prise 24 est ajustée sur dix points du JPEG D064 avec [calage.py](calage.py). Le [résultat](../mesures/calage.json) exprime l’écart des repères utilisés pour l’ajustement. La hauteur de caméra atteint la borne inférieure de la recherche. La pose n’est donc pas une localisation certifiée du photographe. Les zones au-delà des dix repères, notamment le retour du logis, restent moins bien superposées.

Un premier calcul en contre-plongée montrait un arrêt visible de l’habillage des piles à 69,5 m. Vingt assises supplémentaires amènent désormais les deux pieds à l’intérieur de la pente. L’ouvrage final comprend 125 blocs, dont 69 claveaux. Les contrôles de la livraison et le calcul Cycles reprennent la version prolongée.

Le script [traces.py](traces.py) extrait l’arête chanfreinée des 69 claveaux depuis le fichier enregistré. Il la projette avec la caméra de l’épreuve et calcule la distance minimale à la ligne brisée projetée de 18 points manuels distincts des dix points de pose. Le [tableau](../mesures/profils.json) donne une médiane de 0,34 pixel et un maximum de 1,25 pixel sur D064. Ce sont les distances au trait dans la même photo. Elles sont du même ordre que l’incertitude de lecture du bord dans l’ombre. Ce test ne mesure ni la profondeur ni la précision absolue de la géométrie.
