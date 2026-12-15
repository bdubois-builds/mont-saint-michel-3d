# Entre la pierre et la lumière · Le vol V19

Le film dure **90 secondes à 24 images par seconde**, avec un premier photogramme à 00:00:00:00. Le master HEVC 10 bits contient 2 560 × 1 072 pixels carrés. La copie de visionnage H.264 8 bits contient 1 920 × 804 pixels. Les deux fichiers sont en SDR BT.709 et ne comportent aucune piste sonore.

## Raccord au mix

Le premier échantillon d’un mix continu de 90 secondes doit tomber sur le premier photogramme. À 48 kHz, une image correspond exactement à 2 000 échantillons. La fin exclusive tombe à 4 320 000 échantillons par canal. La V19 garde la durée et les repères de narration de la projection V18. Le fichier `Repere-voix-V18.srt` est un repère historique. Il n’est pas incrusté dans le film. Le [mix V19 de *Mille ans de lumière*](../../Audio/Vol-V19/README.md) reprend ce calage. Le [montage OpenTimelineIO](../../Montage/Vol-V19.otio) associe le master au WAV stéréo dès l’image zéro.

Le tableau `reperes.csv` indique les événements visuels. Les positions de caméra commencent à 0 dans les JSON et à 1 dans Blender. Les images 0 à 2087 correspondent aux 87 secondes de vol. Les images 2088 à 2159 reproduisent le carton redessiné en P052.

## Choix de prise de vues

La référence est la projection V18 de 90 secondes archivée dans la révision `8be29f8`. La maquette de jour est `Traverse-Tournage.blend`, issue de la révision locale `a86d957` du projet. Elle est fournie séparément. L’empreinte SHA-256 du fichier utilisé est `56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5`.

La courbe a été reconstruite à partir de la V18, des repères sur la maquette et des positions relevées dans le village. Les focales et les trajectoires ne coïncident pas au pixel près avec le film historique. Les anciennes images servent uniquement à la comparaison.

- La mer passe d’un reflet calme au clapot sur les mêmes poses, images 324 à 351.
- La première coupe sépare les images 876 et 877. Elle franchit le vitrage de protection du cloître. Le changement de reflet est étalé sur onze images.
- La remontée découvre les verrières, la flèche et l’archange. Le virage longeant l’auvent du bourg a été dégagé d’environ 26 cm à l’image 1339.
- Les deux vantaux vert grisé du parvis sont remoulurés en mémoire, en s’appuyant sur la photographie Portail.jpg. Les cotes de détail et la couleur restent des estimations.
- Le travelling sous les ogives commence à 81 secondes dans la salle des Hôtes. Il s’agit d’une substitution de lieu pour retrouver l’effet du plan ancien. Le retour au large commence à 84 secondes, dans l’axe du triplet. Une lumière de couchant spécifique est utilisée pour ce plan.
- L’eau, la végétation et les autres éléments animés du décor sont bloqués à la pose de référence du tournage, image 398. Le mouvement vient de la caméra. Le soleil final, le ciel et la marée sont des choix de mise en scène.

## Lumière, verre et mouvement

Cycles 4.5.17 et OptiX calculent chaque image du vol avec les matériaux de la maquette, les textures sans limite de taille, la gestion des couleurs AgX Medium High Contrast et le débruitage OptiX. L’échantillonnage adaptatif autorise jusqu’à 36 échantillons par pixel pour les deux premières parties et 42 à partir de l’image 1656. Le seuil vaut 0,018, avec un minimum de 12. Les plafonds de rebonds sont de 8 en transmission et 16 pour la transparence.

Pour la salle des Hôtes, la force d’émission directe du verre a été ramenée de 1,69 à 0,74. La composante indirecte reste à 4,1, avec un poids de transmission de 0,085.

Le verre du chœur conserve le réglage de la maquette révisée. Le jour diffus visible est à 1,67 et l’éclairage indirect à 10,5. Les reflets extérieurs et la lumière perçue de l’intérieur sont contrôlés séparément par le matériau. Cette interprétation vise le rendu de l’édifice dans le film et ne constitue pas une mesure optique du verre historique.

