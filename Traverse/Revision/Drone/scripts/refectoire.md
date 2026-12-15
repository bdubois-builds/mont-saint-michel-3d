# Réfectoire

Le relevé sur la copie Traverse 150 a mis en évidence deux rangs de fenêtres au nord. Un mur plein portait 28 décors de verre devant les 31 lancettes de la salle. Les têtes de plusieurs contreforts et la maçonnerie de la façade coupaient les vitrages. Le rendu de contrôle avant travaux, côté mer, montrait surtout des bandes sombres et une couverture uniforme. L'éblouissement de la capture envoyée dépend aussi de l'éclairage et de la version du fichier.

## Modifications

- Dépose des décors en doublon et du fond nord. Les 31 baies réutilisent le verre, le plomb et les ferrures de la salle. La pierre forme une feuillure, un ébrasement évasé de 43,5 cm et un appui devant chaque baie. Les six contreforts intermédiaires s'arrêtent sous les appuis.
- À l'est, reprise du sommet du mur inférieur et des deux arcatures sur le tracé des lancettes de la salle. La clé de forme de la lancette est reste active et inchangée.
- Le modificateur « Réfectoire • baies sud et pignon est » du relevé Merveille masque 4 571 polygones sources redondants. On peut désactiver ce modificateur pour inspecter le relevé initial, avec ses intersections. Il ne déplace aucun sommet.
- Quatre matériaux sur les 64 panneaux distinguent la vue depuis la salle et le reflet extérieur par la direction du rayon. Le verre vu du dehors laisse passer 4,5 % du fond par transparence alpha. L'aspect diffusant vu de l'intérieur est simulé. Le matériau d'origine continue de gérer les rayons indirects. Il s'agit d'un compromis de rendu pour Cycles, sans calcul de réfraction volumique.
- Les deux versants ont des normales extérieures cohérentes, une jonction commune, un faîtage de plomb et une ardoise à rangs décalés avec relief et patine procédurale.

Les vues extérieures de la Merveille 010, 012 et 015 et les captures drone nord et est guident les proportions. Le nombre et les centres des baies suivent le modèle intérieur. Les profondeurs, les dimensions d'ardoise et les profils des arcatures restent des estimations.

## Vérifications sur neuf objets évalués à l'image 398

Le contrôle de géométrie reprend les sondes perpendiculaires à 1,48 m du fichier de contrôle 150. Les points masqués depuis l'intérieur par la monture propre à chaque panneau sont exclus.

| Côté | Panneaux | Verre atteint depuis la salle | Verre atteint depuis l'autre côté |
|---|---:|---:|---:|
| Nord | 31 | 20 325 / 20 325 | 20 325 / 20 325 |
| Est | 2 | 87 712 / 87 712 | 87 694 / 87 712 |
| Sud | 27 | 17 461 / 17 461 | 13 017 / 17 461 |
| Ouest | 4 | 2 597 / 2 597 | 0 / 2 597 |

Les 18 autres rayons est rencontrent le cadre du mur. Au sud, l'escalier, le relevé et les cadres occupent une partie du revers. À l'ouest, le pignon extérieur possède sa propre composition devant les quatre panneaux. Ces deux vues extérieures ne sont donc pas entièrement traversantes. Les pixels visés dans 044 et 045 atteignent le verre est. Le test ne constitue pas une mesure du réalisme ou de la transmission lumineuse.

Les deux maillages de façade modifiés passent la validation Blender sans réparation. Aucun nouveau polygone à UV plats n'a été détecté sur les textures concernées. Le script est sans effet à la deuxième application sur la même scène.
