# Reconstruire le raccord V05–06

### Consulter l’édition livrée

Le PDF, les 17 épreuves, les références et le lecteur se consultent indépendamment du master. La version autonome de la visite et la version liée se téléchargent séparément. Dans une copie complète de `Films/Archives/Interieurs`, exécuter `python3 restaurer_visite.py` pour vérifier les dépendances et reconstituer la bibliothèque Notre-Dame. Depuis `Cloitre`, la commande `sha256sum -c SHA256SUMS` vérifie l’édition avec ses deux fichiers Blender. Les sommes décrivent les fichiers publiés. Les dates, les chemins de contrôle et les calculs de rendu peuvent changer lors d’une nouvelle fabrication.

### Préparer le chantier

Travailler sur une copie avec les dossiers voisins `Refectoire`, `Hotes`, `Cryptes` et `Merveille`, leurs scripts, leurs rendus et les bibliothèques restaurées. Le script de restauration seul fournit les fichiers Blender. Le montage éditorial utilise aussi les fichiers du dépôt. Le registre des photographies et ses aperçus sont sous `Traverse/References/photos` à la racine du dépôt, ou sous `Mont-Saint-Michel/Traverse/References/photos` à côté des dossiers de salles.

Dans les commandes ci-dessous, `python` désigne un environnement Python 3.11 avec bpy 4.5.17, NumPy, SciPy et Shapely 2.1. `python3` désigne Python 3.11 ou 3.12 avec zstandard, Pillow, ReportLab, openpyxl, PyMuPDF et ezdxf. Les deux peuvent désigner le même environnement. Installer Node.js pour les essais du lecteur et les polices Noto Sans Regular, Bold, Italic et Noto Serif Regular. La variable NOTO indique le répertoire des fichiers TTF.

### Générer les scènes

Partir de la copie de `Cloitre` contenant les scripts et les crédits. Garder les deux fichiers Blender publiés hors de cette copie et créer des dossiers de sortie vides. Les sorties de compression doivent être libres. Les chemins de bibliothèque sont calculés depuis le dossier final. Les intermédiaires de `Calculs` ne sont pas destinés à être ouverts directement.

```sh
set -e
export PYTHONDONTWRITEBYTECODE=1
mkdir -p Calculs Sources Rendus
python Atelier/assembler.py --sortie Calculs/maitre.blend --liens . --examen
python3 Atelier/compacter.py Calculs/maitre.blend Mont-Saint-Michel-Cloitre.blend
python Atelier/extraire.py Mont-Saint-Michel-Cloitre.blend Calculs/visite.blend
python3 Atelier/compacter.py Calculs/visite.blend Visite-du-Cloitre.blend
python Atelier/controle.py Mont-Saint-Michel-Cloitre.blend --trajet Trajectoire.csv > Controle-master.txt
python Atelier/controle_visite.py Visite-du-Cloitre.blend Trajectoire.csv > Controle-visite.txt
python Atelier/coupe.py Visite-du-Cloitre.blend Coupe.json
```

### Éditer le carnet et la visite

```sh
python Atelier/rendus.py Visite-du-Cloitre.blend Rendus 576 7 +217 +397 +65 +529 1 145 313 441 481 625 769 889 961 1069 1153 1213 1297
python3 Atelier/sources.py
python3 Atelier/inventaire.py
python3 Atelier/plans.py
python3 Atelier/planches.py
python3 Atelier/carnet.py
python3 Atelier/lecteur.py
node Atelier/test_lecteur.cjs
python3 Atelier/verification.py > Controle-dossier.txt
```

Les numéros préfixés de + produisent les quatre épreuves de 1 024 × 576 pixels. La sortie de production reste réglée dans le fichier Blender. Le lecteur est assemblé à partir des 17 images et de 88 vues existantes. Les plans des étapes 2 à 7 et les poses sont comparés avec les archives des parcours précédents.

Les plans de coupe sont définis dans `coupe.py`. Les coordonnées des deux coupes sont reprises dans `plans.py`, `planches.py`, `carnet.py`, `lecteur.py` et les contrôles. Si la position du portail change, recalculer les intersections, les abscisses de contrôle et les légendes cotées. Vérifier les rayons de dégagement, les raccords du pavement et la reprise à l’image 1 297 avant de renouveler les empreintes et le paquet de travail.
