# Reproduire le contrôle des infirmeries

Partir d’une copie du dossier V55 extrait de `Mont-V55-Atelier.zip`. Les programmes régénèrent les fiches de mesure. La variable `b` ci-dessous désigne le Python 3.11 muni de bpy 4.5.17 et NumPy. Prévoir aussi Python avec NumPy, SciPy, Pillow et ReportLab, les polices DejaVu Sans et Liberation Serif, Bash, g++, Node et FFmpeg avec zscale et libx264.

## Scènes

```bash
export PYTHONPATH="$PWD/Atelier"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
g++ -O3 -fPIC -std=c++17 -fopenmp -shared Atelier/relief.cpp -o relief.so
python3 telecharger.py
python3 recuperer_extrait.py
dst="$PWD/Poulain/Scenes/Mont-V55.blend"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py
```

La branche de travail contient la scène intégrale en blocs. La bibliothèque partagée est contrôlée à la lecture. Le fichier autonome contient 26 objets ajoutés, 19 objets de contexte, 14 images incorporées, 12 caméras fixes et deux visites animées. Il se limite aux abords immédiats des infirmeries. Pour apprécier le pied des murs, les alentours de la voie, le sol, les arbustes occidentaux et les limites des toits, utiliser la scène intégrale.

## Mesures et référence

Récupérer le [script de V54](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/8be694955b647f32ed0e8cf576ff8515ec431cfa/Films/Archives/V54/telecharger.py) sous `V54/telecharger.py` dans ce dossier. Le lancer depuis la racine de l’atelier pour réutiliser la même bibliothèque.

```bash
python3 V54/telecharger.py
src="$PWD/Terrasse/Scenes/Mont-V54.blend"
"$b" Atelier/secteur.py "$src" avant
"$b" Atelier/integrer.py "$dst" --atlas
for etat in avant avant-poulain apres apres-poulain
do
    python3 Atelier/lecture.py "$etat"
done
python3 Atelier/priorites.py
python3 Atelier/axonometrie.py
"$b" Atelier/mesures.py
"$b" Atelier/coutures.py
"$b" Atelier/verifier.py
```

Les coordonnées locales suivent la nef. La profondeur sud d vaut −y. Les altitudes sont en mètres NGF. Les données de terrain sont dans `ign.npz` et l’affectation des objets d’origine dans `v46.json`. Les classes 6 et 1 font l’objet de distances 3D au triangle le plus proche en excluant terrain et plantations. La classe 2 mesure la hauteur signée de la première surface solide sous une visée verticale. La comparaison prend les valeurs absolues. Les trois populations utilisent des emprises fixes détaillées dans `mesures.py`. Les points ont aussi servi au réglage.

Les quatre séries de `coutures.csv` portent sur le mur, le piédroit, la loge et la joue en retrait. Les trois premières regardent vers le nord. La dernière regarde vers l’est et enregistre l’abscisse au contact. Le pas frontal est de 5 cm, celui du retour de 3,4 cm en profondeur et de 3,8 cm en hauteur. Les sondes de fenêtres sont lancées à 2,046 m de la façade dans `baies.csv` et à 1,8 cm dans `seuils.csv`. Une sonde interceptée par un contrefort est comptée séparément d’une arrivée au vitrage ou à la grille.

`priorites.py` compte les pixels des matériaux photographiques de l’ancien objet « Tribunes et bâtiments monastiques » dans cinq directions rapprochées et inventorie les restes du relevé sur neuf vues générales. Les pixels peuvent recouvrir plusieurs fois le même morceau. Les proportions dépendent du cadrage. Elles ne mesurent aucune superficie réelle. Les axonométries isolent les pièces du site principal.

## Régénérer le secteur ou le neutraliser

Pour reconstruire une variante, exécuter `"$b" Atelier/integrer.py "$src" "$PWD/Poulain/Scenes/Variante.blend"` en choisissant un fichier de destination absent. Les chemins relatifs supposent le même niveau d’arborescence que ci-dessus. Les manifestes de la copie de travail doivent ensuite correspondre à la variante. Pour en faire un extrait, mettre à l’écart le précédent et lancer `"$b" Atelier/extrait.py "$PWD/Poulain/Scenes/Variante.blend"` puis `sha256sum Poulain-V55.blend >Mesures/extrait.sha256`.

Pour retrouver l’état antérieur du secteur, masquer la collection V55, neutraliser exclusivement les modificateurs « V55 • Dégagement des infirmeries » dans le viewport et au rendu, puis remettre à zéro la clé « V55 • Lit des moellons de pente » du terrain. Les autres couches conservent leurs réglages. Les faces d’origine restent présentes dans les maillages.

## Vues et film

```bash
"$b" Atelier/epreuves.py "$src" 1040 6 V54
"$b" Atelier/epreuves.py "$dst" 1040 6 V55
"$b" Atelier/epreuves.py "$dst" 1560 10 Grand Infirmeries Lancettes
"$b" Atelier/vol.py
bash Atelier/monter.sh
python3 Atelier/film.py
python3 Atelier/carnet.py
node Atelier/comparer-test.js
```

Les vues fixes utilisent les mêmes objets de contexte à l’image 398 dans les deux versions. Les deux plans du film sont calculés à partir de l’extrait autonome. Prévoir un dossier `vol` sans images si le parcours change et une destination sans MP4 existant. Le film comprend une coupe à 3 secondes. Les deux caméras animées de l’extrait donnent une variante lente du parcours.

Pour reconstruire les quatre projections de référence, lancer `python3 Atelier/photogrammetrie.py chemin/vers/Drones-Center.glb` avec le modèle cité dans [les sources de la restitution](../Droits/Poulain.md). Ces projections distinguent les observations de la mission de 2022 de la modélisation nouvelle.
