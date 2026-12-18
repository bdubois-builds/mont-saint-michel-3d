# Reconstruction et contrôles de la V48

Les commandes s’exécutent à la racine d’une **copie de travail** du dossier extrait du ZIP. Elles réécrivent les mesures et les rendus. Le fichier de travail autonome porte le même nom que l’extrait livré. Utiliser des chemins vides pour les scènes à produire.

Les programmes ont été contrôlés sous Linux, avec Python 3.11, bpy 4.5.17, Shapely 2.1, NumPy, Pillow, un compilateur C++17 avec OpenMP, ReportLab et les polices DejaVu. Le contrôle hors ligne du comparateur emploie Node. La diffusion des scripts Blender suit les conditions de la documentation des droits du projet.

## Repartir de la V47

Le script fourni dans la V48 reconstitue la scène finale. Pour retrouver l’entrée exacte du calcul, utiliser le script livré avec [la V47 au commit b3f69c1](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/b3f69c1ac3925fd069301c6cb1cab4b7e804fb50/Films/Archives/V47). Le programme d’intégration vérifie son empreinte avant toute construction. La bibliothèque de tournage est commune aux deux scènes.

```sh
set -eu
racine=/chemin/du/travail
avant="$racine/Relief/Scenes/Mont-V47.blend"
apres="$racine/Facades/Scenes/Mont-V48.blend"
test -f "$racine/Tournage/Traverse-Tournage.blend"
mkdir -p "$racine/Facades/Scenes" Mesures Images
g++ -O3 -std=c++17 -fPIC -shared -fopenmp Atelier/relief.cpp -o relief.so
python3 Atelier/atlas.py "$avant" avant
python3 Atelier/lecture.py avant
python3 Atelier/integrer.py "$avant" "$apres"
python3 Atelier/integrer.py "$apres" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/extrait.py "$apres"
python3 Atelier/extrait.py
sha256sum Facades-V48.blend >Mesures/extrait.sha256
python3 Atelier/verifier.py
python3 Atelier/mesurer.py
python3 Atelier/toits.py
for version in V47 V48
do
    scene="$avant"
    if test "$version" = V48
    then
        scene="$apres"
    fi
    python3 Atelier/epreuves.py "$scene" 1020 4 "$version" Galerie GalerieHaute Poulain Traîneau Logis Corniche Toiture
done
python3 Atelier/epreuves.py "$avant" 1020 4 Reperes V47
python3 Atelier/epreuves.py "$apres" 1020 4 Reperes V48
python3 Atelier/reperes_html.py
node Atelier/comparer-test.js
python3 Atelier/carnet.py
```

Les scènes sont enregistrées avec la caméra et l’image initiales. Les contrôles et les vues fixes utilisent l’image 398. Les 2 304 positions sont évaluées sur les courbes du trajet principal, puis comparées aux triangles des nouveaux objets. La distance minimale indique la proximité géométrique. Elle ne décrit pas les occultations dans le champ de la caméra.

## Architecture des fichiers

