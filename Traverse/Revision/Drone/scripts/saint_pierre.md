# Saint-Pierre, portail et parvis

## Photographie 141

La vue rapprochée montre deux fenêtres rectangulaires avec des losanges de plomb et une grille en avant du vitrage. Le modèle plaçait à cet endroit une baie cintrée sous un pignon de granit. Le mur a été repris dans le maillage de la nef, avec deux embrasures de 62 cm de largeur libre et 1,35 m de hauteur. Les jouées, le meneau et le linteau encadrent les grilles en fer. Le verre gris en retrait utilise une copie locale du matériau, avec un reflet atténué. Un fond sombre ferme chaque embrasure. Le panneau sous les baies reprend la disposition générale des feuilles. Le texte est omis.

Le toit de l’aile s’achève désormais par une croupe en ardoise. Les arêtiers, l’égout et le couvre-joint suivent la nouvelle pente. Le type de terminaison, le recul du faîte et les cotes sont interprétés à partir de la vue partielle. La statue et la position des vantaux restent celles du projet. Le vantail de droite est ouvert sur la photographie 144 et fermé dans la maquette.

## Photographie 144

La volée rejoint la rive du piédestal sur une largeur de 3,336 m. Les six marches en pierre taillée recouvrent la volée étroite d’origine. Leur giron est de 24,5 cm entre nez et la hauteur entre marches est de 16,1 cm. Un masque local retire les dix faces du muret court qui coupait la volée devant le piédestal. Le muret opposé est maintenu. Seize sommets du terrain sont abaissés sous le dallage et le bâtiment pour supprimer la bosse qui occultait la base du mur à gauche. Le pavage du réseau public et le passage voûté restent inchangés.

## Vérifications locales dans Blender 4.5

- Sur les objets chargés du secteur, deux grilles de rayons normaux au mur au pas de 1 cm touchent le verre 4 822 fois et le fer 3 352 fois par baie. Aucun rayon de ces grilles ne touche le fond ni le mur. Ces sondes vérifient la géométrie des vitrages.
- Dix coupes de 62 points espacés de 2 cm sondent le sol depuis 25,90 m d’altitude sur un couloir de 1,22 m, entre le pavage et le seuil. Les niveaux rencontrés passent du palier vers 22,85 m au seuil de 23,795 m. Huit profils longitudinaux espacés transversalement sur la volée, dont trois devant le piédestal, donnent un écart maximal de 17,4 cm entre sondes distantes de 3 mm. Le contrôle porte sur les surfaces modélisées, sans simulation de personnage.
- Le nouvel objet contient 1 020 faces, puis 3 852 après chanfrein. Aucune arête ouverte ni face d’aire géométrique ou UV nulle sur cet objet. La nef conserve ses 84 arêtes non-manifold préexistantes, sans dégénérescence UV détectée. La reprise réutilise les quatre arêtes d’origine du mur et ferme chaque tableau en profondeur.

## Marche sur la volée corrigée

La simulation sur la grille précédente signalait 126 obstacles et 136 appuis trop bas ou absents. Les marches élargies et le nouveau dallage ne correspondaient plus à l’altitude du sol enregistrée dans le bourg. Le script `parvis.py` projette les points du voisinage sur les triangles évalués de la scène finale. Le rayon part de 24,15 m et va jusqu’à 21,25 m. Le code ne modifie que la hauteur du sol quand elle diffère de 3 mm ou plus, en conservant les deux niveaux éventuels et l’étiquette de lieu de chaque case.

La nouvelle grille de la livraison, `scripts/bourg.npz`, corrige 1 091 hauteurs sur le pourtour du parvis. Chaque modification est documentée dans `mesures/parvis.json`. Aucun emplacement de visite n’a été supprimé. Le secteur de contrôle autour de la volée conserve 2 666 cases accessibles dans un même ensemble connexe par les quatre voisins avec un ressaut de moins de 235 mm. Le tracé guidé passe à l’écart du parvis.

Le test étendu de Traverse sur cette grille et la nouvelle scène retrouve un sol et aucun obstacle sur les 2 733 080 points. Il examine les objets directement puis les instances. Les deux itinéraires passent dans les deux sens et les 27 départs trouvent un appui. Les volumes de contact restent ceux du projet. Ce contrôle sur grille ne couvre pas tous les déplacements continus possibles entre les cases.
