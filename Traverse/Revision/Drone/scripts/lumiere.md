# Le soleil lié au chœur et les lancettes du rond-point

Sur l’épreuve de travail 09-chevet de 608 × 297 pixels, après pose du granite et avant compensation, l’écoinçon axial renvoie en moyenne **213 / 169 / 126** en RVB 8 bits dans le rectangle x = 299 à 331, y = 39 à 75. Le même secteur de l’ancien revers donnait **77 / 78 / 69**. Sur cette épreuve intermédiaire, une bande de l’arc voisin (x = 259 à 276, y = 105 à 184) donne **91 / 79 / 65**. Les maçonneries du chœur reçoivent le soleil lié à l’intérieur de l’église, réglé à 31,5 dans la scène. Le remplacement de la pierre avait supprimé la compensation du revers.

[lumiere.py](lumiere.py) reprend la direction du soleil et le groupe de délimitation de l’église du matériau d’origine. Pour une caméra extérieure et une incidence positive *c*, le matériau multiplie la couleur par 1 / (1 + *k c*). Le coefficient *k* vaut respectivement 12,3, 8,15 et 4,49 pour le rouge, le vert et le bleu. Le réglage atténue davantage la dominante chaude. La face axiale reçoit environ 12 %, 17 % et 28 % du signal diffus par canal. Les faces opposées au soleil gardent la réponse antérieure. Les normales du granite et le relief des joints sont conservés. Ce réglage visuel reste lié à l’éclairage du maître et demande un nouvel étalonnage si ce soleil change.

Sur le [rendu final](../apres/09-chevet.png), les deux mêmes rectangles donnent respectivement **89 / 68 / 36** et **98 / 84 / 70**. La tache orange de l’[étape intermédiaire](../mesures/etape/09-chevet.png) est atténuée. La teinte ocre reste plus sensible sur le premier rectangle. Ces valeurs sont des moyennes d’affichage arrondies. Les zones incluent aussi une partie du nouveau relief.

## Meneaux et remplages

Sur la capture drone 9, deux lancettes et leur meneau se lisent dans la verrière axiale. Dans le maître, le relief des meneaux et des têtes flamboyantes se trouve côté nef, en retrait du vitrage. La grisaille diffusante le masque depuis la baie.

Le script reprend exactement les profils des sept verrières jumelées du rond-point, élévations 02 à 08, et retourne leurs moulures côté extérieur. Le verre est à 22,4 cm du nu intérieur. Le dos des nouveaux profils reste au-delà de 32 cm. La saillie est interprétée. Cette doublure de présentation est visible par les caméras extérieures. Son ombre, ses réflexions et sa contribution à l’éclairage indirect sont désactivées pour préserver les vues et les niveaux de lumière du chœur. Les pièces intérieures et le vitrage initial restent en place.

Contrôles sur les objets extraits de `Traverse-Drone.blend` dans Blender 4.5. Le nouveau maillage de 12 180 sommets et 11 228 faces comporte zéro arête ouverte, zéro arête à orientation contradictoire et zéro intersection avec les fers ou les vitrages des sept baies. Un deuxième appel ne produit aucun doublon.
