# Merveille occidentale, côté mer

La seconde capture annotée signale les trois baies de la galerie ouest et la grande fenêtre située au-dessous. Sur les anciens rendus Drone 02 et 20, les rouleaux apparaissaient comme de minces cordons. Le mur au-dessus du triplet reprenait le petit appareil du niveau inférieur.

## Sources et calage

La [figure 67 de Corroyer](https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf#page=206), publiée en 1877, représente l’entrée de la salle capitulaire depuis la galerie ouest. Elle donne le plan des supports groupés et l’élévation intérieure du triplet. Sur le dessin ramené à 1 200 pixels de haut, la barre de cinq mètres mesure environ 181 pixels et les axes des ouvertures sont distants d’environ 85 pixels, soit 2,35 m. Le pas de 2,361 m du modèle est conservé. Le seuil central reste 51,8 cm sous les deux appuis latéraux. Le grand arc de décharge du dessin intérieur ne figure pas sur les photos de la face maritime.

Les photographies de la Merveille [M016](../photos/M016.jpg) et [M002](../photos/M002.jpg) montrent le côté mer de biais et en contre-plongée. On distingue les lits de pierre de taille au-dessus du petit appareil, les colonnettes adossées par paires, les voussures concentriques et la forme plus aiguë de l’ouverture centrale. La grande baie vitrée de la salle des Chevaliers porte un encadrement plus simple. Son côté nord est engagé dans le contrefort.

## Intervention

- Le triplet reçoit 48 claveaux à trois rouleaux séparés par deux gorges. Douze bases, douze corbeilles, six tailloirs et six socles reprennent les fûts existants.
- Les 24 claveaux de la grande baie comportent une table plane entre deux moulures. Cinq pierres de jambage suivent les assises du côté sud et sept blocs composent l’appui.
- Sur le mur du cloître, 360 pierres en relief épousent les extrados et les seuils. Les joints verticaux sont décalés à chaque assise. Les UV reprennent la taille en mètres du granit gris-brun déjà incorporé au maître, avec un décalage propre à chaque bloc.

Les axes, les ouvertures, les vitrages, les ferrures et les supports existants ne sont pas déplacés. Les pierres neuves recouvrent localement la modénature antérieure. Le nombre de claveaux, les profils précis, les joints et la teinte des blocs sont des interprétations des photographies. Le verre inférieur reste une surface réfléchissante sur fond opaque. Les vitrages clairs du triplet gardent leur transparence.

## Essais sur chargement partiel du maître

Le module ajoute trois maillages totalisant 480 volumes et 16 512 faces. Les vérifications Blender ne signalent aucune face invalide, arête ouverte, inversion d’orientation ou aire UV nulle. Chaque volume a un volume signé positif, sans auto-intersection entre triangles disjoints. Les recouvrements des bases, tailloirs et sommiers correspondent à leurs assemblages.

Les arbres de triangles ne détectent aucun contact des ajouts avec les quatre vitrages. Un quadrillage de 80 × 80 positions dans le contour de chaque ouverture fournit 25 600 rayons perpendiculaires à la façade. Aucun ne rencontre de pierre ajoutée. Les montants et les cames déjà en place occultent naturellement une partie de ces lignes de visée. Ce contrôle porte sur les ouvertures de face. Les vues obliques dépendent de la profondeur des moulures. Un second appel au module ne crée aucun doublon.
