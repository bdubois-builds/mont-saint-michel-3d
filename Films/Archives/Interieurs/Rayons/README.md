# Mont-Saint-Michel · Le réfectoire et les Gros Piliers

Ces cinq prises Blender prolongent le vol par deux lieux dont la V20 ne montrait pas les intérieurs. Les fichiers vidéo sont livrés séparément. Tous sont muets, à 24 images par seconde en SDR BT.709.

## Visionnage

**Découverte, 25 secondes.** Le plan axial suit les bancs et le berceau de bois pendant six secondes. La caméra glisse ensuite devant les vitres en grisaille pendant quatre secondes. À 10 secondes elle passe près de la table et découvre la lumière oblique sur les carreaux, les bancs et la chaire. À 15 secondes, on passe dans la crypte. Une courte marche oblique découvre les chapelles. Le dernier mouvement monte vers les naissances des voûtes.

**Contemplation, 2 min 10.** Cette variante reprend les images de la version longue V20. Elle place la crypte sous le chœur après la visite de la nef, à 1 min 21. À 1 min 31, retour à la salle des Hôtes, puis passage à l’étage du réfectoire à 1 min 49. On termine au cloître à 2 min 04. Les deux versions de visionnage sont en H.264, 1 920 × 804 pixels carrés.

**Deux masters pour le montage.** Refectoire.mp4 dure 15 secondes, soit 360 images. Crypte.mp4 dure 10 secondes, soit 240 images. Ils sont encodés en HEVC 10 bits, 2 560 × 1 072, avec le préfixe Mont-Saint-Michel-V21-. Conserver ces masters pour tout réétalonnage. Les plans ajoutés sont des mouvements de caméra virtuels originaux.

Les coupes sont consignées dans [montage.csv](montage.csv). L’origine est zéro et la borne de fin est exclue. Pour adapter un mix de la V20 longue à 48 kHz, ajouter dix secondes de son à la seconde 81 puis quinze à la seconde 99 du montage d’origine. Ces nouvelles durées correspondent à 480 000 et 720 000 échantillons par canal, soit 6 240 000 échantillons pour la version de 130 secondes. Les choix de musique et de raccord restent ouverts.

## Lumière et références

Les photographies du réfectoire 001, 006, 013, 024 et 028 du dossier de référence montrent la charpente éclairée, le verre, la lumière sur le mobilier et la chaire du lecteur. Pour la crypte, les couples de vues 035, 037 et 038 du contrôle photographique guident l’alternance des fûts et la perception des chapelles.

Le relief des ébrasements masque presque entièrement le verre lorsque l’on regarde dans la longueur de la salle. Le deuxième plan traverse leur axe pour révéler les entrelacs. Le choix d’un soleil oblique venant du sud-est permet d’éclairer les travées près de la chaire. Les sources sous la voûte de bois restent chaudes. Dans la crypte, les lumières existantes sur la pierre et le jour des chapelles donnent deux profondeurs distinctes.

Le moteur Cycles a calculé les ombres sur le mobilier et les dalles, les reflets et la transmission simplifiée du verre. La diffusion dans l’air est une simulation supplémentaire au montage. Le script ombres.py échantillonne chacune des 27 baies du sud sur une grille de 48 × 192 points. Il lance des rayons vers le soleil puis vers les premiers obstacles intérieurs. Avec l’orientation choisie, 13 baies transmettent au moins une partie du soleil direct sur plus de deux mètres, dont deux faiblement. La grille sud.npy est fournie. Dans les plans larges du réfectoire, atmosphere.py intègre les faisceaux jusqu’à la profondeur visible de chaque pixel. La densité est un choix artistique. Le gros plan sur le verre et les deux vues de la crypte n’ont pas cette diffusion supplémentaire.

Les cotes, les matériaux et le soleil reprennent une restitution numérique. Ils ne fixent ni une heure de visite réelle, ni une transmission spectrale mesurée. Les fichiers de référence sont consultables dans le [projet de maquette](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/4d77e657813ba2b139725ea4f769d5093563e182/Traverse).

## Caméras et modèle

Ouvrir Cameras-Rayons.blend dans Blender 4.5 LTS pour inspecter les cinq caméras, leurs animations et l’exposition. Les repères Blender 1, 145, 241, 361 et 481 correspondent aux indices 0, 144, 240, 360 et 480 du fichier parcours.json. Les caméras sont en coordonnées mondiales de la maquette en mètres. Ce petit fichier ne contient que les caméras.

