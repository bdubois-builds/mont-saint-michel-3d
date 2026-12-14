# Le verre des baies gothiques

## Du plan à la photographie

Le générateur historique `Abbatiale/scripts/planchoeur.py` reprend les axes de la [figure 17 de Corroyer, plan de l’église haute](https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf#page=108). Ses onze intervalles portent chacun une verrière haute et un panneau derrière le triforium. Dans les neuf travées basses, cinq fenêtres simples et quatre groupes de cinq fenêtres donnent 25 baies vitrées. Le plan sert à situer les panneaux. Le pas des losanges et leur découpe se mesurent sur les maillages de `Traverse-Drone.blend`, issus de `choeur.py`, fonction `window_glass`.

| Référence | Indice visuel retenu | Caméra |
|---|---|---|
| [A024](../photos/A024.jpg) | Blanc lumineux au centre, bleu pâle dans les lancettes obliques et fines touches miel sur les bords des trois doubles baies centrales. | 15-Verrieres |
| [A073](../photos/A073.jpg) | Les barlotières horizontales et les petites diagonales restent lisibles à contre-jour. | 16-Choeur |
| [A041](../photos/A041.jpg) | Les points de soudure ponctuent les croisements. Le verre derrière le triforium est très clair. | 12-Triforium |
| [A059](../photos/A059.jpg) | L’ogive de la chapelle axiale encadre deux jours très lumineux, peu colorés. | 17-Chapelle |
| Capture drone 9 | Derrière le meneau central, un grillage en losanges reste visible côté baie. | 18-Chevet |

L’exposition varie entre les photos. Le bleu, le miel, les soudures et les irrégularités du verre sont des restitutions visuelles. Les photographies ne permettent pas de déterminer la composition du verre ni la couleur historique de chaque pièce.

## Corrections

Dans le [module Blender](verre_choeur.py), le matériau du chœur est une copie dédiée aux 20 maillages de l’abbatiale. La tourelle d’escalier conserve le matériau partagé d’origine.

- Sur les **27 430 pièces** du maître, 15 039 ont une nuance négative. Le précédent dégradé extérieur les ramenait toutes à son premier bleu. La plage signée du générateur, de −0,425 à +0,386, est désormais répartie sur le dégradé. Une faible variation de surface se superpose à chaque teinte.
- Les cames métalliques de 7,6 mm du maître sont entièrement derrière la vitre vue du dehors. La lèvre extérieure est représentée dans le matériau, alignée sur les diagonales de 153 × 214 mm. Les soudures et la transition douce du trait aident à garder le réseau lisible de loin.
- Dans les vues intérieures et leurs reflets, l’intensité du jour diffus passe de 2,75 à 2,08. La teinte miel s’atténue au départ des arcs. L’extérieur conserve la pondération du filtre transparent de 0,052 hors des cames. La pondération du shader est distincte d’une mesure de transmission physique.
- Les lumières de la scène, les fers, la géométrie du verre et le réseau d’éclairage indirect sont conservés. La branche initiale qui traite les ombres et l’émission indirecte à 10,5 reste raccordée.

## Vérification sur le maître extrait

Le test sous Blender 4.5 a retrouvé 11 baies hautes, 11 panneaux du triforium et 25 fenêtres des chapelles. Chaque coin de verre est affecté à un seul repère. L’écart maximal entre les sommets intérieurs contrôlés et les diagonales calculées est de 0,0022 mm. Une sonde sur l’axe de chacune des **3 092 cames diagonales** donne un écart maximal de 0,0022 mm. Cette précision décrit le calage numérique sur le maillage, indépendamment de la précision du relevé architectural.

Les empreintes des coordonnées, de l’ordre des sommets, des indices de matériaux par face, des UV actifs et des nuances originales sont identiques avant et après. Les nouvelles données de repérage sont consignées dans l’attribut de coin `Choeur_Trame`. Les deux graphes de matériau sont raccordés sans lien invalide. Une seconde exécution ne crée aucun doublon.
