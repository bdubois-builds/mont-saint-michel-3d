# Grand Degré, vers Belle-Chaise

La référence 072 correspond au cliché 044 de la série de la montée. En regardant vers Belle-Chaise, on voit sur la gauche deux arcs grillagés superposés, des corbeaux de pierre, une reprise d’arc maçonnée et une petite saillie vitrée à culot. Sur la maquette avant intervention, le flanc nord entre le pont et la porte comportait surtout des assises régulières, une tablette et une fenêtre haute.

Le nouvel objet `Reprise • arcs et consoles face à Belle-Chaise` se rattache à la collection de ce mur. Les quatre arcs sont composés de piédroits et de claveaux. Des fils de fer croisés laissent voir le mur au fond des deux niches. Quatre consoles à profil arrondi soutiennent de petites tablettes. Un parement de moellons à joints décalés et un oriel à soubassement en encorbellement reprennent les autres volumes visibles. Les nuances des pierres proviennent des matériaux du Grand Degré et des consoles humides du pont.

La photographie oblique ne fixe pas la profondeur des niches, le nombre de claveaux ou les dimensions de l’oriel. Ces éléments sont restitués à partir du champ visible et des limites du mur. Les niches sont aveugles et l’oriel n’a pas d’intérieur aménagé. Le pont au premier plan, la position du vitrage existant et la porte de Belle-Chaise sont conservés. La perspective et la lumière dans le passage peuvent donc différer du cliché.

## Vérifications sur chargement partiel dans Blender 4.5

- Les 6 788 faces du nouvel objet n’ont ni arête non-manifold ni aire UV nulle.
- 4 436 sondes au pas de 2 cm lancées sur 1 m vers l’extérieur de la baie haute du mur nord ne rencontrent aucun élément ajouté.
- Sur 77 491 positions de la grille de 8 cm et des trajectoires du Grand Degré, 971 se trouvent près du nouvel objet. Aucun contact vertical entre 0,205 et 2,03 m au-dessus du sol. Aucune proximité inférieure à 12,5 cm aux hauteurs de 0,38 et 1,54 m.
- Un deuxième appel à `appliquer()` ne crée aucun objet supplémentaire.
