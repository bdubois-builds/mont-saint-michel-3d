# Portail sud du Grand Degré · pierre et chaux

Sur la [photographie G001](../photos/G001.jpg), le tympan est piqué de creux sombres. La chaux reste claire, les fûts ont des inclusions fines et la base présente des zones plus brunes. Les vues [10](../avant/10-Portail.png), [11](../avant/11-Voussures.png) et [12](../avant/12-Degré.png) du maître montrent des plages lisses sur le linteau, les colonnettes et le bas des voussures. L’ombre portée sur la partie gauche de la pierre est conservée.

[portail.py](portail.py) reprend les deux objets de l’entrée. Le même grain en coordonnées métriques traverse les raccords de la pierre de taille et conserve les nuances propres à chaque bloc. Quelques éclats clairs et des inclusions plus sombres accompagnent une légère teinte chaude. Une patine irrégulière assombrit le pied des fûts et les arcatures du socle. Le piquetage suit désormais le plan du tympan. Le contraste des joints vient de la couleur de la chaux.

Les quatre matériaux sont des copies locales affectées à six emplacements au niveau des objets. Les deux maillages partagent les copies de la pierre de taille et du granite patiné. Le traitement s’efface aux limites du portail pour épargner les contreforts, le revers et la balustrade. La hauteur du grain module les normales du matériau sans déplacer les sommets. Aucun changement d’éclairage, de verre ou de géométrie.

## Vérifications sur extrait

Le contrôle porte sur les deux objets extraits de `Traverse-Exterieurs.blend`. Les empreintes des coordonnées, des indices de sommets et de matériaux, des normales de faces, des UV existants et de l’attribut `Carrière` sont identiques avant et après, sur les maillages bruts et évalués. Le deuxième appel à `appliquer()` ne crée rien.

Deux essais Cycles ont porté sur le cadrage 11 sous le même éclairage de test. Le premier donnait de trop grandes taches claires. Un grain plus fin et des éclats atténués ont été retenus. Sur un morceau du linteau sans joint, la valeur moyenne des pixels en niveaux de gris passe de 164,3 à 165,6 sur 255 et l’écart type de 1,53 à 3,54. Le détail de surface augmente avec peu de variation de luminosité. La mesure porte sur un rectangle de 26 × 15 pixels à partir de (99, 273), sur une épreuve de 496 × 368 pixels à quatre échantillons. Une vue d’ensemble isolée reprend le cadrage 10 pour vérifier le raccord avec le socle.

Les teintes et la répartition du grain sont des interprétations de la photographie. Ces essais sur extrait ne mesurent pas la couleur du monument sous un éclairage calibré.
