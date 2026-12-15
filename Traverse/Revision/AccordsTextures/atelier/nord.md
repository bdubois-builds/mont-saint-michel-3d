# La pierre du bras nord vue depuis le cloître

Les photographies E033 de face et E030 de biais montrent un remplage un peu plus clair que le pignon. Autour des trois oculi, on distingue des reprises grises et des dépôts ocres. Une partie des traces se poursuit sur les montants. Le pignon porte des colonies claires plus nombreuses que le remplage. La photo de face montre aussi des joints fins entre les claveaux.

Dans les vues 16-Pignon et 17-Ébrasement de `Traverse-Exterieurs.blend`, les pierres des écoinçons ont des teintes proches, surtout sous le soleil de la vue 16. En recul dans la vue 18, le contraste est plus fort entre cette zone et le pignon qu'entre ses blocs.

## Intervention

Le module [nord.py](nord.py) réserve sept copies locales de matériaux au bras nord. Les blocs du remplage sont légèrement assombris, avec plus de variation d'une pierre à l'autre. Les traces de ruissellement utilisent une position commune dans la scène pour que leurs nuances se poursuivent des écoinçons aux anneaux et aux rouleaux. Le relief des lits reste en place. Les joints entre claveaux sont moins noirs, ceux entre les assises du tympan un peu plus lisibles. Les taches claires du pignon sont plus fines, avec une transition plus douce vers la pierre nue.

Les teintes et la répartition des dépôts sont des estimations visuelles. Les photographies ont un éclairage et une exposition différents des rendus. Le module ne reproduit pas chaque tache de l'édifice.

## Vérification dans Blender 4.5 sur les objets extraits

Le rapport entre les deux échelles principales de la transformation des UV vers la surface vaut 1 pour une texture sans étirement directionnel. Sur les 2 080 triangles des deux matériaux à images du remplage, le maximum passe de **1,1760 à 1,0089**. Le module redéplie les 249 faces dépassant 1,01 à partir des longueurs des triangles de Blender. Il conserve le sens des UV, sans aucun triangle aplati ni retourné. Les 296 triangles texturés du pignon avaient déjà un rapport inférieur à 1,0001. Leurs UV sont conservés. Les assises entre les oculi utilisent une projection procédurale en coordonnées objet et se passent de carte UV.

Les empreintes des coordonnées des sommets, de l'ordre des sommets dans les faces et des indices de matériau des faces sont identiques avant et après. Les sept vitrages et leurs fers conservent leurs matériaux. Aucune image ajoutée, aucun éclairage modifié. Le deuxième appel à `appliquer()` ne modifie plus les données.
