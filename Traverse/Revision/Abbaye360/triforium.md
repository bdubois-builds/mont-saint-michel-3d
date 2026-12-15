# Balustrade et frise du triforium du chœur

## Lecture photographique

La [photographie 041 de Hyppolyte de Saint-Rambert](../../References/par-zone/abbaye/interieur/eglise-nef/commons/abbatiale-interieur_041.jpg) montre une travée droite à six petits jours puis une travée du rond-point à quatre. La balustrade présente de petits arcs trilobés sous la main courante, avec des bases saillantes au pied des principaux meneaux. Un mince bandeau de petites arcatures se lit au-dessus du remplage en feuilles. La [photographie 077 de Zairon](../../References/par-zone/abbaye/interieur/choeur-deambulatoire/commons/abbatiale-interieur_077.jpg) situe la galerie au-dessus des arcs brisés. L’angle de cette seconde photographie ne permet pas de relever le profil de la frise. Les deux clichés sont diffusés sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) via [Wikimedia Commons 041](https://commons.wikimedia.org/wiki/File:Abbatiale_de_Mont_Saint-Michel_hdsr_IMG_3797.jpg) et [077](https://commons.wikimedia.org/wiki/File:Le_Mont-Saint-Michel_Abbaye_de_Mont-Saint-Michel_Abbatiale_Innen_Chor_5.jpg).

Les rendus `RondPoint` et `Triforium` de la livraison précédente montrent les bonnes divisions et les feuilles du remplage. La frise haute y ressemble à un bandeau plein. L’examen du maillage révèle une dalle continue juste derrière les petits arcs sculptés. Le contrôle géométrique distingue cette obstruction de la luminosité des vitraux.

## Intervention

[triforium.py](triforium.py) s’applique après [arcades.py](arcades.py). Il lit [les axes des piles](../../Historique/Abbatiale/scripts/planchoeur.py) du générateur historique. La correction s’étend aux onze travées, dont quatre à six jours et sept à quatre jours. Elle conserve les meneaux, les feuilles, les vitraux et les plombs.

- **Balustrade.** Les deux pointes de chaque trilobe sont accentuées et les lobes latéraux redessinés sur les profils existants. Les petites clefs rejoignent le dessous de la main courante.
- **Frise.** Le fond plein est ouvert sur les 17,7 cm disponibles entre les deux lisses, de 14,791 à 14,968 m dans le repère de l’église. Les petites arcatures se raccordent aux deux lisses. Le bandeau plein au-dessus reste en place.
- **Pieds des meneaux.** Les 37 socles octogonaux présentent deux ressauts et un glacis. Ils reprennent la pierre ocrée de la galerie. La hauteur visible de chacun est voisine de 30 cm.

La profondeur des ajours, le profil exact des lobes et la taille des socles sont des interprétations. La photographie montre des ombres derrière les petites arcatures supérieures sans permettre de mesurer la profondeur du fond. L’ouverture complète du premier plan jusqu’à la galerie est un choix de restitution. La verrière et le mur arrière de la galerie subsistent.

## Contrôles sur les onze élévations

Le contrôle par rayons vise la pierre de la balustrade et de la frise depuis le chœur. Chaque rayon, perpendiculaire à sa travée, traverse le premier plan de la galerie de −0,55 à +0,45 m de profondeur. Il s’arrête avant le vitrage arrière.

| Mesure | Passage libre avant | Passage libre après |
|---|---:|---:|
| Axe des petits jours bas à 11,113 m | 52 / 52 | 52 / 52 |
| Axe des jours principaux à 12,40 m | 52 / 52 | 52 / 52 |
| Axe des jours de frise à 14,851 m | 0 / 52 | 52 / 52 |
| Frise, grille de 35 × 17 rayons par jour | 0 / 30 940 | 16 556 / 30 940 |

Les 53,5 % de passage libre de la grille décrivent la projection de la frise du modèle. Cette mesure ne fournit pas un taux de ressemblance avec la photographie.

Les intersections des triangles confirment le contact de chacun des 208 demi-trilobes avec son cintre et de chacun des 104 cintres avec une lisse. Les 37 socles rejoignent à la fois le meneau et son support. Aucune auto-intersection entre triangles sans sommet commun n’a été détectée dans les profils retouchés. Aucune de ces pièces ne coupe les losanges de verre ni les plombs. Blender a validé les onze élévations et les onze maillages de socles sans réparation. Une seconde application du module ne modifie plus la scène.
