# Tour de croisée • granite du beffroi

## Lecture des références

Sur la vue drone en surplomb, la tour se lit par assises. Quelques pierres tirent sur le beige ou le gris froid et les mousses se concentrent sur les ressauts. Les photographies E048 et E071 montrent aussi des tons rouille, plus ponctuels. E064 donne un repère pour les pierres claires. Ces prises de vue ont des expositions différentes et ne permettent pas de calibrer la couleur absolue.

Dans les rendus 19 et 21 de Traverse-Exterieurs, particulièrement au soleil, le voile orangé gagne aussi bien les colonnettes que les reins des arcs. Le 20 montre la continuité de ce défaut sur deux pans. Le shader cumulait une image de granite chaude, une rampe ocre liée aux UV, une seconde teinte jaune dans la patine humide et un lichen saturé. La même origine du motif et le même décalage des joints revenaient sur les quatre panneaux.

## Intervention

- `beffroi.appliquer()` cible sept objets, six matériaux de granite et treize affectations. Une variante locale isole tout matériau employé ailleurs. Une seconde invocation retrouve les affectations existantes.
- Les veines de la patine suivent désormais la position spatiale sur la tour. La teinte du fond est moins saturée, les dépôts ocre sont plus discrets et les lichens clairs plus fins. Trois nuances de taille différencient les claveaux et les tambours.
- Les lits restent horizontaux, à 32,5 cm de hauteur et 67,8 cm de largeur de bloc nominale. Le départ horizontal varie d’un pan à l’autre puis de 0 à 16 cm selon le rang, en plus de l’alternance existante. Les cinq faces de chaque panneau partagent le même départ. Le joint simulé mesure environ 12 mm au lieu de 16 mm. Ces valeurs sont des choix de restitution.
- Les cartes de couleur, rugosité et normales du parement subissent une même translation par pan, sans changement d’échelle. Les images restent celles du fichier. Aucun changement aux ouvertures, abat-son, verres, éclairages ou volumes.

## Contrôle de la première passe sur extrait

Blender 4.5, chargement partiel de `Arches-Exterieures/Traverse-Exterieurs.blend`. Le test de double application a conservé le nombre de nœuds et de liens, le dictionnaire de résultat et l’empreinte des sommets, indices, affectations par face et UV. Un partage de matériau avec un objet témoin a confirmé l’isolation. Les liens des six graphes sont valides.

| Surfaces de granite | Triangles | Échelle UV/m | Surface avec étirement supérieur à 1,5 |
|---|---:|---:|---:|
| Panneaux à joints | 604 | 1,0000 | 0 % |
| Profils des triplets | 206 000 | 1,0005 | 0,401 % |
| Autres parties du registre haut et embrasures | 105 044 | 0,9860 | 0,045 % |
| Registre inférieur | 10 844 | 0,9983 | 0 % |

L’échelle indiquée est la racine du rapport des sommes d’aires UV et 3D. L’étirement est le rapport entre les deux échelles principales de chaque triangle. Aucun des 322 492 triangles testés n’a de projection UV dégénérée. L’étirement local des profils concerne les raccords des archivoltes, entre 111,37 et 111,76 m de hauteur dans le modèle. Ces résultats ont motivé une seconde passe sur les seize pièces en coupe d’onglet. La répétition fine de la carte de pierre reste possible, notamment dans un gros plan fixe sur un même panneau.

## Coupe oblique des seize sommiers

La première projection employait une longueur moyenne par rang et plaçait côte à côte des rangées de largeur différente. Le pas de la texture était irrégulier vers la coupe oblique. [onglets.py](onglets.py) repère les seize pièces à sept sections et huit pans. Il déplie chaque bande de six rangées autour du profil. Pour chaque triangle, le calcul alterne entre la rotation la plus proche de sa déformation et une résolution aux moindres carrés commune à tout le bloc. Les coins des arêtes voisines utilisent le même point. La couture reste à l’arrière et la projection des extrémités est conservée.

Les 768 faces en bandes représentent 1 536 triangles. Le nouveau rapport d’étirement maximal sur ces pièces est de 1,0985. Sur les 206 000 triangles du matériau des triplets, le maximum est de 1,37192, contre 10,92328 avant. Le nombre de triangles au-dessus de 1,5 passe de 1 500 à zéro. Ce contrôle concerne les profils des triplets, indépendamment des autres surfaces et des embrasures.

La [projection des étirements](visibilite.py) prend les sept objets de la tour isolés et tire un rayon par centre de pixel, à la définition des vues du comparateur. Les 133, 33 et 812 points au-dessus du seuil sur les vues 19, 20 et 21 respectivement passent à zéro. Les contours signalent une déformation de coordonnées. L’image débruitée et l’éventuelle occultation par un bâtiment voisin peuvent en atténuer la perception.
