# Refaire les couvertures de la V49

Les commandes suivantes utilisent Linux, Python 3.11 avec bpy 4.5.17, NumPy, Pillow et ReportLab. Les autres outils utilisés sont un compilateur C++17 avec OpenMP, Node et les polices DejaVu. Le répertoire courant est la racine de l’atelier extrait. Pour régénérer des fichiers, travailler sur une copie. Les programmes vérifient la scène d’entrée et refusent d’écraser le master.

## Entrée du calcul

Le programme telecharger.py du présent dossier assemble le Mont **après** les travaux. Pour produire les deux états depuis la même entrée, utiliser le [programme de la V48](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/ad56687c987a2482bb67f35300d6e6332a527601/Films/Archives/V48/telecharger.py) déposé dans V48, et le lancer depuis le dossier de travail vide destiné au Mont complet. Vérifier la présence de la bibliothèque commune à côté de Facades et Combles. Les identifiants de v46.json servent à retrouver les ouvrages historiques par leur nom.

```sh
set -eu
export PYTHONPATH="$PWD/Atelier"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
src="$PWD/lot/Facades/Scenes/Mont-V48.blend"
dst="$PWD/lot/Combles/Scenes/Mont-V49.blend"
mkdir -p lot/Combles/Scenes Mesures Images
g++ -O3 -std=c++17 -fPIC -shared -fopenmp Atelier/relief.cpp -o relief.so
python3 Atelier/ajuster.py
python3 Atelier/atlas.py "$src" avant
python3 Atelier/lecture.py avant
python3 Atelier/integrer.py "$src" "$dst"
python3 Atelier/integrer.py "$dst" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/ecarts.py
python3 Atelier/toits.py
python3 Atelier/extrait.py "$dst"
python3 Atelier/extrait.py
python3 Atelier/verifier.py
sha256sum Combles-V49.blend >Mesures/extrait.sha256
```

Blender réécrit des identifiants internes à l’enregistrement. Les empreintes livrées contrôlent le transport des fichiers de cette édition. Comparer les effectifs, coordonnées, surfaces et distances après reconstruction.

## Implantation et limites

- Le fichier ign.npz contient les points en centimètres dans le repère du projet. Le tableau xyz est relatif à E 367 760, N 6 846 810 en Lambert-93. Z reste l’altitude NGF-IGN69. Les trois colonnes de feat sont la classe, le numéro de retour et la bande. Les conditions du relevé et le lien vers la dalle figurent dans Droits/IGN.md.
- ajuster.py calcule les plans sur les premiers retours des deux bandes, avec rejet itératif des résidus extrêmes. Dans profils.py, l’axe u suit la longueur du bâtiment et v sa direction transversale. Chaque plan donne z = a u + b v + c. Les termes longitudinaux de très faible amplitude de la Merveille ont été régularisés. La pente dissymétrique de Saint-Pierre est conservée. Mesures/plans.csv livre les paramètres avant et après régularisation.
- ecaille.py découpe les ardoises au bord des pans, avec recouvrement et variation d’épaisseur. Les six nuances sont dérivées de celles des logis, sans changer les matériaux de la V48. facons.py construit les appuis, les gouttières, les solins, le plomb et les éléments de pierre. Leur calepinage est interprété. La fermeture intérieure et l’évacuation réelle des eaux ne sont pas certifiées par ces vues.
- ensemble.py masque les anciennes faces sur six maillages. Les clés sur Merveille et Versants et grève du Mont réservent les volumes sous les pans. Le dos des chéneaux reçoit un matériau de pierre sur les triangles du relevé encore présents à la jonction. berceau.py resserre les flancs des lames de chêne et des cintres en conservant les appuis jusqu’à 85,06 m et toutes les altitudes. La forme exacte de la charpente reste une hypothèse. Pour revenir à l’état antérieur complet, rouvrir la V48. Masquer la seule collection V49 laisserait les réserves actives.
- Pour le contrôle du berceau, chaque sommet doit respecter les deux demi-espaces décalés de 107 mm suivant la normale des plans. Ce test s’étend aux triangles par linéarité. Le résultat vaut pour le support modélisé. Il ne décrit pas l’épaisseur réelle des bois.
- ecarts.py compare des positions fixes dans les deux scènes complètes. Garder, par maille de 50 cm et par bande, le premier retour classé bâtiment le plus proche du centre. La hauteur du modèle provient du premier triangle atteint à la verticale, sur une trame de six pixels par mètre. Les valeurs des tableaux avant et apres de ecarts.json sont la médiane signée, la médiane absolue, le 90e centile absolu puis le maximum absolu, en mètres. La classe IGN, les retours de façade et les décalages planimétriques peuvent produire des valeurs aberrantes. Le même nuage a servi au réglage.
- toits.py recense les groupes stables du Mont sur des carrés de 5 m. Le nombre de groupes varie d’une version à l’autre. Utiliser points.csv pour la comparaison à effectif constant. Les neuf projections de lecture.py repèrent cinq familles de surfaces photographiques historiques. Une couleur présente dans ces cartes signale une inspection à faire. Elle ne mesure pas à elle seule la qualité de la restitution.

## Images et publication

Les scènes Cycles sont des sélections de contrôle des extérieurs à l’image 398. Les arrière-plans éloignés, les ombres d’ouvrages hors cadrage et la végétation peuvent donc différer de la scène complète. Conserver le même éclairage pour comparer les versions. Le calcul peut se faire par cadrage en donnant son nom comme dernier argument. Chaque appel recalcule le tableau des repères.

```sh
python3 Atelier/epreuves.py "$src" 1020 5 V48
python3 Atelier/epreuves.py "$dst" 1020 5 V49
for i in 0 1 2 3 4 5 6 7 8
do
  cp "avant$i.jpg" "Images/V48-Atlas-$i.jpg"
  cp "apres$i.jpg" "Images/V49-Atlas-$i.jpg"
done
python3 Atelier/reperes_html.py
node Atelier/comparer-test.js
python3 Atelier/carnet.py
```

Les 22 repères sont des rayons issus des caméras, sur les maillages évalués du voisinage de chaque objectif. Un même pixel peut rencontrer deux éléments différents selon la version. Les deux positions ainsi obtenues ne constituent pas un déplacement de la même pierre.

