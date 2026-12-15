# La Veille · La Merveille depuis le large

Le travelling débute à 3,54 m au-dessus de l'eau. La caméra avance en arc vers la face nord, gagne treize mètres et découvre le reflet de la lune à gauche du rempart. Le vent anime deux couches de nuages et deux familles de rides sur la houle. Le relief de l'eau et le ciel se reflètent dans Cycles.

Le plan fait 288 images à 24 i/s, soit 12 secondes. Les focales varient de 31 à 27 mm sur un capteur de 36 mm. Le rendu est en 4 096 × 1 714, avec un obturateur de 0,46 image, un plafond adaptatif de 72 échantillons et un débruitage Open Image Denoise. La miniature de montage fait 1 912 × 800. Les deux ont un son stéréo à 48 kHz.

## Montage

Ce plan peut prolonger la sortie du cloître de la version de 114 secondes en faisant une ellipse du soir à la nuit. Conserver les douze secondes de ciel et de reflet pour une respiration avant le retour au cierge, ou utiliser l'entrée de chœur comme point de coupe. Le montage de 114 secondes reste inchangé.

| Image dans Blender | Temps écoulé | Repère |
| ---: | ---: | --- |
| 1 | 00:00:00:00 | Ressac |
| 37 | 00:00:01:12 | Entrée des cordes |
| 85 | 00:00:03:12 | Entrée des voix |
| 205 | 00:00:08:12 | Ouverture du chœur |
| 225 | 00:00:09:08 | Bronze |
| 288 | 00:00:11:23 | Dernière image utile |

Les pistes de ressac, cordes, chœur et bronze sont des synthèses originales. Leur somme à gain unitaire redonne le prémix 24 bits. Couper le son du MP4 si les quatre WAV sont utilisés.

## Recalcul

Le fichier La-Veille.blend de l'atelier est autonome. La scène et le prémix y sont empaquetés. Ouvrir avec Blender 4.5 LTS et passer en vue rendue. Les images sont écrites dans Images à côté du fichier. Le film se remonte avec le WAV après rendu.

Pour repartir du code, depuis la racine de l'atelier V9, avec Python, NumPy, SciPy et Blender 4.5 LTS installés, utiliser les commandes suivantes. L'archive contient ile.xz, la sélection géométrique destinée à cette caméra. Pour refaire la sélection, utiliser le fichier Calcul/surface.bin de l'atelier V6 en entrée de Sources/nuit/export.py et un compilateur C++.

```sh
python3 Sources/son/veille.py Son --pistes
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Sources/nuit/nuit.py -- --dossier . --ile ile.xz --largeur 4096 --samples 72 --mix Son/veille.wav --flou --blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Sources/nuit/nuit.py -- --dossier Images --ile ile.xz --largeur 4096 --samples 72 --flou --plage 1 288
```

Ajouter `--gpu --carte 0` pour OptiX. Les machines de calcul utilisent chacune une plage distincte, sans changer le mouvement ni la définition.

## Origine et limites

Extérieur dérivé de [Le Mont Saint Michel](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59), Drones-Center pour le Centre des monuments nationaux, 2022, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Le maillage est recalé, repris et allégé pour cet angle, avec ses reflets. Les pigments, les feuillages, la mer et la lumière ont été retravaillés. Relief © IGN. Cartographie © contributeurs d’OpenStreetMap.

Les faces invisibles ont été écartées pour alléger cette scène. Repartir de la maquette complète pour tourner autour du Mont. La hauteur de marée, la position de la lune et les fenêtres éclairées sont des choix de mise en scène. Le plan ne date aucun épisode historique et ne reproduit aucune marée précise.