Pour retrouver le décor en entier, télécharger [Traverse-Tournage.blend](https://bdubois-builds.github.io/mont-saint-michel-3d/vol-v19.html) et en placer une copie nommée scene.blend à côté des scripts. SHA-256 de la maquette utilisée, `56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5`. Lancer la commande suivante avec Python 3.11 et bpy 4.5.17. Elle crée une copie de la scène à partir de la pose 398, avec les caméras, le verre et les éclairages du tournage. Elle refuse d’écraser un fichier existant.

```sh
python preparer.py scene.blend Interieurs.blend
```

Pour modifier un trajet, éditer parcours.py, puis exécuter `python parcours.py` et `python cameras.py`. Pour modifier le soleil, adapter la direction dans jour.py et le couple testé dans ombres.py, puis recalculer les distances avec `python ombres.py scene.blend`. Les fichiers est.json et est.npy correspondent à un essai alternatif depuis le pignon, sans effet sur le film livré.

## Recalcul et vérifications

Calcul Linux avec bpy 4.5.17, NumPy 1.26.4, OpenCV 4.11, OpenEXR 3.5.5 et FFmpeg incluant libx265 et libx264. Les images ont été rendues en PNG 16 bits et les distances en OpenEXR. Le débruitage est effectué sous OptiX. L’obturateur virtuel utilise les poses, la distance au premier plan et une ouverture de 36 % du temps d’une image. Le calcul s’arrête aux coupes. Le réfectoire monte à 40 échantillons et la crypte à 36. Le seuil adaptatif est de 0,018. Des différences d’encodage et de débruitage restent possibles selon le matériel.

Exemple sur une carte NVIDIA compatible. Utiliser un répertoire de travail neuf avec les scripts, la maquette et les fichiers de données. Pour répartir les prises sur trois cartes, remplacer le dernier argument de images.sh par 3. La dernière borne de l’intervalle est exclue.

```sh
ECH=40 bash images.sh 0 360 1
ECH=36 bash images.sh 360 600 1
LOT=plan python monter.py 0:360 360:600
cp plan0000.mp4 Mont-Saint-Michel-V21-Refectoire.mp4
cp plan0360.mp4 Mont-Saint-Michel-V21-Crypte.mp4
python projection.py .
```

La commande projection.py assemble les prises pour la lecture. Si le dossier contient aussi Mont-Saint-Michel-V20-Contemplation.mp4, elle génère en plus le film de 130 secondes à partir de la copie H.264 d’origine. La seconde opération utilise les images clés et conserve le flux des plans déjà encodés.

Les mesures figurent dans Controles. `python liberte.py scene.blend` vérifie la distance entre le décor et la caméra. `python verifier.py .` décode et compare les images du film de 130 secondes à celles des deux sources de visionnage. Les contrôles des prises sont effectués avant compression dans les journaux CSV.

## Crédits

Projet Mont-Saint-Michel 3D, bdubois-builds. Cadrages, éclairages, matériaux et montage adaptés pour cette version. Maquette remaniée de Drones-Center pour le Centre des monuments nationaux, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven, CC0. Sources et conditions détaillées dans [Credits-modele.md](Credits-modele.md) et [Credits-V19.md](Credits-V19.md), y compris les réserves sur certains objets de mobilier avant diffusion commerciale. Scripts sous GPL-3.0-or-later. Apports visuels originaux sous CC BY 4.0 dans la limite des droits détenus.

## Repères de contrôle

Les cinq photogrammes sont extraits des masters terminés. Ils reprennent respectivement les images 84, 200 et 261 du réfectoire et les images 75 et 185 de la crypte, en comptant à partir de zéro pour chaque fichier. La planche [des raccords](Controles/raccords.jpg) place côte à côte les deux images qui encadrent chaque jonction à 1 min 21, 1 min 31, 1 min 49 et 2 min 04, de haut en bas.

Les journaux de contrôle relèvent les niveaux de chaque image sur un aperçu de 480 × 201 avant compression. Le fichier exposition.json rassemble les valeurs extrêmes par plan. Les fractions de hautes et basses lumières mesurent les pixels dont les trois composantes sont au moins égales à 250 ou au plus égales à 5 sur 255. Le delta mesure l’écart absolu moyen entre deux images consécutives, hors coupes. Le fichier films.json donne les empreintes SHA-256 des fichiers livrés et le résultat de la vérification du montage après décodage.
