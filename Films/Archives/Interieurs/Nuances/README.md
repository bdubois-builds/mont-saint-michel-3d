# Entre la pierre et la lumière · V20

Le master de 90 secondes conserve le vol, les coupes et la durée de la V19. Les quatre plans de la salle des Hôtes se trouvent dans la version longue et dans un master séparé. Toutes les vidéos sont muettes, en SDR BT.709 à 24 images par seconde. Les vidéos se téléchargent séparément de cet atelier.

## Choisir le montage

| Vidéo | Durée | Utilisation |
|---|---:|---|
| Mont-Saint-Michel-V20-Master.mp4 | 1 min 30 | 2 560 × 1 072, HEVC 10 bits. Conserve les repères du mix de 90 s. |
| Mont-Saint-Michel-V20-Contemplation.mp4 | 1 min 45 | 1 920 × 804, H.264. Visionnage du parcours prolongé en fin de film. |
| Mont-Saint-Michel-V20-Salle-des-Hotes.mp4 | 15 s | 2 560 × 1 072, HEVC 10 bits. Quatre nouveaux mouvements à monter librement. |
| Mont-Saint-Michel-V20-Comparaison.mp4 | 9 s | Recadrages synchronisés entre 15,5 et 21,5 s, puis 3 s de détail arrêté à l’image 475. |

Pour fabriquer le master long HEVC 10 bits sans réencodage, placer les deux masters HEVC à côté de `longue.sh`, puis exécuter `bash longue.sh` sous Linux avec FFmpeg et FFprobe. Le résultat comporte 2 520 images. Le script signale le répertoire de travail temporaire à la fin. La [loupe hors ligne](Mont-Saint-Michel-V20-Loupe.html) juxtapose quatre instants et donne un aperçu des quatre cadrages intérieurs.

## Le plan après le reflet

Le clapot remplace le miroir aux images 324 à 351. La relecture porte notamment sur les 144 images suivantes, de 352 à 495 incluses. Sur le côté nord, la masse d’arbres est dense comme sur les vues de référence. Vers 18 à 21 secondes, les petites touffes trop semblables et les verts jaunes du versant ouest attiraient le regard. Une zone rectangulaire brune dans le relevé et une face très sombre donnaient une impression de rupture dans la maçonnerie.

- Modification des points de plantation du versant, avec 307 passages à une forme de haie plus détaillée, 555 variations de taille et 415 rejets ajoutés. Ces opérations peuvent concerner la même plante. Les pierres du chemin, le bâti et les terrasses font partie des tests de dégagement.
- Variation des verts et de l’herbe par position sur le terrain et réduction du rose des affleurements. Le bois du nord reste dense. La caméra et l’exposition de ce plan restent celles du vol.
- Éclaircissement sélectif du parement de la terrasse. Des assises de granit procédurales complètent les zones où le relevé manque d’information. Le dessin des pierres dans ces ombres et le détail de la végétation sont interprétés.
- Nouveau calcul Cycles des images 372 à 623. Un fondu sur les mêmes poses introduit progressivement les retouches de 372 à 404 et les retire de 591 à 623 avant de retrouver le film original. Le reste du master est copié directement.

La [vue de Sergey Ashmarin](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_from_seaside_-_France_-_panoramio.jpg), *Mont Saint-Michel from seaside - France - panoramio*, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), figure dans la loupe sous sa propre licence. Elle correspond à la copie de travail réduite `exterieur-vue-baie_108.jpg` du dépôt. La marée, le ciel couvert, la saison et la hauteur de prise de vue peuvent différer. La photo renseigne sur la répartition du feuillage et les rapports de teintes. Elle ne donne pas une mesure colorimétrique du granit.

## La salle des Hôtes

L’insertion prolonge la visite de la Merveille juste avant le plan du cloître. Les chiffres de début sont exprimés en secondes depuis le début du montage long. Les indices JSON commencent à zéro.

| Début | Indices dans salle.json | Cadrage | Focale |
|---:|---:|---|---:|
| 84 | 0–95 | Les deux vaisseaux en contrechamp du premier passage | 20,8 mm |
| 88 | 96–179 | Taille des feuilles du chapiteau, mise au point suivie à f/9 | 48 mm |
| 91,5 | 180–263 | Lumière à travers les deux lancettes et les plombs | 22,2 mm |
| 95 | 264–359 | Retour vers les cheminées sous les ogives | 19,3 mm |
| 99 | Reprise du vol | Cloître et carton final | |

La chaux du dallage a été rendue plus mate pour éviter un trait blanc rasant. Les jambages des baies doubles ont été recalés et le réseau de plomb prolongé dans la partie ogivale. Ces corrections concernent les quatre nouveaux plans. L’éclairage est celui de la restitution Blender. Le parcours contemplatif est une création pour ce montage.

