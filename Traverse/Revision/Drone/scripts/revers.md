# Réfectoire, revers vers le chevet

La vue 18-sud prise dans le modèle de départ montrait des bandes verticales unies et une rive lisse derrière la souche. Le lancer de rayons identifie deux surfaces différentes. Les trumeaux exposaient le mortier de construction du mur intérieur, tandis que la corniche et la souche provenaient d’une zone floue de l’atlas photogrammétrique.

Le script se lance après `refectoire.appliquer()`. Il lit le masque de retrait appliqué au relevé et le respecte. Les 27 fonds de mortier sont habillés de 14 assises chacun. Les deux bandeaux suivent le bord du mur et le faux équerrage de la couverture. La saillie des pierres varie de 14 à 22 mm. Ce calepinage est interprété. Le granit et la pierre taillée, avec leurs dimensions UV physiques, sont ceux utilisés sur le parement nord. Les tableaux extérieurs sont repris jusqu’à la feuillure. Ni les matériaux vitrés, ni les réglages d’éclairage, ni les coordonnées des lancettes ne changent.

Le test local après `refectoire.appliquer()` porte sur une grille de 9 × 15 rayons par baie. Pour les 3 645 trajectoires, la première intersection avec la paroi ou le relevé demeure identique avant et après l’ajout des pierres. 3 592 rayons atteignent directement le vitrage. Les autres rencontrent notamment les plombs ou la maçonnerie. Cette vérification frontale complète le contrôle visuel oblique.

Le maillage d’assises et de corniche comprend 2 784 faces regroupées en volumes fermés. Aucun nouvel UV d’aire nulle n’a été détecté sur les surfaces texturées. Deux anciens UV plats du maillage partagé Merveille restent hors de cette zone.
