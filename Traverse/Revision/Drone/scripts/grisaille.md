# Grisaille, verre soufflé et verre de l’escalier

La capture rapprochée du bras nord et les vues du drone montrent une différence marquée entre la face de la verrière et l’éclairage qu’elle apporte à l’intérieur. Sur le témoin de cette révision, le réseau de losanges du verre roman n’arrivait pas jusqu’au matériau extérieur. Du côté de la baie, la surface paraissait bleu nuit uniforme, hormis les fers. Dans l’escalier vers les cryptes, les rayons extérieurs recevaient encore la pleine lumière du matériau intérieur. La vue 19 permet de repérer ce petit trou blanc à gauche de la tourelle.

## Traitement

Les trois orientations du verre roman et le verre de l’absidiole utilisent le même quadrillage de plomb que l’intérieur. Un bruit par cellule donne une nuance stable selon le losange. Le relief des cames et la rugosité du verre sont indépendants. Au chœur, les nuances suivent l’attribut déjà présent sur les losanges du maillage. Pour les baies de l’église, la face vue et l’emprise des volumes déterminent si la caméra est dehors. La lumière intérieure n’est plus visible directement sur la face opposée quand on regarde à travers plusieurs panneaux.

Le verre extérieur combine un reflet et une petite part de transmission teintée. Les poids du mélange sont de 0,091 hors plomb pour le verre roman et 0,052 pour le verre du chœur, avant le filtre de couleur. Ces paramètres sont des choix artistiques pour Cycles. Ils ne mesurent pas la transmission physique des vitraux d’origine. Le verre de la descente et les 64 vitrages du réfectoire ont leurs propres réglages. La lumière indirecte conserve son chemin de calcul d’origine.

Les meneaux en relief ajoutés au rond-point deviennent invisibles pour l’observateur intérieur afin d’éviter la superposition avec les meneaux existants. Cette transparence intentionnelle est répertoriée dans les mesures. Les trois baies occidentales du cloître conservent le vitrage de protection. Les fenêtres posées devant les pièces qui ne sont pas construites derrière les façades du cloître conservent un fond opaque.

## Deux éclairages

Le test [soleil.py](soleil.py) relit le fichier et déplace exclusivement la direction du soleil extérieur. Sa puissance, sa couleur et sa taille angulaire sont conservées, ainsi que le monde, le soleil intérieur et les lumières des pièces. La nouvelle direction se trouve à 30° de l’axe Y positif vers X, à une hauteur de 32°. Le fichier Blender n’est jamais enregistré pendant le test. Il s’agit d’un éclairage de contrôle, sans recalage météorologique du ciel sur le soleil.

Le script [viser.py](viser.py) projette les surfaces de verre sur la grille des pixels de quatre cadres en lançant un rayon par centre de pixel dans les objets du secteur. [mesurer.py](mesurer.py) lit ensuite les PNG complets avec et sans ce changement de direction. Le panel d’intersection est limité aux objets listés dans `mesures/projection-verre.json`. Les pixels des contours intègrent aussi la maçonnerie après l’anticrénelage et le débruitage. Le critère de blanc est fixé à au moins 235 dans chacun des trois canaux sur 255. La luminosité est calculée sur les valeurs d’affichage avec les poids 0,2126, 0,7152 et 0,0722. Le test ne mesure ni l’éclairement en lux ni le rendu de toutes les séquences possibles.
