# Reprendre la scène 25

Les scripts ont été exécutés avec Python 3.11 et le module bpy 4.5.17 LTS. Utiliser aussi NumPy, SciPy, Shapely 2.1, Pillow, zstandard, openpyxl, ReportLab, PyMuPDF et les polices Noto Sans et Serif. La vérification du JavaScript utilise Node.js.

Préparer un répertoire de calcul avec des noms de sortie disponibles. Y copier Atelier, les deux extraits de plans dans Sources et les notices de licence. Préserver les chemins vers les sept bibliothèques de LIRE-MOI.md. Les vues précédentes, les trajectoires et leurs légendes proviennent des dossiers voisins Cryptes et Merveille. Le manifeste et les aperçus des photographies sont sous Mont-Saint-Michel/Traverse/References/photos. Les noms de fichiers utilisent UTF-8. Pour l’exécution locale, remplacer python par l’interpréteur associé à chaque environnement.

## Assemblage et contrôles

Depuis le répertoire de calcul Hotes, exécuter les opérations ci-dessous. L’assemblage lit les scènes de Cryptes et lie leurs ressources. Le master doit se retrouver au niveau du répertoire Hotes pour rouvrir les bibliothèques. Le paramètre --liens prépare ces chemins avant la compression. Les deux fichiers temporaires dans Calculs peuvent aussi être créés sur un autre volume.

```sh
mkdir -p Calculs Rendus
python Atelier/assembler.py --sortie Calculs/maitre.blend --liens . --examen
python Atelier/compacter.py Calculs/maitre.blend Mont-Saint-Michel-Hotes.blend
python Atelier/extraire.py Mont-Saint-Michel-Hotes.blend Calculs/visite.blend
python Atelier/compacter.py Calculs/visite.blend Visite-des-Hotes.blend
python Atelier/controle.py Mont-Saint-Michel-Hotes.blend --trajet Trajectoire.csv > Controle-master.txt
python Atelier/controle_visite.py Visite-des-Hotes.blend Trajectoire.csv > Controle-visite.txt
python Atelier/coupe.py Visite-des-Hotes.blend Coupe.json
```

Le contrôle intégré avec --examen vérifie les 66 premières secondes et une seconde de recouvrement. Après réouverture des fichiers, les contrôles utilisent trois secteurs avec recouvrement. Les numéros imprimés dans le journal sont locaux à chaque secteur. Le numéro du premier secteur est celui de la scène 25, le deuxième reprend la numérotation de la scène 24 et le troisième celle de la scène 23.

## Sources et cadrages

Les deux extraits de plans ont été préparés sur les fichiers originaux identifiés dans References.csv. Conserver leur orientation.

```sh
convert "$GOUT392" -rotate 180 -crop 808x556+1265+419 +repage -quality 94 Sources/Gout-1910.jpg
convert "$CORROYER16" -rotate 90 -crop 745x680+1478+337 +repage -quality 94 Sources/Corroyer-1877.jpg
python Atelier/sources.py
python Atelier/calage.py
python Atelier/frontal.py Visite-des-Hotes.blend Comparaison-H031.jpg
python Atelier/rendus.py Visite-des-Hotes.blend Rendus 576 7 +1 +303 +641 +1068 +1218 55 132 222 399 478 547 606 727 814 884 944 1004 1138 1372 1512 1585
```

Calage-H031.csv donne des projections en pixels à la résolution de l’aperçu. Les images marquées du signe plus sont calculées à 1 024 pixels de largeur et quinze échantillons. Les autres suivent la largeur et le nombre d’échantillons donnés à la commande. La comparaison est un tirage séparé à 800 × 534 et douze échantillons.

## Édition

```sh
python Atelier/inventaire.py
python Atelier/lecteur.py
python Atelier/carnet.py
python Atelier/verification.py > Controle-dossier.txt
node Atelier/test_lecteur.cjs
```

Le lecteur incorpore les images lors de la génération et peut ensuite être consulté hors ligne. Les photos H017 et H031 restent créditées à Jorge Láscar, Wikimedia Commons, CC BY 2.0. Les variantes des vantaux, du refend et de la galerie sont portées par les scripts ouvrage.py, assembler.py et lumiere.py. Les anciennes bibliothèques sont lues sans modification.
