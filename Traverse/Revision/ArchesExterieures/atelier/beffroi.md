# Tour de croisée, les douze baies du beffroi

Les trois baies de chaque face sont déjà en plein cintre dans le maître. Les quatre retraits du mur y suivent les colonnettes. Sur la vue 30 de la précédente série, les pierres des rouleaux se confondaient et les tailloirs formaient un bloc presque lisse. Le [nouveau module](beffroi.py) garde les axes et les diamètres physiques des jours. La naissance commune se trouve à 111,06 m NGF. L’entraxe de 3,06 m au nord et au sud passe à 2,66 m à l’est et à l’ouest.

| Référence | Détail retenu |
|---|---|
| [E048](../photos/E048.jpg) | Claveaux rayonnants, bord de l’archivolte en saillie et pierres d’assise sur les reins des arcs |
| [E071](../photos/E071.jpg) | Ressauts des voussures et retombée sur des colonnettes à chapiteaux évasés |
| [E064](../photos/E064.jpg) | Continuité du bandeau sur les deux faces visibles et variations des gris du granite |
| Capture drone 5 | Profondeur des triplets, ouvertures libres au-dessus des abat-sons et patine plus claire par endroits |

## Reprise de la pierre

Les quatre rouleaux portent chacun un rang de pierres à joints radiaux. Le nombre impair de claveaux place une clé au sommet de chaque cintre. Les archivoltes voisines se rejoignent sur une coupe d’onglet au-dessus de la pile. Les deux extrémités libres de chaque triplet descendent jusqu’à l’imposte. Les fûts existants restent dans le fond des joints des tambours. Chaque retombée reçoit une base, une corbeille et un tailloir mouluré.

L’objet « Beffroi • voussures et chapiteaux des triplets » comporte 768 claveaux, 324 pierres d’archivolte, 1 152 tambours et 96 ensembles de base, corbeille et tailloir. La géométrie des aménagements intérieurs, les lames et les masques de la passe Drone restent en place.

Les quatre matériaux locaux reprennent les textures du granite de la croisée avec une patine plus grise et des lichens clairs. Le dépliage suit le tour des fûts et le profil des claveaux. Les assises et les joints des murs sont traités dans le matériau sur cinq parements extérieurs par face. Les creux des voussures, eux, sont en volume. Le profil précis des moulures, le calepinage et les joints de 7 à 8 mm sont des choix de restitution. Les vues ne suffisent pas à identifier le décor sculpté de chaque chapiteau.

## Vérification dans Blender 4.5

Le chargement partiel de `Traverse-Arches.blend` inclut les quatre murs, le registre inférieur et l’objet des embrasures et abat-sons. Les tests portent sur les géométries évaluées de ce groupe.

- Les 2 532 pièces ajoutées ont un volume signé positif et touchent la pierre d’origine. Les 80 392 faces ne présentent ni bord ouvert, ni arête d’orientation incohérente, ni face d’aire UV nulle. Les tests de triangles ne trouvent aucune intersection interne entre faces sans sommet commun d’une même pièce.
- Aucune intersection du nouvel objet avec le registre inférieur ou avec l’objet des embrasures et abat-sons.
- Aucun des 100 710 rayons lancés perpendiculairement à l’intérieur des douze jours ne rencontre la nouvelle pierre. Les 72 traversées entre baies opposées de la passe Drone sont libres sur le groupe testé, de 108,62 à 111,38 m. Les toits voisins et le relevé brut de la flèche sont hors de ce contrôle local.
- Les trois images de chaque matériau sont intégrées au maître. L’alpha de la pierre vaut 1 et son poids de transmission vaut 0. Les vingt faces de murs réaffectées ont toutes une aire UV non nulle.
- Un second appel au module conserve l’objet et les matériaux en place.