- `ensemble.py` assemble les pièces. Quatre modificateurs Masque isolent les faces du relevé et les appuis à remplacer. Une clé de forme sur le socle V47 rentre ses deux coins supérieurs sous le talus. Une seconde corrige la saillie du soubassement près du pignon méridional. Pour retrouver visuellement l’état antérieur, masquer la collection V48, désactiver les quatre masques V48 dans la vue et au rendu, puis mettre les deux clés V48 à zéro. La comparaison reproductible repart de la scène V47 inchangée.
- `baies.py`, `pierre.py` et `maille.py` définissent les repères et les volumes. Les outils de construction reprennent ceux de la tour Boucle, des cours et des terrasses. `galerie.py`, `poulain.py`, `logis.py` et `schiste.py` décrivent respectivement les travées, le raccord du traîneau, les maçonneries orientales et les matériaux de couverture.
- `v46.json` conserve la correspondance des noms et des indices de la sélection architecturale antérieure. Les objets V47 et V48 s’ajoutent par préfixe dans `epreuves.py`. Les rendus Cycles de contrôle utilisent une sélection du bâti avec le même ciel et le même soleil. Les objets de décor lointain sont volontairement omis. La lumière de la visite originale est conservée dans le fichier maître.
- `controle.py` recherche les triangles identiques du lot V48 après arrondi à 0,1 mm et contrôle la volée du jardin. Il ne teste pas toutes les intersections possibles entre les objets du Mont. `controles.py` échantillonne la galerie, les neuf fenêtres et les raccords de la voie. Le test du rail concerne les quatre sommets à la coupe. La mesure sous les voûtes concerne les lignes centrales, sur 72 % de la largeur de chaque arche.
- `reperage.py` associe des pixels précis des trois vues à des objets et des coordonnées par intersection avec les surfaces sélectionnées, dans des boîtes locales. Les fichiers `reperes-V47.csv` et `reperes-V48.csv` utilisent les images 1 020 × 612, origine en haut à gauche. Un rayon vide désigne une absence de collision dans la boîte considérée.
- `atlas.py` et `lecture.py` projettent la scène évaluée en neuf directions, à six pixels par mètre. Chaque pixel retient le triangle géométrique le plus proche. La carte ne simule pas la transparence des shaders. Cinq anciennes matières de type « Granite, ardoise et jardins » sont repérées. Les pixels gris peuvent eux aussi contenir des maillages sommaires. Les fichiers `zones-*.csv` classent les groupes par cubes de cinq mètres et par objet.
- `mesure_laser.py` confronte les deux versions aux mêmes retours de surface. Les filtres sélectionnent les points à moins de 40 cm des profils de travail définis dans le code. Les rayons partent à 1,45 m devant ces profils et parcourent au plus 3,30 m. Le contrôle des murs suit leur normale horizontale, ou l’axe Y au Gaultier. Le contrôle du toit est vertical. Le signe positif correspond à un point du modèle plus avancé vers la baie ou plus haut. La médiane et le 90e centile portent sur les valeurs absolues appariées, sans correction globale ni rejet après comparaison. Deux rayons sur le toit ne croisent pas la V47 et sont exclus des deux statistiques appariées.
- Les fichiers `talus-*.csv` répètent le contrôle au pied du Saut-Gaultier en retirant seulement les objets V47 numéros 14 à 16 à l’étape du calcul. L’ancienne fondation est conservée. La végétation reste visible dans le modèle et dans le premier test.
- Les positions et les numéros de points sont fournis pour la reproductibilité. Ils ne certifient pas une exactitude archéologique. Les surfaces testées ont servi au réglage des formes.

## Source métrique

© IGN, LiDAR HD, [dalle et conditions](../Droits/IGN.md), 0367-6847, bandes 21 et 22. Acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0. Le fichier `ign.npz` contient 2 767 606 points. Ses coordonnées sont en centimètres dans l’ordre XYZ avec une origine Lambert-93 à 367 760 m et 6 846 810 m en plan et des altitudes NGF-IGN69. `Atelier/laser.py` régénère l’extrait depuis la dalle COPC vérifiée, avec laspy et son lecteur LAZ. Les photographies sont créditées dans [Droits/Facades.md](../Droits/Facades.md).

Le fichier `SHA256SUMS` concerne les fichiers livrés. La date interne des sauvegardes Blender et du PDF, l’ordre de calcul et le débruitage peuvent faire varier les empreintes lors d’une reconstruction.
## Repérage des couvertures

Le script `toits.py` part des premiers retours de la classe IGN 6 (bâtiment). Il compare leur altitude au premier triangle vu à la verticale dans l’atlas, à six pixels par mètre. Les échantillons sous 8 m sont écartés. Un voisinage de 3 × 3 pixels sur le même objet et à moins de 52 cm du centre réduit les effets de bord. Dans chaque bande, une seule observation par carré de 50 cm est conservée, celle du rang médian inférieur des différences de hauteur.

Les résultats sont groupés par carrés de 5 m. On conserve les secteurs comptant au moins 15 observations dans chacune des deux bandes, un écart entre leurs médianes de 25 cm au plus, un intervalle interquartile global de 65 cm au plus et un objet majoritaire sur au moins 58 % des observations. Le classement repose sur la valeur absolue de la médiane signée du modèle moins le LiDAR. Les valeurs des CSV sont arrondies au centimètre. Les seuils de lecture de la carte valent ±50 cm.

Les deux versions sont filtrées séparément. Les secteurs peuvent changer, notamment près des objets ajoutés. La carte indique les emplacements à contrôler en coupe, indépendamment de la comparaison à points appariés des façades. Une erreur en plan ou un occultant peut déplacer la surface vue à la verticale. La classe automatique, les deux passages d’une même mission et les petits volumes en saillie limitent aussi la portée des conclusions.
