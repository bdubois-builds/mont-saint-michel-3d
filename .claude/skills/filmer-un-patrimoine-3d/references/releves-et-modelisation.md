# Relevés et modélisation

## Choisir les données par point de vue

Un nuage aérien décrit bien les toits et les étagements. Pour une façade étroite, rechercher aussi un nuage terrestre, des vues obliques, des plans cotés et des photographies prises dans l’axe des ouvertures. Enregistrer si un jeu est consultable, réellement téléchargé, suffisamment couvert et réutilisable. Pour un intérieur uniquement documenté par des photos, citer les parties interprétées. Accompagner la base des voies de ses sources et des transformations nécessaires à sa réutilisation.

Conserver la source originale, la date de levé, l’édition, le système horizontal, le référentiel altimétrique, la licence et l’empreinte. Lire le nombre de points de l’en-tête puis compter les retours réellement décodés sur la même emprise. Distinguer impulsions et échos multiples. Vérifier la distribution par classe et les zones d’ombre. Le pas de stockage d’une coordonnée peut être inférieur à l’incertitude du capteur.

## Recaler sans déformer le site

1. Travailler en mètres près de l’origine de Blender. Enregistrer la translation vers le repère projeté ainsi que la convention verticale. Conserver la matrice appliquée à l’import, notamment pour un GLB dont les axes changent pendant l’importation.
2. Trouver des repères visibles dans les deux sources, par exemple un sommet et l’axe d’un long bâtiment. Estimer la position, l’azimut et l’échelle. Affiner, si la couverture le permet, par distances robustes des points aux plans des triangles proches, avec une échelle uniforme. Examiner à part feuillage, rochers escarpés et surfaces d’eau.
3. Réserver avant ajustement des points de contrôle. Relever la médiane et un centile élevé de distance au maillage, par secteur. Associer à ces valeurs une carte, une coupe du portail et quelques vues obliques. Des façades cachées échappent à un bon score sur les toitures.
4. Archiver un scan initial, une scène de contrôle avec LiDAR et orthophoto, et une scène de travail. Une fois le scan recalé, remodéliser les silhouettes, jambages, passages et éléments qui se déforment depuis le sol. Masquer la surface remplacée pour éviter des couches qui scintillent en mouvement.

## Raffiner à hauteur humaine

Garder un sol porteur continu et construire par-dessus le relief utile. Relever le sens des rangées, les rigoles, les nez de marche et les bandes de rive. Varier le gabarit des pierres par famille, avec une graine stable. Faire suivre à l’humidité les creux, la pente, les joints et la proximité de l’eau. Observer la façade à lumière rasante et en déplacement. Une irrégularité de silhouette exige de la géométrie. Pour un grain sous le pixel au cadrage prévu, une variation de rugosité ou de normale suffit souvent.

Aux lisières, prélever la hauteur effective après correction des pentes. Prolonger l’accotement sous les deux surfaces et sonder plusieurs points de part et d’autre de la limite. Préserver les surplombs et le dégagement de marche. Distribuer les herbes en touffes instanciées, avec densité, hauteur et orientation propres à la pelouse entretenue, au talus et à la fissure. Exclure des plantations le trajet et les ouvertures. Contrôler séparément l’estran, le contact au rocher et la hauteur de marée choisie pour le plan.

Pour l’intérieur, régler niveaux, trames des travées, portées des voûtes et ouvertures avant le mobilier. Comparer le cadrage des verrières et des piliers aux photos dont on connaît le point de vue. Distinguer le niveau extérieur mesuré du niveau intérieur restitué. Les accessoires peuvent être réemployés en instances. Un modèle généré demande une vérification de son gabarit, de son origine, de sa silhouette et de la provenance de ses textures avant intégration.

## Navigation et changements de moteur

Tester l’épaisseur d’un visiteur à chaque porte, l’appui des pieds, la hauteur libre et le déplacement entre positions successives. Une série de centres de caméra valides peut encore traverser une cloison mince entre deux images. Employer des segments balayés ou une capsule. Recalculer la grille de navigation après déplacement d’un mur ou d’un objet qui gêne le passage. Garder à la fois une carte de connectivité et un parcours effectivement rejoué autour des marches et des paliers.

Pour un export Unreal demandé, commencer par un secteur mesurable. Convertir mètres/centimètres et axes, exporter les dépendances et tester le matériau, la lumière et le franchissement dans l’éditeur réellement utilisé. Noter le périmètre de l’export et la version de l’éditeur. Une réimportation dans Blender et une lecture dans Unreal répondent à deux vérifications distinctes.
