# Vestiges de la terrasse occidentale

## Ce que l’on voit

Les vues **B059** et **B086** prises depuis le sud montrent les petits jours entre les grandes arcades, la ligne de pierre au-dessus du soubassement et son retour incliné à droite. **B196** aide à distinguer les deux niveaux. La huitième capture du drone donne une autre lecture de l’étagement. Dans les rendus 04 à 06 de *Traverse-Textures*, les pierres des grandes arcades sont lisibles, mais les bords des petites ouvertures, les seuils et la rupture de pente se confondent avec le mur. Le flou est également présent dans les profils du maillage.

La position des tableaux et des appuis provient de coupes du relevé « Tribunes et bâtiments monastiques ». Des rayons horizontaux ont mesuré les changements de profondeur dans le repère de chaque pan, puis des rayons verticaux ont servi à suivre la pente du ressaut. Les deux petits jours sont décalés en hauteur. Leurs appuis sont vers 70,28 et 70,50 m dans le modèle. À gauche, le passage descend jusqu’à la plateforme. La bande de pierre de droite monte de 69,5 à 72,2 m environ.

## Reprise

Le module ajoute un objet indépendant de 278 blocs. Six ouvertures reçoivent des jambages et des arcs de faible saillie. Les deux baies en arrière des grandes arcades gardent leurs encadrements précédents et reçoivent des appuis adaptés à leurs profondeurs différentes. Les têtes de mur, la couvertine et les dalles suivent les pans décalés du relevé. Les lits inclinés à droite suivent la rupture de pente. Le granit est celui des claveaux déjà présents, avec une projection UV en mètres et une phase propre à chaque pierre.

Les photos sont trop lointaines pour dénombrer les claveaux, déterminer exactement chaque courbure ou confirmer le dessin du dallage. Les profils elliptiques, les chanfreins, les joints, les hauteurs de lits et l’appareil des dalles constituent des interprétations du relief. La photogrammétrie demeure visible dans les endroits où les pierres sont ruinées ou recouvertes de végétation. Les fonds des baies et les éventuels espaces intérieurs restent ceux de la maquette.

## Contrôle sur extrait

- Les 278 volumes, 10 144 sommets et 8 476 faces ont été contrôlés sur un chargement partiel de *Traverse-Textures.blend*. Chaque bloc rencontre le relevé ou la pierre existante. Le contrôle des triangles d’un même bloc sans sommet commun ne relève aucune auto-intersection.
- Tous les volumes signés sont positifs. Aucune arête ouverte ou d’orientation incohérente. Aucune face à aire UV nulle.
- À chaque construction, le script lance 18 255 rayons perpendiculaires sur les zones centrales des huit ouvertures, à environ 2,5 cm d’intervalle. Aucun ne rencontre le nouvel objet. Le test ne couvre pas les bords irréguliers ni tous les angles obliques.
- Des essais Cycles sur les seuls éléments du soubassement ont guidé la mise au point des raccords. Un deuxième appel du module ne crée aucun doublon. Les matériaux existants, l’éclairage et le film sont inchangés.
