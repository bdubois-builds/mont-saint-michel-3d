# Chevet, profil et retombées des arcs-boutants

La photo [E027](../photos/E027.jpg) montre en contre-plongée deux ressauts sous les volées, un filet à la naissance de l’arc et une rive saillante au-dessus de la pierre. Sur [E009](../photos/E009.jpg), on distingue deux étages d’arcs côté sud et des bandeaux aux changements de section des piles. Le survol du chevet, capture drone 9, montre les chaperons inclinés vus du dessus. La photographie 017 de la série Contrôle 150 confirme les retraits des piles du côté nord.

Le [module](boutants.py) relève les axes sur les sections à 91,48 et 93,62 m NGF du maître `Traverse-Drone.blend`. Il reprend le tracé des intrados de `Historique/Patine/scripts/chevet.py`. La coupe du chœur à l’assemblage dans `Construction/unir.py` a entamé les premières pierres côté mur sur les axes 01, 02, 04, 09 et 10. Sur la volée inférieure de 01, par exemple, le parement du mur est à environ 30 cm de l’axe de référence et les deux premières joues subsistantes commencent à 68,5 cm. Un sommier rejoint les maçonneries de chaque côté du raccord. Sa section varie selon le décalage du trumeau et les plombs les plus proches.

| Partie | Reprise |
|---|---|
| Neuf ensembles, 26 volées | 640 claveaux latéraux à ressauts au droit des boudins existants |
| Extrados | 199 dalles à deux pentes avec larmier sous le débord |
| Piles intermédiaires et culées | 36 bandeaux moulurés tournés suivant les faces du fût |
| Raccords au mur haut | 10 sommiers sous les deux niveaux des cinq axes coupés |

Le nombre et la coupe des pierres, les profondeurs et la pente transversale des chaperons sont interprétés. Les reliefs reprennent les quatre matériaux de granite du chevet avec leur échelle en mètres. Aucun ornement figuré n’a été ajouté. Les baies, les vitrages, les pinacles existants et l’escalier de dentelle de l’axe 03 sont conservés. Toutes les reprises se trouvent dans un objet distinct, « Chevet • claveaux, chaperons et retombées ».

## Contrôle local dans Blender 4.5

- L’objet compte 66 250 sommets et 52 535 faces. Les 885 pièces ont un volume signé positif. Chaque arête relie deux faces orientées dans des sens compatibles. Le contrôle trouve zéro face d’aire UV nulle et zéro intersection interne entre triangles sans sommet commun d’une même pièce.
- Chaque pièce touche une maçonnerie du maître. Les sommiers s’engagent dans les pierres des trumeaux et, localement, dans le revers des encadrements. Les tests de triangles sur les onze élévations ne montrent aucune intersection de l’ajout avec le verre ni les fers.
- Depuis les centres de 20 024 triangles du verre haut, au-dessus de 96 m, des rayons normaux aux panneaux ont été dirigés vers l’extérieur sur 1,50 m. Après réduction des profils côté vitrage aux axes 02, 04, 09 et 10, aucune sonde libre d’arc ou de cadre dans le maître n’est obstruée par la reprise. Ce test est local. L’occultation oblique par les piles et les ombres portées restent à apprécier sur les rendus.

## Pourquoi le dessous des volées était trop sombre

Sur les deux premiers essais, un bandeau presque noir soulignait les clefs. Trois matériaux de parement provenaient des encadrements du chœur. Ils compensaient le soleil intérieur de puissance 31,5. La collection « Église haute » reçoit cette lumière. Les arcs-boutants en sont exclus. Le même calcul d’atténuation appliqué à l’extérieur assombrissait donc la pierre sans contrepartie lumineuse.

Le [module de correction](incidence.py) vérifie l’appartenance des objets et copie les trois matériaux pour les seules volées. Il conserve le shader de pierre d’origine et son relief. Les trajets indirects utilisaient déjà ce shader. Il retire l’atténuation de la vue directe extérieure de ces trois copies. Aucune puissance de source ne change.

Les images de travail se trouvent dans `mesures/matiere`. Les images finales des caméras 31 et 32 utilisent le même cadrage et la même exposition. Le mode « Pierre » du comparateur isole la différence entre les deux essais sur les arcs déjà reconstruits.
