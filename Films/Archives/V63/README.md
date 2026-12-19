# Mont-Saint-Michel · À pied dans le bourg

**V63 · Visite de contrôle du modèle [V62](../V62)**

[Visite interactive à télécharger](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/Visite.html) · [Carnet illustré de 35 pages](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/Carnet.pdf) · [Film de la Grande Rue](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/Films/P038.mp4) · [Toutes les vues Cycles](Photos)

![La montée de la Grande Rue en lumière du matin](Photos/F10.jpg)

Le parcours couvre les **348 axes** du relevé V62. Les 10 560 segments sont visités une fois chacun. La marche représente 2,739 km en plan et 2,802 km avec les dénivelés. Les embranchements imposent des coupes. Les 50 plans indépendants forment huit chapitres et totalisent **33 min 49 s**. Les changements de plan ne représentent pas des liaisons physiques supplémentaires.

## Regarder

Enregistrer [Visite.html](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/Visite.html) et ouvrir le fichier dans le navigateur. Si GitHub affiche le code, utiliser le bouton de téléchargement du fichier. La carte, les repères et les aperçus sont incorporés. Le lecteur recherche les films dans le sous-dossier Films puis sur GitHub selon les droits d’accès. Le guide permet aussi de sélectionner les MP4 sur le disque. Pour lire toute la visite hors connexion, télécharger le dossier complet.

Le repère sur la carte suit la marche. Les **25 observations** renvoient à des instants précis. Ouvrir un des 16 tirages puis choisir la comparaison avec le film. Le curseur sépare les deux versions du même cadrage. Les flèches avec Maj permettent d’avancer ou de reculer image par image dans le film.

## Raccords à revoir en priorité

| Plan et temps | Vue | Constat et intervention proposée |
|---|---|---|
| P027 · 00:05,2 | [Maison 062](Photos/F14.jpg) | Le relief herbeux passe devant les ardoises sur trois visées. Vérifier la coupe du terrain autour du toit de la maison 062, en conservant l’escalier et la chapelle Saint-Sébastien voisine. |
| P006 · 00:13,4 | [Grève](Photos/F13.jpg) | Le bord du pavage dessine des décrochements anguleux au contact du sable. Vérifier l’emprise du chemin contre les photos avant de raccorder les deux surfaces. |
| P035 · 00:02,5 | [Saint-Pierre](Photos/F15.jpg) | Au premier plan, le support des pavés et les dalles se recouvrent dans un ordre variable. Reprendre le calepinage et la jonction des chaperons. |
| P023 · 00:05,8 | [Jardin bas](Photos/F07.jpg) | La bordure du pré est trop anguleuse, le parement à gauche présente de longs joints continus. |
| P042 · 00:09,1 | [Montée de l’abbaye](Photos/F16.jpg) | Le lierre au premier plan conserve une découpe triangulaire dans le rendu natif. Raffiner les feuilles et les attaches. |

Les [26 visées dans Blender](Controle/constats.json) indiquent le plan, l’image, les coordonnées normalisées depuis le coin supérieur gauche et les premières faces rencontrées. Les distances suivent le rayon de caméra. Une occultation en perspective ne mesure pas la profondeur d’une pénétration. Cette livraison conserve le bâti, les textures et le relief V62 pour documenter leur état avant modification.

## Lecture et limites des mesures

