# Merveille occidentale, raccord des deux appareils

La photo [M016](../photos/M016.jpg) montre de grands blocs gris-brun autour du triplet et des claveaux plus clairs à la lumière. [M002](../photos/M002.jpg) montre les moellons plus petits au niveau de la grande verrière. La taille des pierres change bien sous les appuis du cloître. Dans les rendus 13 à 15 du maître précédent, cette limite était accentuée par des taches orangées sur les assises du haut et par la clarté du mortier en dessous.

Sur la vue 14 de `Traverse-Exterieurs.blend` à 520 × 473 pixels, la luminance moyenne en RVB linéaire était de 0,139 sur une zone d’assises et de 0,251 sur une zone de moellons. Les rectangles mesurés, depuis le coin supérieur gauche, vont de (150, 15) à (430, 52) et de (315, 249) à (382, 421), bord final exclu. La luminance utilise les coefficients 0,2126, 0,7152 et 0,0722 après linéarisation sRVB. Ce sont des mesures du rendu initial, dépendantes de l’éclairage.

## Reprise locale

Le granit des grandes pierres recevait à la fois les traces de pluie et une seconde patine sombre, dont le multiplicateur médian des canaux était voisin de 0,60 au milieu de la rampe. Le module éclaircit cette patine et atténue les ocres. Les deux matériaux locaux partagent les mêmes variations spatiales d’humidité, de pluie et de lichen. Les moellons gardent une atténuation plus faible et leur carte de profondeur des joints.

La période de la texture de granit passe de 1 m à 0,84 m pour affiner le grain des moulures. Celle des moellons passe de 2,30 m à 2,72 m pour agrandir le petit appareil. Le module développe les quatre retours des contreforts depuis leur arête avant et projette les deux glacis selon leur pente réelle. Ces échelles et les teintes restent des choix visuels. Les dimensions des blocs modélisés et la position des joints sculptés sont conservées.

## Contrôles de l’extrait Blender

- Quatre objets utilisent les deux copies locales, avec 23 768 faces de granit et 219 faces de moellons. Elles réemploient les sept cartes déjà présentes.
- Les coordonnées UV des huit extrémités communes aux retours et aux faces avant coïncident à moins de 0,006 mm en équivalent métrique. Avant reprise, leur écart maximal de phase, mesuré modulo la période du motif, atteignait 1,10 m.
- Les 25 041 faces examinées ont des UV finis et d’aire non nulle. Les empreintes des positions, des normales, des transformations et des indices de matériau sont identiques avant et après. Les noms de matériau et les UV des surfaces hors pierre, notamment verre et cames, sont inchangés. Un deuxième appel ne modifie rien.
