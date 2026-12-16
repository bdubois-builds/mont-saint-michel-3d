# Reproduire l’étude des niveaux

Le point de départ est [le master des Trente-Cierges](../../Trente-Cierges), état du dépôt 80b8bb5f35b56d1fd41afa7f130439dfbbca58fc. Garder les salles sous une même racine, au niveau du dossier Niveaux-Nord. Le script restaurer_visite.py de cette édition suffit pour voir le nouveau master. Pour recalculer les relevés depuis leur état initial, récupérer aussi Trente-Cierges/Mont-Saint-Michel-Trente-Cierges.blend. Son SHA-256 figure dans Reperes.json. MASTER_NORD permet de préciser son chemin. Les liens relatifs doivent rester résolus.

Exécuter depuis une copie de Niveaux-Nord. Prévoir plus de 1 Go pour les dépendances du master et 500 Mo supplémentaires pour les fichiers temporaires. Les scripts remplacent les produits dérivés de la copie de travail. Le master de départ est ouvert en lecture. Le Python désigné par B dispose de bpy 4.5.17 LTS, numpy 1.26 et shapely 2.1.2. Le second Python utilise numpy, reportlab, Pillow, PyMuPDF récent avec prise en charge des champs de formulaire, ezdxf, Playwright et Chromium. Les polices Noto Sans et Noto Serif sont dans /usr/share/fonts/truetype/noto ou dans le répertoire NOTO.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 Atelier/references.py
"$B" Atelier/prelever.py
"$B" Atelier/sonder.py
"$B" Atelier/appuis.py
"$B" Atelier/mortier.py
"$B" Atelier/seuils.py
python3 Atelier/analyse.py
python3 Atelier/dessins.py
"$B" Atelier/escaliers.py
"$B" Atelier/epreuves.py
python3 Atelier/carnet.py
python3 Atelier/lecteur.py
python3 Atelier/test_lecteur.py
python3 Atelier/verifier.py
"$B" Atelier/verifier.py --blender
```

Après une régénération, les fichiers Blender peuvent changer d’empreinte même à géométrie constante. Mettre alors à jour la longueur et le SHA-256 du dernier élément LIENS dans le restaurateur pour préparer une nouvelle édition. SHA256SUMS est le registre de l’édition distribuée. Ne pas comparer les octets des rendus obtenus sur des machines différentes.

## Géométrie et trajets

Reperes.json donne les matrices. Le repère des Hôtes place X vers l’est du projet et Y vers le nord. Z conserve le niveau mondial de la maquette. Les transformations sont évaluées sur l’architecture statique. Les six courbes d’animation de chaque caméra sans contrainte fournissent sa pose à chaque image. La scène 00 livre 1 736 objets maillés visibles au rendu dans la zone des sondes, avant modificateurs, hors volume atmosphérique. Les plans de coupe utilisent le filtre architectural de l’Atlas et une simplification de 4 mm. Les mailles et profils intermédiaires dans calculs sont reproductibles et absents de la distribution.

La scène 04 désigne ici un sondage construit, indépendant des poses de caméra. Le champ Distance_en_plan_m du fichier brut y commence à −2,50 m pour garder l’origine de l’axe d’entrée. Le lecteur et les DXF ramènent la première station à zéro. Le pas est de 25 mm. Pour les trois caméras, la normale en plan est calculée sur six intervalles, avec repli sur l’orientation de l’objectif à l’arrêt. La hauteur libre est la différence entre les premiers points de rencontre verticaux au-dessus et au-dessous de chaque rayon. À chaque point, le lecteur conserve la plus faible des cinq hauteurs. La position de la caméra n’est pas un volume piéton. Les sondes ne garantissent aucune continuité entre les points.

Volées.csv retient les sauts centraux de plus de 65 mm en valeur absolue. Les sauts contigus de même sens sur le chanfrein de la première marche de l’Aquilon sont réunis sur la ligne latérale. Le signe et un espacement de plus de 22 images séparent les volées de cette animation. La médiane sur cinq stations et trois lignes, centrée six images avant et après la volée, fournit ses niveaux. Les sauts bruts de Resultats.json comprennent six passages de bord sur le socle et un saut dédoublé à l’Aquilon. Pile.json mesure la distance en plan à la projection des triangles de m0559 croisant une tranche de Z = 71,792 à 72,320 m. L’analyse porte sur les images 5 011 à 5 160. Le retournement de la caméra inverse la normale.

Les treize liaisons dans Passages.json proviennent de l’édition antérieure. Seuls les champs controle sont nécessaires. Les chemins de visite de cet inventaire historique renvoient aux dossiers de création. Seuils.csv associe les points à la position de caméra la plus proche en XYZ en prenant le sol comme Z. Controle-seuils.csv contrôle directement les 128 points, puis les trois stations T dans le nouveau master. Chaque verticale centrale est entourée de huit rayons à chacun des rayons de 5, 10, 15 et 20 cm. Si le point central diffère de la cote attendue de 35 mm ou plus, Appuis.csv choisit sur le premier cercle acceptable le point de plus faible écart absolu. Les coordonnées originales et les positions des escaliers ne changent pas.

## Calage historique

Les colonnes Ligne_depart et Ligne_arrivee comptent les pixels depuis le bord haut du JPEG. Les huit intervalles de la Merveille proviennent de l’Atlas, C31 et T478 du contrôle de l’avant-salle. Les lectures des paliers de C58, C59 et T478 et du sol sud de T478 complètent ces bases. Pour retrouver les pointés, regarder près de u = 360 à 510 sur C58, u = 1 220 à 1 287 sur C59, u = 1 200, 1 290, 1 379 et 1 670 sur T478. Les barres de C31 et T478 vont respectivement de 466 à 897 pour 10 m et de 1 360 à 1 683 pour 30 m. La ligne de référence de T478 est distincte du zéro de Blender. Les seules comparaisons emploient des différences sur un même document. Les résultats dépendent du choix des sols homologues.

Atelier/references.py vérifie les huit fichiers locaux à l’aide de Sources.csv. L’argument facultatif désigne une racine possédant les trois registres Atlas, Raccord-TC et Hotes pour recréer la liste. Les clichés H017 et H031 sont les originaux de Wikimedia Commons, 7 360 × 4 912 pixels. Le PDF les cadre lors de la mise en page.

