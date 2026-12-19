# Refaire les vérifications du croisillon nord

Le dossier V53 contient les scripts d’atelier, les mesures, les vues et les notices. Lancer les contrôles dans une copie pour conserver les fichiers publiés. Le chemin `b` désigne Python 3.11 avec bpy 4.5.17 et NumPy. Les outils sans Blender utilisent un second Python avec NumPy, SciPy, Pillow et ReportLab. Le carnet utilise les polices DejaVu Sans et Liberation Serif. Les scripts du film demandent FFmpeg et FFprobe avec zscale et libx264. Le test du comparateur s’exécute dans Node.js. Les commandes supposent un shell Bash et un dossier courant à la racine du lot décompressé.

## Charger les deux scènes

```bash
python3 telecharger.py
python3 recuperer_extrait.py
export PYTHONPATH="$PWD/Atelier"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
g++ -O3 -fPIC -std=c++17 -fopenmp -shared Atelier/relief.cpp -o relief.so
dst="$PWD/Croisillon/Scenes/Mont-V53.blend"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py
```

Les commandes relisent les fichiers et vérifient les empreintes, les bibliothèques et la position des objets. Le fichier autonome contient 24 éléments de contexte et les 21 objets de la V53. Ses deux chemins de caméra se trouvent dans la scène sous les noms **Visite • Du cloître à la galerie** et **Visite • Les quatre fenêtres**. Les cadres fixes comprennent aussi des cadrages d’étude à utiliser dans le modèle entier. Les bords de l’extrait s’arrêtent aux éléments sélectionnés.

## Mesurer les deux versions

Placer le [script de téléchargement de la V52](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/a21152ccd432303c33ad04d8744e1e698850dbde/Films/Archives/V52/telecharger.py) dans un sous-dossier séparé pour distinguer les deux index. L’exécuter depuis la racine du lot V53 pour partager la bibliothèque Tournage, vérifiée par son empreinte.

```bash
src="$PWD/Cime/Scenes/Mont-V52.blend"
"$b" Atelier/secteur.py "$src" avant
"$b" Atelier/integrer.py "$dst" --atlas
for etat in avant avant-nord apres apres-nord
do
  python3 Atelier/lecture.py "$etat"
done
python3 Atelier/priorites.py
python3 Atelier/axonometrie.py
"$b" Atelier/mesures.py
"$b" Atelier/verifier.py
```

Le nuage de travail est un extrait en centimètres de la dalle IGN 0367-6847. Les axes du Mont sont les axes Lambert-93 après retrait de 367 760 m en est et de 6 846 810 m en nord. Les altitudes restent en NGF-IGN69. Le repère de la nef a son origine à (0,29 m, 0,46 m) dans le plan du Mont. La transformation est donnée par repere.py. Les CSV des points et des rayons emploient les axes de la nef, en mètres. Les positions des caméras emploient les axes du Mont.

- **lidar.csv** retient le premier retour classé bâtiment dans quatre fenêtres spatiales fixes. Les zones 1 à 4 désignent le comble du bras, le comble haut, le bas-côté avec la nef et le mur de la coursière. Les bandes 21 et 22 restent identifiables. Le test calcule la distance euclidienne au triangle le plus proche dans le secteur évalué avec les modificateurs actifs. Cette mesure non signée peut favoriser une couche proche, même invisible. Le nuage et les références ont servi au réglage. Ce contrôle interne ne mesure donc pas la précision absolue et ne valide pas les détails de la pierre.
- **verrieres.csv** identifie la première surface touchée sur 60 rayons par baie haute et 28 rayons à la coursière. L’origine est sur le côté extérieur. Un succès exige un vitrage ou un fer associé dans une tranche comprise entre 25 mm en retrait et 56 mm en avant du vitrage. Les premiers obstacles sont consignés dans les deux versions.
- **volumes.csv** vérifie séparément les volumes orientés des pièces. Le contrôle Blender examine aussi leur topologie et les UV. Ces tests ne démontrent pas l’absence de toute intersection. Les lits d’appui et les supports des couvertures se pénètrent localement pour éviter des jours.
- **nord.json** compte les pixels du matériau photographique de l’objet Abbatiale dans quatre emprises. Les cinq vues orthographiques sont définies dans secteur.py. Un point vu plusieurs fois compte plusieurs fois. Le plan et les huit vues générales du Mont servent à localiser les autres zones visibles dans priorites.csv.
- **controle.json** donne les distances des deux visites et des 2 304 positions du survol d’origine aux nouvelles surfaces. **vol.csv** concerne la prise de vues courte et vérifie en plus les éléments du contexte local.

## Construire une variante

Le fichier V52 reste le parent. Dans une copie de l’atelier, choisir un nouveau chemin de sortie avec le même niveau d’arborescence que la scène publiée. Le fichier de destination doit être absent. La commande recalcule les pièces, les masques, les empreintes et les mesures de construction. Les horodatages et la sérialisation de Blender peuvent modifier le résultat binaire.

```bash
mkdir -p Variante/Scenes
"$b" Atelier/integrer.py "$src" "$PWD/Variante/Scenes/Mont-test.blend"
```

Pour examiner l’état antérieur dans Blender, masquer la collection **V53 • Nef et croisillon nord** en vue et au rendu, puis désactiver le modificateur **V53 • Réservation du croisillon nord** sur **Abbatiale** et **Arcatures du transept • ouest**. Le modificateur et la collection fonctionnent ensemble. La copie locale du fond des arcatures conserve toutes les faces d’origine et le nom du bloc de données lié. La bibliothèque externe reste inchangée.

## Rendus et survol

```bash
cadres="Bras Jonction Baie Flanc Coursiere Angle Retour Traverse Contrejour Diffus Redent Lucarnes Oeil"
"$b" Atelier/epreuves.py "$src" 1120 8 V52 $cadres
"$b" Atelier/epreuves.py "$dst" 1120 8 V53 $cadres
"$b" Atelier/epreuves.py "$dst" 1600 10 Grand Jonction Bras
"$b" Atelier/vol.py
bash Atelier/monter.sh
python3 Atelier/film.py
python3 Atelier/carnet.py
node Atelier/comparer-test.js
```

Le film utilise l’extrait publié, contrôlé par son empreinte avant le tournage. Le script reprend les images déjà calculées dans vol. Lancer le montage dans une copie qui ne contient pas déjà Drone-V53.mp4. Chaque image du film est rendue directement par Cycles. Les photos référencées dans Droits/Croisillon.md sont des repères. Les projections DC sont reproduites avec `python3 Atelier/photogrammetrie.py chemin/vers/Drones-Center.glb` et la bibliothèque relief.so compilée ci-dessus. Le fichier GLB tiers doit provenir de la source citée. Les rendus fixes utilisent un contexte élargi sélectionné dans le Mont entier pour comparer les versions à cadrage et éclairage constants.

## Recouper les deux bandes

Exécuter `python3 Atelier/residus.py` après le calcul de Mesures/lidar.csv. Pour chaque écart V53 dépassant 0,50 m, le tableau residus.csv donne le voisin de l’autre bande le plus proche en plan dans les quatre emprises retenues et la différence d’altitude signée du point moins ce voisin. Les deux dernières colonnes comptent séparément les points de l’autre bande dans un cylindre de rayon 45 cm et dans une sphère de rayon 20 cm. Un voisin peut correspondre à plusieurs lignes. Les codes 1 et 2 indiquent respectivement le bras nord et le comble haut. Les seuils servent à repérer des zones à examiner. Aucune valeur n’est écartée du bilan.
