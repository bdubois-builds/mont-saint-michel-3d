# Le chevet · Mont V35

Ouvrir **Comparer.html** hors ligne. Le curseur sépare les deux versions du modèle. Utiliser la molette ou pincer pour agrandir, R pour retrouver le cadre de départ et C pour basculer la comparaison. Le PDF **Chevet-V35.pdf** rapproche les détails. Les originaux de la V35 sont dans [Photos](Photos). [Images](Images) propose six perspectives extraites à cadrage fixe. Les trois passes de [couleur diffuse](Diffus) excluent les ombres et les reflets. Elles sont inutilisables pour mesurer la transparence.

## Ce qui a changé

* **Vue 10.** Les petites arcades du logis, leurs modillons, les encadrements, les couvertines, les six souches, le retour et la couverture de la tourelle sont repris dans huit objets. Le motif du logis sud est projeté à sa taille d’origine sur 15 414 faces de l’ancien relevé. Le recul local de 379 sommets sous le front méridional élimine le chevauchement qui apparaissait sur la gauche. La maçonnerie qui reste derrière les petites arcades est opaque.
* **Vue 03.** Les 507 lobes de feuilles et de crochets des couronnements sont repris sur les 40 pinacles. Les axes du projet et la cote maximale de chaque pinacle restent fixes. Les cinq feuilles du sommet E03 se détachent sur le ciel.
* **Vue 06.** Les verrières du chœur, du triforium et des chapelles gardent la géométrie de leurs plombs. Le mélange extérieur passe de 0,052 à 0,148 sur la branche transparente du matériau. Ces coefficients ne constituent pas une mesure physique de transmission. Le matériau du verre perd sa composante métallique. L’IOR est de 1,522 et la rugosité varie encore d’un losange à l’autre. L’intensité de la branche intérieure est conservée. Aucun nouvel éclairage n’a été ajouté.

La silhouette vient des objets du master V33 et des profils relevés dans le repère de la scène. Pour la lecture du front du logis, les photographies `abbaye-exterieur-divers_040.jpg` et `abbaye-exterieur-divers_060.jpg` de Traverse ont été confrontées aux rendus V34. Ces photographies ne sont pas redistribuées ici. La subdivision des 31 arcatures, les profils de pierre, les solins et les nervures des feuilles sont des interprétations graphiques. Le nombre exact de claveaux et la taille de chaque pierre demanderaient un relevé plus proche.

## Contrôles et limites

Le calcul reprend le master [V33](../../V33) employé pour la [série V34](../../V34), à l’image 398 avec les mêmes poses, le même ciel et le même soleil. Blender 4.5.17 LTS, Cycles sur NVIDIA L40S, OptiX, AgX Medium High Contrast, +0,20 IL. Les trois vues sphériques ont 6 144 × 3 072 pixels et jusqu’à 48 échantillons. Les deux contre-jours ont 1 920 × 1 080 pixels et jusqu’à 36 échantillons. Le tirage avant de l’intérieur a été calculé sur le master V33 pour cette comparaison.

Les JPEG intègrent les métadonnées GPano pour les trois vues panoramiques. [lecture.json](Mesures/lecture.json) donne les rectangles, les cadres de projection et les médianes par canal. Le témoin de luminosité utilise la pondération 0,2126 R + 0,7152 V + 0,0722 B sur le JPEG affiché. Le contraste est l’écart entre les centiles 90 et 10. Ces valeurs dépendent de la vue choisie. Les différences des deux vues intérieures comprennent le bruit du tracé de rayons, le débruitage et la compression.

[invariants.json](Mesures/invariants.json) consigne les contrôles après réouverture des deux scènes. Neuf poses sur la trajectoire du film, les repères, les soleils, le monde, les 40 sommets et certains maillages voisins sont identiques. Blender dénombre 338 images à la réouverture du master et 339 dans la session de rendu. Aucun fichier image manquant n’a été détecté. Le nom de scène historique conserve l’indication V33 pour les liaisons du film. Les changements sont identifiés par **Chevet • contrôle V35**. Le lot contient des vues fixes. Avant le tournage complet, contrôler en mouvement les raccords d’ardoise autour de la souche droite, l’aplomb du relevé derrière les cheminées de gauche et la stabilité des plombs fins.

## Reprendre le travail dans Blender

Depuis le répertoire parent de Chevet, exécuter `python3 Chevet/telecharger.py` avec Python 3.9 ou plus récent. Prévoir environ 1,1 Go. Le programme vérifie chaque bloc puis chaque fichier et préserve les fichiers différents déjà présents. Le mode `--verifier` ne reconstitue rien sur disque. Les blocs sont aussi lisibles à partir d’une copie locale des archives V35 et V19. Conserver cette arborescence pour la bibliothèque relative.

```text
Chevet/Scenes/Mont-V35.blend
Tournage/Traverse-Tournage.blend
```

Le master conserve le montage du vol. La collection des caméras panoramiques de travail est fournie à part dans `Atelier/Cameras.blend`. Les rendus de contrôle se font sur une copie en mémoire du film pour préserver ses réglages.

### Reproduction facultative

Pour refaire les calculs, utiliser le module bpy 4.5.17 dans Python 3.11, NumPy 1.26, Pillow et OpenEXR 3.4.4. Les scripts supposent un GPU NVIDIA compatible et les fichiers du master V33. Dans un répertoire de travail neuf, avec les scripts dans Chevet/Atelier, exécuter les commandes suivantes.

```sh
python3 Chevet/Atelier/charger.py
python3 Chevet/Atelier/rendu.py vitraux
python3 Chevet/Atelier/rendu.py final 10 3 6
python3 Chevet/Atelier/exporter.py
```

Les sorties de Cycles vont dans `out` puis les JPEG et leurs empreintes dans `export`. Les PNG et les passes EXR de calcul ne sont pas dans le paquet. Pour reconstruire le master dans un dossier neuf, préparer `Chevet/Scenes` et `Chevet/Mesures`, puis exécuter les commandes suivantes.

```sh
python3 Chevet/Atelier/assembler.py Terrasses/Scenes/Mont-V33.blend Chevet/Scenes/Mont-V35.blend
python3 Chevet/Atelier/verifier.py Terrasses/Scenes/Mont-V33.blend Chevet/Scenes/Mont-V35.blend
```

La visite et le PDF se régénèrent avec `Atelier/visite.py` puis `Atelier/carnet.py`, à partir des JPEG et mesures livrés et du dossier V34 `Pinacles-360` placé à côté de Chevet ou indiqué par la variable V34. Le PDF demande ReportLab et les polices Open Sans et Liberation Serif. Les [droits applicables](DROITS.md) et les crédits sont joints.