* Les [50 films](Films) sont des rendus de contrôle Mitsuba sur 69 414 667 triangles évalués, à 15 images/s. Le calcul en 1 280 × 720 est rééchantillonné en H.264 1 024 × 576. Les teintes, 116 cartes de couleur, les ombres et la végétation sont simplifiées. Les films servent à examiner les volumes et les transitions.
* Les [16 tirages](Photos) emploient Blender Cycles 4.5.17, OptiX et les matériaux de la scène entière en 1 920 × 1 080, à 40 échantillons maximum. Les lumières varient selon le cadrage. Ce sont des rendus 3D. Le comparateur n’isole pas le seul effet des textures et ne constitue pas une confrontation photographique au site.
* La caméra vise 1,596 m au-dessus de l’axe avec un champ horizontal de 86°. Des ajustements de hauteur et de recul concernent P012, P023, P042 et P050. L’orientation de neuf plans a été reprise après examen des débouchés. Les [mesures initiales](Controle/initial.json) et [finales](Controle/controle.json) restent consultables.
* Sur 30 386 intervalles entre images du même plan, aucun franchissement de face détecté. Aucun contact sur les trois diamètres de contrôle de 24 cm, aucune absence d’appui et aucun cadre bouché au seuil de cinq rayons sur neuf à 50 cm. Les 70 images avec proximité en périphérie et les 565 images avec un premier appui sur une face raide représentent 634 images distinctes. Les arêtes des pavés et les nez de marche expliquent de nombreux signalements. Les sondes ne simulent pas le volume complet d’un corps.
* Le [contrôle de lecture](Controle/lecture.json) porte sur les 30 436 images décodées. Les minutages sont relatifs au début de chaque film. La revue visuelle s’appuie sur neuf images par plan, les passages sensibles et les tirages natifs. Les titres de parcours servent au repérage dans la maquette.

## Installer sur un SSD ou retrouver les caméras

Dans un dossier vide, enregistrer [telecharger.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/telecharger.py). Le script Python 3.11+ contrôle les empreintes SHA-256 et conserve tout fichier local différent. Avec une connexion GitHub publique, la première commande récupère la visite, son PDF, les films et les sources, environ 423 Mo. La seconde ajoute les bibliothèques Blender liées, plusieurs Go. Pour un dépôt privé, utiliser une copie Git authentifiée et les fichiers de l’archive.

~~~sh
python3 telecharger.py
python3 telecharger.py --blender
python3 telecharger.py --verifier --blender
~~~

Ouvrir ensuite [Village/Scenes/Marche.blend](Village/Scenes/Marche.blend) avec Blender 4.5 LTS en gardant ses dépendances relatives. Les 50 marqueurs de la chronologie changent de caméra aux coupes. Le fichier Blender seul ne contient pas le Mont. La [vérification après réouverture](Controle/blender.json) couvre les 152 180 clés et 150 poses de contrôle.

## Refaire les contrôles

Les commandes partent de la racine de cette archive, dans une copie de travail distincte pour garder les originaux.

| Étape | Sources et dépendances |
|---|---|
| Itinéraires et poses | `Atelier/chemins.py Controle/reseau-apres.json` puis `Atelier/cameras.py` sous Python avec NumPy et SciPy |
| Modèle | `Atelier/blender.py --verifier` puis `Atelier/controle.py` et `Atelier/constats.py` avec bpy 4.5.17, NumPy 1.26 et SciPy |
| Films | `Atelier/maillage.py` prépare un cache de travail, puis `Atelier/film.py` utilise une carte NVIDIA, Mitsuba 3.8.0, Dr.Jit 1.3.1, Pillow et imageio-ffmpeg. Les films déjà présents et vérifiés sont conservés. |
| Images | `Atelier/ciels.py` récupère les ciels Poly Haven, puis `Atelier/photographies.py` produit les tirages dans un dossier Photos vide avec Blender et OptiX. |
| Vérifications | `Atelier/lecture.py` avec FFmpeg et ffprobe compare les deux montages caméra. Les 41 plans conservés ont des poses strictement identiques. Les neuf autres films ont été recalculés. |
| Édition | `Atelier/visite.py .`, `Atelier/test_visite.py .` et `Atelier/carnet.py` utilisent Pillow, FFmpeg, Playwright, Chromium, ReportLab et les polices Liberation. Le fond de plan est récupéré depuis la visite existante ou les données V62. |

Voir les [conditions d’utilisation](DROITS.md) et [crédits](Droits). Les bibliothèques logicielles conservent leurs licences respectives.
