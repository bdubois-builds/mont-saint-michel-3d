# Reproduire le contrôle des éperons

Les commandes partent du dossier extrait de Mont-V54-Atelier.zip. Travailler dans une copie car les contrôles réécrivent leurs fichiers de mesure. La variable `b` désigne l’exécutable Python 3.11 équipé de bpy 4.5.17 et de NumPy. Les autres programmes utilisent Python avec NumPy, SciPy, Pillow et ReportLab, les polices DejaVu Sans et Liberation Serif, Bash, g++, Node et FFmpeg avec zscale et libx264.

## Retrouver les deux scènes

```bash
export PYTHONPATH="$PWD/Atelier"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
g++ -O3 -fPIC -std=c++17 -fopenmp -shared Atelier/relief.cpp -o relief.so
python3 telecharger.py
python3 recuperer_extrait.py
dst="$PWD/Terrasse/Scenes/Mont-V54.blend"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py
```

Le téléchargement complet partage la bibliothèque Tournage avec les versions précédentes et vérifie son empreinte. L’extrait autonome contient 19 objets V54, 28 objets de contexte, les 19 images liées aux matériaux, 16 caméras fixes et deux visites animées de quinze secondes. Les limites visibles en dehors du secteur sont celles d’un extrait.

## Comparer les mesures

Enregistrer le [script de la V53](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/772f3f04d6a164535d82a944b51dc69331b3cad6/Films/Archives/V53/telecharger.py) sous `V53/telecharger.py` dans ce dossier puis le lancer sans changer de répertoire de travail.

```bash
python3 V53/telecharger.py
src="$PWD/Croisillon/Scenes/Mont-V53.blend"
"$b" Atelier/secteur.py "$src" avant
"$b" Atelier/integrer.py "$dst" --atlas
for etat in avant avant-ouest apres apres-ouest
do
    python3 Atelier/lecture.py "$etat"
done
python3 Atelier/priorites.py
python3 Atelier/axonometrie.py
"$b" Atelier/mesures.py
"$b" Atelier/coutures.py
"$b" Atelier/verifier.py
```

### Repères et limites

Le fichier ign.npz conserve les coordonnées en centimètres après translation Lambert-93 de 367 760 m en est et de 6 846 810 m en nord. Les altitudes sont en NGF-IGN69. Les caméras utilisent les axes du Mont, en mètres. Les points de lidar.csv sont en mètres dans le repère de la nef défini par repere.py. La transformation de taille.py fait croître u vers l’ouest et v vers le nord avec un léger biais d’axe. Les murs du palier emploient un second repère oblique.

- **lidar.csv** retient les premiers retours des classes 6 et 1 dans cinq fenêtres. Dans l’ordre viennent le grand éperon, le petit renfort, la courtine, le retour oblique et le mur du palier. Le petit renfort ne comporte aucun écho de classe 6 dans cette sélection. La classe 1 reste distincte du bâtiment. Les bandes de vol sont conservées. La distance est non signée vers le triangle construit le plus proche dans le secteur, hors terrain et végétation. Une couche proche peut diminuer la distance sans être visible. Le même nuage a servi au réglage.
- **sol.csv** porte sur les premiers retours de classe 2 situés au pied du mur. La cote de la surface de terrain est mesurée verticalement et comparée à l’altitude des points. L’échantillon ne couvre pas l’ensemble de la pente.
- **baies.csv** décrit 48 rayons horizontaux par baie. Un résultat positif exige de toucher en premier une matière de fermeture entre 55 mm et 525 mm de retrait. Les 18 rayons bas du volet sont interceptés par la couverture, comme l’indique la colonne du premier objet.
- **coutures.csv** balaie 157 colonnes et 204 lignes tous les 5 et 10 cm entre les deux renforts. Le premier obstacle est enregistré sur une profondeur de 8,257 m. Les rayons partent de u = 70 m. Le contrôle ne voit ni les recouvrements internes ni les vides plus fins que le pas.
- **ouest.json** compte les pixels du matériau de relevé des Tribunes dans deux emprises sur cinq projections. Un même pan peut contribuer dans plusieurs vues. Les limites figurent dans priorites.py. **priorites.csv** classe les autres secteurs observés dans neuf projections du Mont.
- **volumes.csv** dénombre les composants fermés et orientés de chaque objet, y compris les petites pièces du lierre. La vérification de chaque volume ne détecte pas les pénétrations entre pièces. **controle.json** mesure les distances des parcours au nouveau lot. Le fichier **vol.csv** couvre le survol court dans son contexte local.

## Construire une variante

Le parent doit correspondre à l’empreinte V53 inscrite dans integrer.py. Le calcul ajoute les ouvrages, les masques de faces et trois clés relatives. Pour examiner la version antérieure sur une copie, masquer la collection V54, désactiver les six modificateurs « Réserve du front occidental » et ramener les trois clés « Assise du rocher occidental » à zéro. Laisser actives les clés des étapes précédentes.

```bash
mkdir -p Variante/Scenes
"$b" Atelier/integrer.py "$src" "$PWD/Variante/Scenes/Mont-test.blend"
"$b" Atelier/extrait.py "$PWD/Variante/Scenes/Mont-test.blend"
sha256sum Terrasse-V54.blend > Mesures/extrait.sha256
```

Ces opérations recalculent les empreintes de la copie. Une nouvelle sérialisation Blender peut changer les octets du fichier. Pour contrôler une variante, reprendre le bloc des mesures avec le bon chemin de destination. Conserver l’extrait publié dans le dossier d’origine.

## Refaire les rendus

```bash
cadres="Eperon Courtine Sud Appuis Verrieres Archeres Glacis Fruit Tuyaux Ressaut Raccord Soir Volet Seuil"
"$b" Atelier/epreuves.py "$src" 1072 7 V53 $cadres
"$b" Atelier/epreuves.py "$dst" 1072 7 V54 $cadres
"$b" Atelier/epreuves.py "$dst" 1560 10 Grand Courtine Eperon
"$b" Atelier/vol.py
bash Atelier/monter.sh
python3 Atelier/film.py
python3 Atelier/carnet.py
node Atelier/comparer-test.js
```

Le film utilise l’extrait et reprend trois objets du maître pour fermer le fond dans la profondeur de la galerie. Le montage exige une destination sans film existant. Utiliser un dossier vol vide en cas de changement de caméra ou de scène. Le tournage reprend les images déjà calculées. Les 144 images sont rendues dans Cycles à deux échantillons avec débruitage. Ce réglage rapide peut lisser les joints ou produire du scintillement. Les vues fixes utilisent une sélection élargie du modèle, à éclairage et cadrage communs.

Pour recalculer les huit projections DC, exécuter `python3 Atelier/photogrammetrie.py chemin/vers/Drones-Center.glb` avec le modèle tiers référencé dans [les sources de l’étude](../Droits/Terrasse.md). Les photographies du catalogue restent des références de lecture.

