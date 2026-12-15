# Du jardin ouest au pignon sud

Les clichés 130 et 133 montrent au pied du pignon un mur sombre à ressauts, surmonté d’un parement plus clair percé de petites baies. Le repli gris-vert visible dans le rendu provenait du relevé de la Merveille. Les deux maillages se rencontrent vers Y = 16 m et partageaient cette zone avec du relief rapporté.

Dans `socle.py`, un attribut booléen de faces et un modificateur Geometry Nodes permettent de retirer de la vue 7 866 faces de la Merveille et 1 752 des Tribunes, sans retoucher les maillages sources ni leur clé de forme. Deux objets séparés complètent le raccord. La maçonnerie présente un fruit, des ressauts, deux contreforts à glacis et six jours cintrés à fond sombre. Les textures de granit du site sont reprises à leur échelle, avec une patine plus foncée sur les assises basses. Du côté de la vue 135, une bordure couvre la jonction dentelée du gazon et un buis taillé suit le tracé du chemin.

## Contrôle géométrique local

Sur les 18 rayons des vues 130 et 133 consignés dans le relevé initial `Controle-150/preuves/jardins.json`, les dix qui touchaient le repli touchent désormais la pierre rapportée. Les deux sondes du parvis conservent leur cible. Le contrôle porte sur les maillages voisins, avant éclairage. La projection de la vue 135 a été vérifiée séparément.

Les 1 452 faces de maçonnerie et 4 416 faces de végétation présentent des arêtes fermées orientées de manière cohérente et aucune face UV d’aire nulle. Aucun des 17 864 points du premier niveau de la grille locale de circulation n’est à l’intérieur des ajouts à 0,35 m et à 1,55 m au-dessus du sol. Ce sondage ne simule pas une marche continue.

La profondeur des jours, le fruit du mur et la répartition du lichen sont des interprétations des photos. L’accès de l’escalier existant reste libre. Les baies de l’étage ouest, la couverture et les volumes principaux du pignon restent ceux du modèle précédent.
