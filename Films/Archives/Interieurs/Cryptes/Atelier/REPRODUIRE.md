# Reconstituer la scène 24

Travailler dans une copie du projet avec un volume libre pour les calculs. Les six bibliothèques du master sont listées dans LIRE-MOI.md. L’édition a été créée avec le module Python bpy 4.5.17 LTS, NumPy, SciPy, Shapely 2.1 et Pillow. Les documents font également appel à Python 3.11, openpyxl, ReportLab, PyMuPDF et aux fontes Noto Sans et Serif. Le test de syntaxe du lecteur utilise Node.js. Le module zstandard permet de recompresser les fichiers Blender.

Depuis la copie du dossier Cryptes, utiliser un environnement Python contenant ces dépendances. Choisir des noms de sortie libres. Les noms ci-dessous supposent un dossier de génération ne contenant aucun des deux fichiers Blender.

```sh
mkdir -p Calculs Rendus
python Atelier/assembler.py --sortie Calculs/maitre.blend --liens . --examen
python Atelier/compacter.py Calculs/maitre.blend Mont-Saint-Michel-Cryptes.blend
python Atelier/extraire.py Mont-Saint-Michel-Cryptes.blend Calculs/visite.blend
python Atelier/compacter.py Calculs/visite.blend Visite-des-cryptes.blend
python Atelier/controle.py Mont-Saint-Michel-Cryptes.blend --trajet Trajectoire.csv > Controle-master.txt
python Atelier/controle_visite.py Visite-des-cryptes.blend Trajectoire.csv > Controle-visite.txt
python Atelier/coupe.py Visite-des-cryptes.blend Coupe.json
```

Le paramètre `--liens .` prépare les liens pour le dossier final. La copie du master dans Calculs doit donc passer au niveau supérieur pour être rouverte. L’examen rapide intégré à l’assemblage couvre les 76 premières secondes et une seconde de recouvrement. Les contrôles après réouverture couvrent l’ensemble du parcours.

Les vues précédées du signe plus sont calculées à 1 024 pixels de large avec 15 échantillons. Les autres utilisent la largeur et le nombre d’échantillons donnés en paramètres.

```sh
python Atelier/rendus.py Visite-des-cryptes.blend Rendus 576 7 1 +136 210 305 +391 454 570 638 742 +846 1021 1123 1193 +1322 1408 1521 1600 1675 1736 1825
python Atelier/sources.py
python Atelier/inventaire.py
python Atelier/lecteur.py
python Atelier/carnet.py
python Atelier/verification.py > Controle-dossier.txt
```

Les registres s’appuient sur les dossiers Saint-Martin, Degre-nord-sud et Merveille et sur les deux extraits distribués dans Sources. Les seuils et positions du registre sont des repères de la maquette. Pour une variante de construction, refaire le calage et actualiser les légendes et les valeurs du carnet avant de générer les documents.
