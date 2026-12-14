# Les arcades intérieures de la nef romane

## Repères de lecture

La [photo 040](../photos/A036.jpg) montre le profil des deux bandeaux, les rouleaux des arcs et le décor des tympans de la tribune. Le [rendu antérieur](../avant/08-Tribunes.png) sert de repère de cadrage. Pour les détails, les photographies [009](../photos/A009.jpg), [011](../photos/A011.jpg) et [046](../photos/A046.jpg) documentent respectivement les joints sous les arcs, les baies hautes et les doubleaux du bas-côté.

Le [plan de Corroyer](../plans/corroyer-1877-fig-17.jpg) et les coupes [23](../plans/corroyer-1877-fig-23.jpg) et [24](../plans/corroyer-1877-fig-24.jpg) aident à lire l’étagement de l’élévation. La trame de 5,725 m reste celle du modèle de construction `Construction/pierre.py` du dépôt. Les reprises antérieures de la chaux restent en place.

## Ce que change le modèle

* Le dessous des huit grandes arcades et des huit doubleaux présentait une seule pierre sur toute la profondeur de chaque claveau. Deux rangs à joints décalés suivent désormais la courbe sur un lit de chaux. Chaque pierre avance de 14 à 17 mm vers le vide de l’arc. Les rouleaux ont des arêtes chanfreinées et des tailloirs aux retombées.
* Deux bandeaux moulurés encadrent les tribunes. Les seize tympans à baies jumelées reçoivent chacun sept losanges en relief. Le tailloir central est commun aux deux arcades voisines.
* Les arcs de décharge des fenêtres hautes s’arrêtaient à 13,17 m au-dessus du sol. Deux piédroits par travée les relient au bandeau supérieur. Une archivolte à profil arrondi souligne chaque fenêtre.
* Le granite existant fournit le grain et la patine. Deux variantes assombrissent légèrement l’intrados et nuancent quelques pierres d’ocre. Aucun matériau d’origine, vitrage, plomb, éclairage ou cheminement n’est modifié par ce module.

Les sections fines, le nombre de pierres, les teintes et la disposition des joints sont des interprétations répétées sur les quatre travées de chaque côté. Les documents disponibles ne donnent pas de cote pierre par pierre.

## Contrôle géométrique

Le test a porté sur les objets de la nef extraits de `Traverse-Drone.blend`. [romanes.py](romanes.py) ajoute deux maillages totalisant 6 961 faces, partagés par seize objets dont les matrices reprennent celles des supports. Le deuxième appel à `appliquer()` n’ajoute rien. Chaque objet ajouté porte le nom de son support dans sa propriété `support`.

Les 332 volumes distincts sont fermés, avec des normales orientées vers l’extérieur. Aucune face ne présente d’aire UV nulle. Le point le plus bas des ajouts se trouve à 4,593 m au-dessus du sol.

Une grille de 4 cm échantillonne l’intérieur des seize polygones vitrés de la nef et des collatéraux. Sur 60 401 rayons tirés perpendiculairement aux vitres sur 1,23 m vers l’intérieur, aucun ne touche les éléments ajoutés. Ce contrôle mesure le dégagement géométrique des baies. Il ne mesure pas la transmission lumineuse du verre.
