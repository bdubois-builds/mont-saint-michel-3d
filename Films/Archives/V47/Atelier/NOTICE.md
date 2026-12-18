# Refaire les calculs

Ces outils ont été exécutés depuis la racine V47, sous Linux avec Python 3.11, le module bpy 4.5.17, NumPy, SciPy, Shapely 2.1 et Pillow. Prévoir un compilateur C++17 avec OpenMP. Le PDF demande ReportLab et les polices DejaVu, le test du comparateur utilise Node.js. Travailler dans une copie dédiée pour préserver les mesures livrées.

## Matériaux et géométrie

`maille.py` reprend les outils de la tour Boucle (PR 40). `pierre.py` définit les repères des deux maçonneries, les UV, les biseaux, les joints et l’élimination des faces identiques. `terrasses.py` bâtit les deux soutènements, le dégagement sous les arcades et les degrés des logis. `talus.py` répartit les blocs de granite et génère les houppiers, les branches et les feuilles en volume. Les matériaux réutilisent la palette des versions antérieures. `ensemble.py` applique deux masques locaux et une clé de forme au sol. La graine aléatoire est fixée dans `pierre.py`.

Le lecteur `telecharger.py` reconstitue la V47 officielle. Pour rebâtir cette étape, partir de la [V46](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/415d6ca382299c25f0f29bb7eddd1bd32b237fd6/Films/Archives/V46). Lancer son propre script de téléchargement dans un dossier de travail, en dehors de l’atelier actuel. Conserver la bibliothèque de tournage à la bonne profondeur relative. La reconstruction refuse d’écraser une scène. Blender peut produire des binaires différents d’une session à l’autre. Le SHA-256 du master livré figure dans Mesures.

```sh
export PYTHONPATH="$PWD/Atelier"
export OPENBLAS_NUM_THREADS=1
source46=/chemin/du/travail/Cours/Scenes/Mont-V46.blend
resultat=/chemin/du/travail/Relief/Scenes/Mont-V47.blend
mkdir -p /chemin/du/travail/Relief/Scenes Mesures Images
g++ -O3 -std=c++17 -fPIC -shared -fopenmp Atelier/relief.cpp -o relief.so
python3 Atelier/integrer.py "$source46" "$resultat"
python3 Atelier/integrer.py "$resultat" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/extrait.py "$resultat"
python3 Atelier/extrait.py
python3 Atelier/verifier.py
```

Le premier passage vérifie la source V46 puis sauvegarde. Le second rouvre le fichier, compare le SHA local et les positions de la caméra, vérifie les collections antérieures et relance les rayons de l’escalier ainsi que les neuf projections. Le fichier verifier.py analyse les UV de l’extrait, ses images intégrées et la distance entre la trajectoire de tournage et les triangles ajoutés. Pour répéter les deux séries et le bilan intégral, exécuter également

```sh
python3 Atelier/atlas.py "$source46" avant
python3 Atelier/lecture.py avant
python3 Atelier/mesurer.py
python3 Atelier/epreuves.py "$source46" 1040 4 V46 Jardin Arcades Sud Volée Seuil Roue
python3 Atelier/epreuves.py "$resultat" 1040 4 V47 Jardin Arcades Sud Volée Seuil Roue
for n in 0 1 2 3 4 5 6 7 8
do
    cp "avant$n.jpg" "Images/V46-Atlas-$n.jpg"
    cp "apres$n.jpg" "Images/V47-Atlas-$n.jpg"
done
node Atelier/comparer-test.js
python3 Atelier/carnet.py
```

Les vues comparatives sont des rendus Cycles des objets d’architecture sélectionnés par `epreuves.py`, image 398, 4 échantillons et débruitage, 1 040 × 624. Caméra, soleil et ciel constants dans chaque paire. Les cartes utilisent le modèle complet à l’exception du volume atmosphérique, avec occultation opaque, sans les ombres et sans les effets de transparence. Après la vue verticale, les azimuts tournent de 45° depuis le nord, à 26° d’élévation. Chaque carte source mesure 1 960 × 1 780 pixels. Les cartes du lecteur sont réduites après comptage.

## Sources métriques

Les tableaux `v46.json`, `assises.npz`, `ign.npz` et `socle.npz` fournis suffisent à la construction. Ils peuvent être recalculés. Le premier identifie les objets du modèle parent, le second conserve une sélection de sommets et triangles en coordonnées monde. Le troisième extrait la zone centrale de la dalle de l’IGN, au centimètre. `xyz` contient les coordonnées locales, `feat` la classe, le numéro de retour et l’identifiant de source. Le dernier tableau conserve le relief et les déplacements proposés. Pour traiter le LAZ original, ajouter laspy avec le moteur lazrs.

```sh
python3 Atelier/familles.py "$source46"
python3 Atelier/supports.py "$source46"
python3 Atelier/laser.py /chemin/vers/la/dalle-0367-6847.laz
python3 Atelier/terrain.py
```

Données © IGN LiDAR HD, Licence Ouverte 2.0, voir [références](../Droits/IGN.md). Les points de classe sol servent à la correction du relief et à sa mesure. Pour cette raison, la réduction de l’écart sur les 320 sommets ajustés s’interprète comme une mesure interne du calage. Pour l’escalier, la coupe retient les échos les plus bas, toutes classes confondues. La végétation et les murs rendent cette estimation incertaine.

Les emprises du bilan sont définies une fois dans `mesurer.py` et appliquées à l’identique aux deux versions. À l’ouest, le lot des tribunes est compté entre X −70 et −6, Y −42 et −18, Z au plus 66,9 m. À l’est, le lot des logis est compté entre X 30 et 51, Y −24 et −1, Z au plus 66,1 m. Les fichiers de priorités classent les quinze cubes de 5 m les plus exposés de chaque lot par nombre de pixels cumulés. Sur les photos seules, l’aspect texturé d’une forme ne permet pas de déduire ce qui se trouve derrière.