L’assemblage utilise les images AgX PNG 16 bits et, dès la transition de marée, les passes de profondeur EXR. Le flou est intégré en postproduction à partir des caméras voisines et de la profondeur Cycles. Il varie selon les plans et se limite aux pixels visibles. La douce ouverture sur le miroir reste nette. Le volume du chœur intègre une diffusion calculée à partir de cinq baies hautes et de 45 000 sondes géométriques. Voir `sources_jour/README.md` pour sa portée. Aucun précalcul d’éclairage global externe n’est nécessaire.

## Vérifications

Les deux exports ont été décodés en entier, 2 160 images par fichier et une seule piste vidéo. Les mesures de continuité sur vignettes, hors fondus, carton et coupes, ne relèvent ni répétition identique ni image pratiquement vide, blanche ou noire. Les plus grandes variations de lumière correspondent notamment au passage du seuil de la nef, au dégagement au-dessus de la cheminée et au virage sous la fenêtre de la salle des Gardes. Les mesures sont dans `controles/master.json` et `controles/lecture.json`, avec les relevés par image dans les deux CSV associés. Un contrôle par mesure de luminosité ne peut exclure tout scintillement local.

Le fichier `controles/calculs.csv` répertorie les 2 116 prises élémentaires retenues, dont les 28 poses communes aux deux mers. La scène de contrôle a été réévaluée après modification des vantaux. Sur 2 088 poses et 2 084 intervalles hors coupes, aucune intersection détectée avec les maillages et les instances de collections testés. Les instances procédurales ne sont pas comprises dans ce test. Les deux positions les plus proches du vitrage ont respectivement 18,6 et 17,4 cm de marge. Le détail se trouve dans `controle.json`.

## Reprendre le plan

`Camera-V19.blend` contient la caméra, les repères, les focales et les clés d’exposition. Il ne contient pas la maquette. Pour poser les clés dans une copie de celle-ci, exécuter `camera.py` depuis le fichier sur disque en mode script Blender. Ce programme remplace les courbes d’exposition de la scène et change sa caméra active en mémoire. Le calcul plan par plan et les variantes d’éclairage restent définis par les scripts de rendu.

Dans un dossier de travail neuf, utiliser les scripts placés ici, les JSON, les données de lumière et le carton. Le calcul demande Python 3.11 avec bpy 4.5.17, NumPy 1.26, OpenEXR 3.3.3, opencv-python-headless 4.10.0.84, FFmpeg avec libx265 et libx264, et un GPU NVIDIA compatible OptiX offrant assez de mémoire. SciPy sert aux générateurs de courbe. Pillow et P052 servent à recomposer le carton. Les poses et le carton calculés sont inclus.

```sh
python assembler.py
python controle.py ../Tournage
BLEND=../Tournage/Traverse-Tournage.blend bash produire.sh
bash visionnage.sh Vol-V19.mp4 Lecture-V19.mp4
python verifier.py Lecture-V19.mp4 lecture
```

Le script de production donne la version séquentielle du calcul distribué. Les indices de fin sont exclus. Une reprise reconnaît les images accompagnées de leur fichier .ok et les segments accompagnés de leur empreinte. Après un changement de paramètres, utiliser un nouveau dossier de sortie pour éviter toute reprise d’une version antérieure. Les sources de caméra sont fournies dans `cameras/`. Le modèle complet est nécessaire à `controle.py`, `tourner.py` et `sources_jour/mesurer.py`.

Ouvrir la comparaison HTML hors ligne pour consulter les 22 instants du montage. Les images de contrôle sont réduites. Pour évaluer les plombs, la pierre et le rendu du verre à pleine définition, utiliser le master.

## Attribution

Les crédits image et les conditions des sources figurent dans `Credits-V19.md` et `Credits-modele.md`. Le code Blender est diffusé sous GPL-3.0-or-later.
