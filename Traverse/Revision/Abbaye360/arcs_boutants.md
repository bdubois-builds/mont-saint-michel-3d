# Chevet extérieur, arcs-boutants et voûtains

Le rendu `Chevet` de la [série 360°](vues.py) montre des surfaces lumineuses entre les piles, juste au-dessus des chapelles. Dans le maître révisé, les voûtains sont directement visibles du ciel. Plusieurs appuis commencent dans le vide. Les [vues 009](../../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_009.jpg) et [010](../../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_010.jpg) montrent au contraire une rive continue à balustrade ajourée sous les deux rangées d’arcs. La travée 03 est occupée par l’escalier de dentelle. Le décompte de neuf ensembles d’arcs et d’un escalier est cohérent.

## Reprise

[arcs_boutants.py](arcs_boutants.py) ajoute un objet au groupe du chœur flamboyant. La couverture suit les décrochements des neuf chapelles et les pans du triforium. Le [relevé IGN](../releves.md) place les parties dégagées de la terrasse autour de 90,50 à 90,65 m NGF et sa balustrade autour de 91,80 m. Les niveaux retenus sont 90,57 m et 91,82 m. Le zinc patiné, l’épaisseur de la dalle et le détail des croisillons sont des choix de restitution. La maçonnerie reprend le granit de la croisée avec les mêmes dimensions physiques de texture.

Les socles retrouvent les sections des neuf fûts intermédiaires à 91,48 m et des neuf fûts extérieurs à 93,62 m. Quatre raccords ferment le pied de l’escalier. L’objet ajoute aussi une assise sous la corniche, de 105,59 à 105,73 m. Elle recouvre la fente de 4 cm entre les têtes de mur à 105,63 m et la corniche à 105,67 m. Les vitraux, les éclairages et les maillages intérieurs restent inchangés.

## Mesures sur les composants extraits du maître

Ces mesures proviennent de la première mise au point de la terrasse. Le contour a ensuite été élargi localement au sud pour rejoindre deux pinacles. Voir [le contrôle des raccords définitifs](pinacles.md). Les comparaisons LiDAR ci-dessous concernent le calage initial de cette seule surface.

| Test | Avant | Après |
|---|---:|---:|
| Rayons verticaux sur une grille de 15 cm atteignant directement les voûtains | 7 291 | 0 |
| Rayons traversant la fente supérieure, sur 700 | 544 | 0 |
| Premiers retours IGN entre 90 et 91 m sans intersection verticale, sur 2 139 | 227 | 0 |
| Écart absolu médian sur les 1 912 points communs | 0,885 m | 0,040 m |
| 90ᵉ centile sur les 1 912 points communs | 1,572 m | 0,194 m |

Les mesures verticales utilisent le [repère de l’église](../../Construction/repere.py). La grille couvre 0 à 27 m en X et −14 à 14 m en Y. Le sous-ensemble rassemble le scan « Abbatiale », les travées des chapelles, le déambulatoire, les élévations, les arcs et l’escalier. Le contrôle IGN retient les retours au droit de la dalle, à 6 à 18,4 m de l’axe prolongé en demi-cercle autour de (8,61, 0). Les zones où un élément de plus de 93 m masque déjà la terrasse sont exclues. Sur les 2 139 points après correction, la médiane est de 4 cm et le 90ᵉ centile de 22,9 cm. Cette sélection cible la terrasse et comprend les observations qui ont servi à la caler.

La coupe haute teste sept orientations espacées de 30°, de −90° à +90°, avec 25 positions par orientation et quatre hauteurs entre 105,635 et 105,665 m. Les rayons partent à 6,25 m du centre de l’abside et parcourent 2,20 m vers l’intérieur.

Blender 4.5 compte 4 048 sommets et 3 072 faces dans l’ouvrage ajouté. Les pièces fermées ne présentent ni bord libre, ni arête d’orientation incohérente, ni UV aplati. Aucun triangle de l’ajout ne coupe les voûtains ou les vitrages des composants testés. Les raccords chevauchent volontairement la pierre en place. Le relief irrégulier du scan reste visible en rive, en particulier devant la chapelle axiale. La vérification ne couvre pas la structure intérieure des culées.
