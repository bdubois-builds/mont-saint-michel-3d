# Grandes arcades brisées du chœur

## Lecture du monument

La [figure 17 de Corroyer](https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf#page=108) situe les trois travées droites de chaque côté et les cinq pans du rond-point. Les axes repris dans `planchoeur.py` fixent les portées de la maquette. La [vue A069 de Dennis G. Jarvis](../photos/A069.jpg) permet de suivre les joints des claveaux au travers des moulures. Les assises horizontales des écoinçons rejoignent le bord courbe des arcs. Sur la [vue A077 de Zairon](../photos/A077.jpg), les gorges se prolongent dans les piédroits sans chapiteau intermédiaire.

Dans la version précédente, chaque arc formait une seule pièce. Des changements de teinte suggéraient la division des blocs. Les rangées de pierre s’interrompaient en escalier au-dessus des arcs, laissant de grandes plages de mortier visibles. À la naissance, la coupe oblique du premier segment ne rejoignait pas partout la face horizontale du montant.

## Intervention

Le [module Blender](ogival.py) reprend les 49 sections de chaque voussure et les 64 points de sa moulure. Il remet à l’horizontale les deux sections d’extrémité et les engage de 2 mm dans les piédroits. Le volume d’origine reçoit le matériau de chaux du monument. Il reste visible au fond des joints.

Chaque arc reçoit huit claveaux de chaque côté de la clef. Leur chant présente un chanfrein, un filet saillant du côté de l’extrados et de faibles écarts de ton entre les blocs. Les pierres d’écoinçon sont taillées selon le contour de la voussure sur les deux faces. L’assise supérieure retrouve des lits continus au-dessus de la pointe. L’ensemble utilise les matériaux de granit et l’attribut de teinte `Nuance` des élévations.

Le nombre de pierres, le profil du filet et la largeur des joints sont des estimations à partir des images. Le plan ne donne pas la coupe des moulures. La naissance la plus basse se situe à 6,898 m dans le repère du chœur. Les interventions restent au-dessus de la circulation. Elles conservent les ouvertures, les vitrages, les plombs, la frise du triforium, les pieds des piles et les lumières.

## Contrôle local

La fonction `sonder()` s’utilise avant et après `appliquer()`. Elle vise seulement le noyau des élévations et leurs piédroits. Les piles voisines et les nouveaux parements sont exclus pour éviter qu’ils cachent un joint ouvert. Chaque grille compte 422 colonnes au pas de 1 mm et 48 lignes au pas de 0,5 mm, centrées sur le contact. Chaque rayon parcourt un mètre perpendiculairement au mur.

| Mesure | Avant | Après |
|---|---:|---:|
| Naissances présentant un jour dans la grille | 22 sur 22 | 0 sur 22 |
| Rayons traversants | 27 254 sur 445 632 | 0 sur 445 632 |

Le contrôle de maillage en chargement partiel sous Blender 4.5 a porté sur les 176 claveaux et 833 pierres d’écoinçon, soit 76 788 faces nouvelles. Les 1 009 solides sont fermés, orientés vers l’extérieur et sans auto-intersection détectée à l’intérieur de chaque pièce. Les pierres adjacentes sont emboîtées et recouvrent localement le noyau. Aucune face UV d’aire nulle n’a été relevée. Une seconde application ne crée aucun doublon. Ces mesures décrivent le raccord local et ne donnent pas un pourcentage de ressemblance photographique.
