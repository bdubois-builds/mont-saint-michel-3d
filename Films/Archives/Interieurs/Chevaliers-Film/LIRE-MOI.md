# Mont-Saint-Michel — La salle des Chevaliers

Séquence autonome de 15 secondes. La prise de vues a été réalisée dans la salle située sous le cloître de la Merveille. Les plans sont sans son pour laisser toute la place au mixage du film. Aucune image du film précédent n’a été réutilisée. Son montage et sa bande-son restent inchangés.

## Séquence

| Temps | Images Blender | Focale sur 36 mm | Mouvement |
| --- | --- | --- | --- |
| 0 à 6 s | 1 à 144 | 21,8 mm | Travelling entre les colonnes vers la verrière ouest, en suivant la lumière sur les dalles. |
| 6 à 11 s | 145 à 264 | 18,95 mm | Élévation de 1,99 à 3,51 m, du chapiteau à la convergence des ogives. |
| 11 à 15 s | 265 à 360 | 16,7 mm | Panoramique depuis la galerie sud, avec un léger déplacement vers le garde-corps. |

Le film tient en 360 images à 24 i/s. Les deux coupes sont franches. Le master HEVC est en 2 560 × 1 072, 10 bits, BT.709. La copie de lecture H.264 est en 1 920 × 804, 8 bits. Les deux fichiers sont au même format d’image, sans bandes noires intégrées.

## Verrières

Le grand rectangle lumineux au bas de la baie provenait de la lampe de surface **Ouest • Grand jour • Jour 03**. La caméra voyait sa forme à travers le verre. Quatre essais ont permis de séparer les contributions de réflexion et de transmission. La désactivation des seuls reflets laissait le rectangle visible. Désactiver la visibilité de la lampe dans les rayons de transmission l’a supprimé.

Les images **Controles/avant.jpg** et **Controles/apres.jpg** proviennent de deux calculs Cycles à l’image 80, avec le même cadrage, la même exposition et les mêmes matériaux. Seule la valeur de `visible_transmission` sur cette lampe varie. Le réseau sombre est le quadrillage des plombs et des vergettes. Le vitrage clair des photos de la salle a guidé le choix de cette teinte discrète.

Dans la scène du film, les panneaux d’appoint ne sont visibles ni par réflexion spéculaire ni par transmission. Leur éclairage diffus sur la maçonnerie reste actif. Les réflexions de la pierre, du ciel et du reste de la salle restent disponibles. Le verre a deux interfaces, un indice de réfraction de 1,508, une rugosité de 0,093 et une transmission de 0,984. Les ombres sont filtrées avec une légère teinte. La procédure évite les caustiques bruitées. Les vitres n’émettent aucune lumière.

Le jour extérieur vient d’un ciel procédural et d’un soleil rasant. Le paysage lointain de la baie est évoqué par un dégradé atmosphérique. Le modèle autonome ne représente pas le panorama réel à travers les fenêtres. La direction du soleil et les intensités ont été choisies pour cette prise de vues. Elles ne correspondent pas à un relevé photométrique daté.

## Ouvrir et recalculer

Ouvrir **Chevaliers-15s.blend** dans Blender 4.5 LTS. Ce fichier est autonome et reprend la géométrie de **Salle-des-Chevaliers.blend**, avec des joints opaques derrière les vantaux. Les caméras animées sont dans la collection **10 • Film de 15 secondes**. Les marqueurs des images 1, 145 et 265 pilotent les coupes. Les treize points de vue originaux restent disponibles dans la collection 09.

La touche F12 rend l’image Cycles avant finition. La vue solide de travail ne restitue ni le verre ni l’éclairage. Utiliser le mode Rendu pour inspecter la lumière. La scène est réglée sur 64 échantillons maximum pour une reprise manuelle. La séquence a été calculée sur deux RTX PRO 6000 Blackwell avec 56 échantillons maximum, échantillonnage adaptatif à 0,016, débruitage OptiX et graine fixe. Le flou de mouvement vient de la caméra 3D, avec une durée d’exposition de 0,418 image.

Pour refaire le calcul, réunir les scripts et le fichier Blender dans un dossier de travail vide. Prévoir Python 3.11 avec bpy 4.5.17, NumPy 1.26.4, OpenCV 4.11, OpenEXR 3 et FFmpeg avec libx265 et libx264. Les commandes de rendu suivantes supposent deux GPU compatibles OptiX. Passer 1 à images.sh pour une seule carte.

    python eclairement.py
    bash images.sh 2
    LOT=Chevaliers python monter.py 1:361
    mv Chevaliers0001.mp4 Chevaliers-Master-10bits.mp4
    bash projection.sh

Le montage exploite les images AgX 16 bits et la passe de profondeur. Le fichier ombre.npy enregistre la distance au premier obstacle selon la direction du soleil, sur une grille de 1 cm à la grande verrière. La finition ajoute une diffusion légère entre le vitrage et les obstacles, ainsi qu’un halo discret autour des jours et un étalonnage commun aux trois plans. Il s’agit d’une approximation du voile atmosphérique. Les ombres sur les pierres sont calculées en 3D. L’image finale résulte de ces deux étapes.

Les scripts de rendu ignorent les images marquées .ok afin de permettre une reprise. Changer de dossier de travail si le modèle ou les paramètres changent. Pour reconstruire les caméras et les matériaux depuis la salle d’origine, utiliser **realiser.py** en fournissant le chemin de cette salle comme premier argument. Cette opération réécrit Chevaliers-15s.blend dans le dossier du script. Elle est inutile pour lire le fichier livré.

## Contrôles

    python verifier.py
    python verre.py
    python temoin.py
    python angles.py
    python carnet.py

**verifier.py** décode les deux vidéos et contrôle les coupes. **verre.py** projette le centre de 180 carreaux de la partie basse sur les 144 images du premier plan. Il mesure la médiane de neuf pixels par centre en luminance sur 8 bits. **Controle-verriere.csv** consigne les résultats du master. **Mesures.csv** couvre les 360 images avant compression. La colonne delta représente l’écart moyen entre deux aperçus consécutifs. Les pics attendus se situent aux deux coupes. Ce contrôle est un indicateur de stabilité, il ne couvre pas toutes les fenêtres.

**temoin.py** recalcule l’essai avant/après et **angles.py** vérifie les cadrages historiques 01, 13 et 09. **carnet.py** extrait les images 80, 192 et 321 du master et génère le carnet avec ReportLab, Pillow et les polices Noto Sans et Noto Serif.

## Crédits

Mont-Saint-Michel 3D — La Traversée, bdubois-builds. Géométrie de la salle, animation et rendus originaux sous CC BY 4.0 dans la limite des droits détenus. Scripts sous GPL-3.0-or-later. Les plans d’Édouard Corroyer (1877) et le dossier de références de la salle ont guidé la restitution. Le modèle de départ et sa bibliographie sont conservés dans le dossier Chevaliers du projet.
