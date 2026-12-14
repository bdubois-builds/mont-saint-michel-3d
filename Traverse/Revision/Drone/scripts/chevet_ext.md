# Parements du chœur et des chapelles

Dans [09-chevet](../avant/09-chevet.png), les aplats vert-gris se trouvent au-dessus de la grande ogive axiale et sur le petit registre sous son appui. Sur [06-rose](../avant/06-rose.png), ils apparaissent aussi à gauche du bras nord, sur les chapelles. Les rayons envoyés sur ces zones depuis les caméras du maître atteignent les revers des maçonneries. Le matériau nommé « Granit blond • piles du chœur • revers » habillait à lui seul, sans joints visibles, tout le tympan et les deux piédroits. La capture drone 9 montre des tableaux de pierre, avec un filet saillant qui suit chaque ogive. Les captures 6 et 7 donnent aussi la teinte et la profondeur relatives de ces encadrements.

Le [module](chevet_ext.py) relève le contour de chaque fenêtre sur le maître. Les intrados et les parements extérieurs reçoivent la couleur, la rugosité et les normales du granite de la croisée. Les UV sont projetés dans le plan de chaque face en mètres. Des assises de 32 cm donnent une échelle commune au parement, avec un joint en retrait. Les moulures, les jambages et les glacis d’appui ont une épaisseur réelle. Les dimensions de la moulure et les hauteurs d’assise restent interprétées. Le jeu des pierres et la patine ne constituent pas un relevé bloc par bloc.

| Registre | Ouvertures encadrées |
|---|---:|
| Grandes verrières | 11 |
| Triforium | 11 |
| Chapelles | 25 |
| **Ensemble** | **47** |

Le contrôle par extraction des 20 objets du maître dans Blender donne 2 973 faces de parement réaffectées et un objet de 1 631 pierres, 28 649 faces et 38 294 sommets. Aucun volume signé négatif ou nul, aucune arête ouverte, aucun UV d’aire nulle sur les faces traitées. Le contrôle géométrique ne trouve aucune intersection avec les vitraux ou leurs fers. Sur les 47 baies, 11 292 sondes perpendiculaires traversent le rectangle sous la naissance et le bord des intrados sans rencontrer les cadres ajoutés. Ce test mesure le dégagement de face. Une légère occultation des bords par les moulures en vue rasante reste naturelle. Un second appel conserve les mêmes objets.

Les profilés sont construits avec la classe `Remplage` de [transept.py](transept.py). La détection des tympans utilise la succession des volumes de `Traverse/Historique/Abbatiale/scripts/choeur.py` du dépôt et s’arrête sur les groupes incomplets. Les géométries des vitraux, fers et baies sont conservées. Les réglages optiques de la grisaille sont décrits séparément.