À 48 kHz, compter 2 000 échantillons par image et par canal. La version de 90 secondes en compte 4 320 000. Pour la longue, prévoir une respiration sonore de 720 000 échantillons après les 4 032 000 premiers, puis reprendre les six dernières secondes à 4 752 000. La fin exclusive est à 5 040 000. Le raccord musical dépend du mix.

## Reprendre dans Blender

La [maquette et le master source V19](https://bdubois-builds.github.io/mont-saint-michel-3d/vol-v19.html) sont fournis séparément. On peut également utiliser [le script de récupération du dépôt](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/4d77e657813ba2b139725ea4f769d5093563e182/Films/Archives/V19/telecharger.py) avec les arguments `modele` et `master`, chacun à son tour. Utiliser une copie de Traverse-Tournage.blend nommée `scene.blend` et une copie de Mont-Saint-Michel-V19-Master.mp4 nommée `v19.mp4` dans un répertoire de travail neuf contenant ces scripts.

| Source | SHA-256 |
|---|---|
| scene.blend | 56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5 |
| v19.mp4 | 65869ccf5578b30faf5439022c89a8c89113fa3a34550050f5dca3ce23ba9f1e |

`Camera-Salle.blend` contient les caméras animées seules, avec repères aux images Blender 1, 97, 181 et 265. Les 360 poses ont été vérifiées après réouverture. Les commandes suivantes créent des fichiers Blender éditables à partir de la maquette. Elles figent la scène de tournage à la pose 398 en mémoire avant de préparer les nouvelles vues. Les originaux restent intacts. Omettre le dernier argument pour préparer et vérifier sans écrire la copie. Le premier fichier présente le versant à l’instant correspondant à l’image 475. Le second inclut les quatre caméras et le décor de la salle. L’étalonnage et le flou du mouvement sont appliqués au montage.

```sh
python preparer.py ouest scene.blend Terrasse.blend
python preparer.py salle scene.blend Salle.blend
```

Environnement de production sous Linux avec Python 3.11, bpy 4.5.17, NumPy 1.26.4, OpenEXR 3.5.5, OpenCV 4.11, FFmpeg et FFprobe avec libx265 et libx264. La production utilise Cycles OptiX, un semis fixe, un seuil adaptatif de 0,018, jusqu’à 40 échantillons en extérieur et 36 dans la salle. Les intermédiaires sont des PNG 16 bits et des passes de distance EXR. Pour recalculer sur une seule carte NVIDIA compatible, depuis ce répertoire et avec suffisamment d’espace pour les intermédiaires, utiliser les commandes suivantes.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=0
Z=1 PORTES=1 VERSANT=1 python tourner.py vol v 372:624 2560 1072 40 0
bash monter_dehors.sh
Z=1 python tourner.py salle h 0:360 2560 1072 36 0
LOT=hotes python monter.py 0:360
python assembler.py --master-long
```

Les scripts `dehors.sh` et `ogives.sh` répartissent les deux calculs sur trois et quatre cartes respectivement. Le montage attend les fichiers .ok. Un répertoire neuf évite de reprendre des images d’une ancienne passe. Le nombre de cartes, le pilote, le débruiteur et l’encodeur peuvent influer sur les valeurs des pixels. `comparer.sh` prend le master V19, le segment ouest0372.mp4 et le fichier de sortie. Définir POLICE pour fournir un fichier de police local si P052 est absent.

## Vérifications et droits

Les quatre vidéos ont été décodées intégralement. Les empreintes des images décodées à pleine résolution confirment 1 908 images identiques à la V19 sur le master de 90 secondes, dont toute l’ouverture jusqu’à la fin de l’image 371. Le fichier `Controles/verification.json` contient les empreintes des films, les caractéristiques techniques et les mesures des raccords. `Controles/six-secondes-et-orbite.csv` donne les valeurs par image. Pour refaire les mesures, se placer dans Controles puis lancer `bash empreinte.sh chemin/du/film.mp4 nom` pour chaque master. Les planches JPEG montrent l’ouverture et chaque paire de plans de part et d’autre des coupes de la salle. Les journaux CSV ouest0372 et hotes0000 proviennent du montage avant compression.

Crédit des adaptations V20 et du film d’origine, Projet Mont-Saint-Michel 3D, bdubois-builds. Maquette adaptée de Drones-Center pour le Centre des monuments nationaux, CC BY 4.0. Les attributions, sources, conditions et réserves concernant les ressources tierces restent détaillées dans [Credits-V19.md](Credits-V19.md) et [Credits-modele.md](Credits-modele.md). Les scripts sont sous GPL-3.0-or-later. Les apports visuels originaux sont sous CC BY 4.0 dans la limite des droits détenus.
