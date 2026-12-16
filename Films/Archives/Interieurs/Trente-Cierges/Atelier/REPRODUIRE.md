# Atelier de la chapelle des Trente-Cierges

Les scripts écrivent dans le dossier qui contient Atelier. Lancer la reconstruction dans une copie de travail. L’installation Blender de référence est le module Python bpy 4.5.17 sous Python 3.11 avec NumPy 1.26 et Shapely 2.1. Le second environnement Python contient NumPy, Pillow, ezdxf, openpyxl, ReportLab et PyMuPDF. Pour les polices, définir NOTO vers le répertoire des Noto Sans et Noto Serif au format TTF. Le test du lecteur utilise Node 20 ou supérieur.

## Retrouver les données

Le ZIP contient le vestibule nécessaire pour générer la visite sans charger le master. Sa reconstruction depuis le projet complet requiert les bibliothèques de l’abbaye. Le script de restauration et la disposition des dossiers sont décrits dans [LIRE-MOI.md](../LIRE-MOI.md). Les scripts d’édition consultent aussi les dossiers Atlas et Cloitre de l’édition 4dcd6af303736f2bc73beda5986e1fc312b067d9. Utiliser une copie Git du projet contenant ce commit et les deux dossiers voisins du présent atelier.

Depuis Trente-Cierges, donner à B le chemin de l’interpréteur équipé de bpy. Dans l’arborescence complète du dépôt, la racine Git se trouve quatre niveaux plus haut.

```sh
python3 Atelier/sources.py ../../../.. ../Documents-TC
cp ../Atlas/Sondages.csv Sondages-avant.csv
"$B" Atelier/vestibule.py
"$B" Atelier/scene.py
"$B" Atelier/assembler.py
"$B" Atelier/controle.py
"$B" Atelier/sections.py
```

Le script sources.py lit les identifiants Git des sources, télécharge les pièces par HTTPS et vérifie chaque objet. Le texte des pages 479 et 480 du [tome II de Gout](https://archive.org/details/lemontsaintmiche02gout) complète les planches. Aucun redressement local ne déplace la colonne. Le repère de construction suit la transformation TC vers HT consignée dans Sections.json. Les trois plans, recalés sur les appuis de l’atlas, sont rééchantillonnés à 80 pixels par mètre de maquette.

Pour refaire uniquement la visite, conserver Vestibule.blend et lancer scene.py, puis controle.py avec --visite. Les objets copiés de la scène 00 sont limités au vestibule, à ses volées et au vantail. Le master est produit par une autre exécution. La porte ouverte remplace le vantail dans une copie de sa collection de scène 00.

## Fabriquer le carnet et la visite

```sh
"$B" Atelier/rendus.py 1344 26 Rendus 01 07
"$B" Atelier/rendus.py 1120 17 Rendus 04 02 08 03 05 10 09 06
python3 Atelier/dossier.py ../Documents-TC ../Atlas ../Cloitre
python3 Atelier/inventaire.py ../Cloitre
python3 Atelier/carnet.py
python3 Atelier/lecteur.py
node Atelier/test.cjs
```

Le projet Blender est réglé à 2 560 × 1 440, 192 échantillons adaptatifs et débruitage. Le carnet utilise les épreuves Cycles de lecture indiquées ci-dessus. La trajectoire est enregistrée dans Blender et en CSV. Les images fixes et la trajectoire ne constituent pas un film encodé. Les courbes sont calculées pour 24 i/s.

Les coupes intersectent les triangles de la visite avant biseaux. Les coordonnées des DXF sont en mètres dans le repère TC. Les dessins Plan et Sol représentent XY, Colonne et Baie représentent YZ, Passage et Abside représentent XZ. Les calques TC_00 à TC_07 reprennent le numéro de la collection Blender. Le fichier Plan.dxf contient en plus la trajectoire en projection horizontale.

Les empreintes de l’édition publiée vérifient les fichiers distribués. Des sauvegardes Blender régénérées, les dates et les métadonnées d’export peuvent donner des empreintes différentes. En cas de modification, comparer les cotes, la trajectoire, les plans et les rapports d’essai.

Code du projet sous GPL-3.0-or-later. Voir les crédits et conditions de réutilisation dans le dossier de la salle.
