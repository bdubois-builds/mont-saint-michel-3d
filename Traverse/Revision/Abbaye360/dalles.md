# Chevet de l’abbatiale · rives du pavement

Dans l’épreuve initiale `Tour090.png`, un plateau rectangulaire gris sort du mur entre deux chapelles. Le rayon au pixel (215, 364) atteint le dessus des « Chapelles rayonnantes » vers (22,39 m, −9,50 m, 0,53 m) dans le repère de l’église. Deux autres rayons atteignent sa tranche, près de (23,48 m, −7,17 m) et (23,48 m, 9,07 m). Le modèle de départ juxtapose trois rectangles de pavement. La saillie visible vient du lit de pose et des dalles qui continuent au-delà des pans du chevet.

## Coupe dans la géométrie

`dalles.py` reprend le contour des neuf chapelles de [chapelles.py](../../scripts/chapelles.py), qui s’appuie sur le plan de Corroyer (fig. 17). Les axes des travées latérales et des pans rayonnants du modèle restent approximatifs. Les rives sont prolongées de 26 cm sous les murs de 40 cm. Ce choix de modélisation évite les arêtes de 2 mm obtenues avec 24 cm, plus courtes que le biseau de 3,4 mm du pavement. Le programme vérifie la position de la coupe par rapport à la terrasse `BORD` de [arcs_boutants.py](arcs_boutants.py).

La coupe suit ce contour dans chaque pierre et dans son lit. Les morceaux séparés par un rentrant forment des volumes fermés distincts. Ils reprennent les altitudes, le matériau et la valeur de l’attribut `Patine` du bloc d’origine. Les transformations des objets, les biseaux et les normales pondérées restent en place. Aucun changement de caméra, de mur ou de carte de navigation.

| Sol | Pierres intactes | Pierres retaillées | Morceaux issus des coupes | Pierres hors contour retirées | Lit avant (m²) | Lit après (m²) |
|---|---:|---:|---:|---:|---:|---:|
| Déambulatoire | 427 | 62 | 64 | 63 | 408,240 | 342,600 |
| Chapelles rayonnantes | 62 | 45 | 48 | 56 | 115,870 | 64,917 |
| Chapelle axiale | 11 | 14 | 14 | 8 | 20,837 | 11,797 |
| **Total** | **500** | **121** | **126** | **127** | **544,947** | **419,314** |

Les surfaces correspondent aux projections horizontales des lits, y compris la partie sous les murs. Elles ne mesurent pas la surface accessible aux visiteurs.

## Contrôles sur les trois objets du maître chargés séparément

- À partir de la caméra de contrôle [Tour090](vues.py) (512 × 427 px, 29 mm), les rayons passant par les centres des pixels (215, 364), (229, 366) et (314, 356) touchaient les sols à 78,73 m, 78,19 m et 82,67 m. Après la coupe, aucun des trois rayons ne rencontre ces sols.
- Après évaluation des modificateurs, chaque arête appartient à deux faces. Aucune face d’aire nulle. La validation Blender des trois maillages n’a demandé aucune réparation.
- Les combinaisons de patine, altitude, matériau et lissage de chaque sommet de face existent dans l’objet d’origine. Aucune arête du contour ne croise le bord de la terrasse.
- Trois sondes verticales près des rayons signalés, aux coordonnées (22,39, −9,50), (23,47, −7,17) et (23,47, 9,07) en mètres, touchent le sol initial à environ 0,531 m. Les trois passent dans le vide après la coupe. Les deux dernières sont décalées d’un centimètre vers l’intérieur de l’ancien rectangle pour éviter de sonder exactement son bord.
- Les 47 136 cellules praticables de `scripts/eglise.npz` à partir de x = 3,58 m, au pas de 8 cm, rencontrent un sol avant et après la correction. L’écart absolu maximal de hauteur aux points sondés reste inférieur à 0,009 mm.
- Un second appel à `appliquer()` ne modifie aucun objet. Le contrôle local ne couvre pas les collisions avec les autres objets du maître.
