# La salle des Chevaliers

## Ouvrir la salle

**Salle-des-Chevaliers.blend** est autonome. Ouvrir le fichier dans Blender 4.5 LTS. La scène démarre à hauteur de visiteur devant la cheminée du nord. Appuyer sur **F12** pour calculer l’image en lumière de fin de journée avec Cycles. La vue de travail en mode solide masque l’éclairage de rendu.

Les treize caméras se trouvent dans la collection **09 • Points de vue**. Pour changer de cadrage, sélectionner la caméra dans l’arborescence puis appuyer sur **Ctrl + 0 du pavé numérique** dans la vue 3D. Sans pavé numérique, chercher « Définir l’objet actif comme caméra » avec F3. La touche Début recadre l’ensemble depuis la vue libre. La collection principale se nomme **Salle des Chevaliers**. Son repère commun place les murs, les caméras et les sources de lumière dans le système de coordonnées du film.

| Caméra | Vue |
|---|---|
| 01 | La cheminée et le grand jour |
| 02 | L’axe de la grande baie ouest |
| 03 | La vue haute au droit de la galerie sud |
| 04 | La cheminée orientale, vue de trois quarts |
| 05 | Les clefs et le dessin des ogives |
| 06 | La montée au passage sud |
| 07 | Les crochets d’un chapiteau |
| 08 | La perspective à l’est |
| 09 | La lancette du troisième vaisseau |
| 10 | Le bas-côté nord |
| 11 | Les départs d’ogives sur les petits culots |
| 12 | Le passage en biais vers la porte haute |
| 13 | Les nervures et les verrières |

Le dossier **Rendus** contient six images de contrôle. Les vues 01, 03 et 09 sont calculées en 1 200 × 750 à 12 échantillons et les détails en 832 × 520 à 7 échantillons, avec débruitage. Les réglages de la scène pour une image finale sont de 2 400 × 1 500 à 256 échantillons maximum, avec échantillonnage adaptatif. Les images sont des calculs de la scène autonome.

## Raccord au Mont

**Mont-et-Chevaliers.blend** contient une copie éditable de la salle. Il charge le décor d’origine par un lien relatif vers **../Tournage/Traverse-Tournage.blend**. Conserver les deux dossiers Chevaliers et Tournage côte à côte. Le fichier de tournage ne fait pas partie de l’archive de la salle. Si l’ancien projet est ailleurs, utiliser Fichier → Données externes → Rechercher les fichiers manquants et indiquer son dossier, puis rouvrir la scène.

Le décor de référence porte l’empreinte SHA-256 suivante.

    56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5

Le fichier lié présente la maquette dans son contexte architectural. L’éclairage de la scène autonome est la référence pour l’intérieur. La version liée charge aussi les objets d’éclairage du Mont. Seul le doublage plein derrière les baies nord est remplacé localement. Les retours, le bandeau, les contreforts et les vitrages visibles depuis l’extérieur sont conservés. Les verres intérieurs, leur faible transmission et les sources diffuses simulent la lumière de la baie. Les vitrages ne donnent pas une vue continue du paysage extérieur. Les vantaux ferment le volume et les pièces attenantes ne sont pas prolongées. Le fichier de tournage, son montage, ses trajectoires et sa navigation d’origine sont inchangés.

## Repères et hypothèses

La salle occupe le niveau sous le cloître, au-dessus du cellier. Le plan est construit d’après les figures 16, 59, 63 et 65 d’Édouard Corroyer, [Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877](https://archive.org/details/descriptiondelab00corr). Le dossier photographique du projet sert à restituer l’état visible aujourd’hui. **References.csv** répertorie 35 documents de travail avec leurs auteurs et licences. La planche ancienne et plusieurs vues proches y figurent. Le PDF met en regard trois clichés et des cadrages Blender voisins. Les liens des photographies et des licences sont cliquables.

- Les sept travées nord reprennent les axes du décor 3D. Le sol se situe à la cote 70,35 m du projet, dans un repère tourné d’environ 5,94° autour de la verticale. La longueur intérieure modélisée est d’environ 26,8 m.
- Les trois files comptent six, six et trois piles libres. Les fûts mesurent 0,73 m de diamètre. Les tailloirs culminent à 4,09 m. Les 25 croisées couvrent les trois vaisseaux continus et les quatre travées du passage sud.
- La voûte atteint 7,29 m, avec la sous-face des clefs sculptées à environ 6,96 m. Deux cheminées s’élèvent entre les fenêtres. Le passage en biais est surélevé de 1,86 m.
- Les matériaux sont procéduraux. Le pavage, les joints, le quadrillage des verres, les claveaux et les ferronneries ont du relief géométrique. Les collections 07 et 08 séparent le jour des baies des lumières d’appoint.
- Ces cotes sont des estimations tirées de la documentation et du modèle existant. Les trois variantes de feuillages, l’appareil de pierre, les menuiseries, le détail des cheminées et le nombre de marches sont interprétés. Les installations temporaires et les visiteurs sont omis. Cette restitution est destinée à l’image.

## Atelier de reconstruction

Les commandes suivantes sont à lancer depuis le dossier Chevaliers avec Blender 4.5 LTS. La première reconstruit le fichier autonome et la deuxième actualise sa copie dans le décor lié. Les exécuter sur une copie de travail si la scène a été retouchée à la main.

    blender -b --factory-startup --python-exit-code 1 -P Atelier/construire.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/raccorder.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/controle.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 1200 12 Rendus 1 3 9
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 832 7 Rendus 6 13 7

Pour incorporer la salle directement dans une nouvelle copie complète du fichier de tournage, le script accepte deux chemins. La sortie doit être un nouveau fichier. Ce mode conserve la caméra et la lumière configurées dans le projet de tournage.

    blender -b --factory-startup --python-exit-code 1 -P Atelier/raccorder.py -- ../Tournage/Traverse-Tournage.blend ../Mont-avec-salle.blend

Le script **plan.py** produit le PDF avec Python, ReportLab, les polices Noto Sans et Noto Serif et le fonds d’aperçus du projet. Les modèles 3D sont indépendants de ce fonds. Les résultats de la vérification sur les deux fichiers livrés figurent dans **Controle.txt**.

## Crédits

Mont-Saint-Michel — La Traversée. Ajout de la salle des Chevaliers. Géométrie, documentation et rendus originaux sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Scripts sous GPL-3.0-or-later. Les photographies de Ptyx et de John Samuel reproduites dans le PDF restent sous CC BY-SA 4.0. Pour les crédits du décor lié, consulter Credits-modele.md et Licences-modele.md.
