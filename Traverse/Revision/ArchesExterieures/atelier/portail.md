# Grand Degré · portail sud de la nef

Le [portrait du portail depuis le Saut-Gaultier](../photos/G001.jpg) montre les moulures en ressaut, les chapiteaux à crochets, le granite piqué du tympan et les petites arcatures aveugles sous les colonnettes. La [vue 016](../photos/E025.jpg) confirme l’arc surbaissé au-dessus du linteau, la croix au sommet du gâble et la différence de teinte entre le larmier et les voussures. Le [plan de Corroyer](../plans/corroyer-1877-fig-17.jpg) situe le portail par rapport à la première travée. Le repère, les portées et la hauteur de naissance de 84,41 m viennent de [la construction du Grand Degré](../plans/degre.py).

## Intervention

Dans `Traverse-Arches.blend`, la forme pointue était en place. Les profils étaient rectangulaires, le linteau monobloc, les corbeilles lisses et les bases dépourvues d’arcatures.

[portail.py](portail.py) installe un seul objet dans la collection d’origine. Sur chacune des quatre voussures, les claveaux présentent un tore, des filets et une gorge. Les joints ont un fond continu de chaux. Le larmier extérieur suit les deux branches jusqu’à la clef.

| Élément | Reprise |
|---|---|
| Voussures et larmier | 136 claveaux moulurés et 44 pierres en rive |
| Linteau | Deux longues pierres et un arc de décharge de 15 claveaux |
| Tympan | Huit assises à joints décalés, avec un granite piqué et des joints clairs |
| Gâble | Assises coupées sur l’extrados, rampants et croix pattée |
| Retombées | Huit chapiteaux à crochets et deux soubassements de six arcatures aveugles |

Le grain du granite et les nuances de carrière reprennent les matériaux du Grand Degré. Deux copies locales règlent les piqûres du tympan et la clarté des joints. Les points sombres sont procéduraux. Les crochets sont stylisés et leur nombre, les sections fines et la découpe des pierres restent des estimations d’après les photos. Les vantaux ouverts du modèle restent en place pour la visite.

## Contrôles sur extraction partielle du maître

Le maillage ajouté comprend 435 volumes fermés et 24 730 faces. Aucun volume inversé, aucune arête ouverte ou incohérente, aucune face d’aire UV nulle. Les tests d’intersection des triangles ne trouvent ni composant isolé du portail ni auto-intersection à l’intérieur d’un bloc. Un deuxième appel à `appliquer()` ne crée rien.

La grille de circulation du Grand Degré comporte 77 491 positions. Sur les 1 031 proches des ajouts, aucun contact entre 0,205 et 2,03 m au-dessus du sol et aucune proximité à moins de 12,5 cm aux hauteurs de 0,38 et 1,54 m.

Les sondes extérieures partent du verre vers le sud tous les 4 cm, sur 1,40 m. Les 14 118 rayons issus des trois fenêtres voisines évitent les ajouts. Les 747 rayons de l’imposte intérieure au-dessus des vantaux rencontrent déjà le linteau plein de la scène initiale. La maçonnerie extérieure reste devant cette même pierre, comme sur les deux photos. Le nombre de rayons nouvellement occultés est nul. Le module ne modifie ni verre ni éclairage.

Les perspectives ont été vérifiées sur les triangles extraits. La vérification de la lumière relève des rendus de la scène complète.
