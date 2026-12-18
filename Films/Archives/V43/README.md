# Mont-Saint-Michel · La barbacane du Châtelet

**V43 · Au sud de la Merveille, entre le Grand Degré et le parvis**

[Feuilleter le carnet de huit planches](Mont-V43.pdf) · [Télécharger l’atelier](Mont-V43-Atelier.zip) · [Récupérer le master Blender](telecharger.py)

![Le palier ouest et la courtine vus depuis la cour. Étude de matériaux sous un éclairage de contrôle.](Images/Matiere-Cour.jpg)

## Ouvrir la restitution

Décompresser l’atelier et ouvrir **Comparer.html** dans un navigateur. Les six paires de vues utilisent les mêmes caméras, une lumière identique par paire et une palette simplifiée. Faire glisser le trait de comparaison pour révéler les surfaces précédentes. Les trois études [dans la cour](Images/Matiere-Cour.jpg), [au droit du petit degré](Images/Matiere-Degre.jpg) et [depuis le seuil](Images/Matiere-Porte.jpg) emploient les matériaux de la scène. Les rendus isolent les ouvrages sous une lumière de contrôle. La découpe du décor limite notamment la vue à travers la porte.

Ouvrir **Coupes.html** pour déplacer une coupe ouest-est par pas de 2,5 cm. Quatre repères donnent accès au palier, au parapet, aux deux surfaces de la cour et à l’avant-porte. Les deux bandes de vol peuvent être isolées.

Dans le dossier décompressé, exécuter `python3 telecharger.py` avec Python 3.9 ou supérieur. Prévoir 1,6 Go disponibles et une connexion à GitHub. Le programme vérifie les empreintes des fichiers présents et préserve tout fichier différent. L’option `--verifier` contrôle les données sans assembler de nouvelle copie.

Ouvrir **Angle/Scenes/Mont-V43.blend** dans Blender 4.5 LTS. Garder **Tournage/Traverse-Tournage.blend** à son emplacement relatif. Le premier fichier pèse 350 956 317 octets et la bibliothèque commune 759 759 727 octets. L’archive de consultation contient le programme de récupération et les mesures. Les fichiers Blender sont distribués en blocs.

## Ce qui change

La [V42 de la PR 43](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/43) exposait la pente du terrain à l’ouest de l’avant-porte. Un muret en biais passait au travers du futur palier. Le long de la rive est, la cour ouvrait sur le vide. La V43 relie l’épaulement ouest, son petit escalier et la courtine orientale à l’arc existant. Trois contreforts reprennent la silhouette de l’élévation de Corroyer. Deux bornes rejoignent les extrémités de la corde du parvis.

Le dessin du petit degré s’appuie sur les plans de 1877 et de 1910. Le détail des 19 et 5 hauteurs, le fruit du mur, le découpage des créneaux, la profondeur des contreforts et les parties cachées sont des hypothèses. Les UV et les matériaux s’appuient sur les ressources du master. L’atelier reprend les outils de maillage de la [PR 40](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/40).

La collection **V43 • Barbacane du Châtelet** contient dix objets. Pour revenir à l’état précédent, désactiver la collection en vue et au rendu, puis désactiver le modificateur **V43 • Emprises remplacées** sur **Murets, terrasses et garde-corps**. Il masque les corps de 22 tronçons et leurs 22 chaperons. Les [centres et les altitudes](Mesures/emprises.csv) identifient les 44 parties retirées du rendu. Les 120 autres maillages extraits dans ce secteur gardent les mêmes triangles et indices de matériaux. Les raccords V40, la tour Boucle de la V41 et le passage nord-est de la V42 restent dans le master.

## Ce que montre le LiDAR

Les périmètres L15, L30 et L33 proviennent des [cellules de l’audit](Mesures/cellules.csv). Le premier diagnostic de L15 retenait 110 échos sur des surfaces jugées stables. Le contrôle final compare les deux états aux **135 premiers retours de classe bâti** dans les mêmes neuf cellules. Aucun point de cet échantillon n’est exclu en fonction de l’écart.

| Emprise | Retours | Écart vertical médian absolu V42 | V43 | 90ᵉ percentile vertical V43 | Distance 3D médiane V43 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Palier ouest L15 | 135 | 4,441 m | 0,047 m | 0,173 m | 0,021 m |
| Îlot de cour L30 | 67 | 2,603 m | 2,603 m | 2,726 m | 0,886 m |
| Îlot de cour L33 | 42 | 2,575 m | 2,575 m | 2,700 m | 0,795 m |
| Rive est, toutes classes | 964 | 3,670 m | 1,187 m | 4,174 m | 0,066 m |
| Secteur de 13 × 14 m, toutes classes | 4 216 | 2,786 m | 1,316 m | 7,937 m | 0,078 m |

Le [bilan détaillé](Mesures/bilan.json) distingue la médiane des écarts signés (med), la médiane des valeurs absolues (abs) et leur 90ᵉ percentile (p90). La colonne delta du [fichier de mesures](Mesures/residus.csv) est l’altitude du premier triangle depuis le haut moins l’altitude IGN. La distance 3D utilise le triangle le plus proche. Cette distance peut être petite sur un mur même si la différence verticale est grande. Les groupes du tableau se recouvrent. Le champ cadre limite le rectangle élargi à la classe 6, le champ ensemble reprend tous les premiers retours dans 42 ≤ X < 55 et 21 ≤ Y < 35. Le relevé guide la modélisation et sert au contrôle. Les écarts ne mesurent donc pas la précision absolue de la restitution.

Sur L15, l’écart vertical médian absolu tombe à **4,66 cm**. Les bandes 21 et 22 donnent respectivement 3,40 cm et 6,02 cm. Un écho conserve une différence verticale de 2,01 m, à 8,6 mm d’une face du parapet. Il reste à identifier les deux surfaces voisines vers 54,4 m dans la cour. Les photos consultées ne tranchent pas leur usage. Le sol y est conservé. Le prochain contrôle devrait aussi porter sur le couronnement du Châtelet, décalé de +2,15 m dans l’[audit initial L21](Mesures/ecarts.csv).

## Vérifier les raccords

- [Sept tracés sous la porte](Mesures/passage.csv) couvrent 2 177 positions. Le sol reste à la même cote. Hauteur libre minimale de 2,932 m. Les 465 contrôles à l’est, au pied de la courtine, gardent également leur altitude.
- [Trois profils par volée](Mesures/degre.csv) donnent des contremarches de 17,6 à 18,8 cm. Les deux raccords supérieurs présentent moins d’un centimètre de différence. Les [contrôles de couverture](Mesures/controle.json) sondent les abords des piédroits sur 47 610 positions. Ce contrôle par rayons verticaux ne démontre pas la solidité interne des ouvrages.
- La [caméra V27 du master](Mesures/camera-master.csv) et le [trajet V26](Mesures/Trajet-V26.csv) restent à distance de la nouvelle collection. Leurs 2 304 et 2 880 positions ne traversent pas la porte. Les sept profils sont des contrôles géométriques, indépendants du film.

## Reproduire les contrôles

Pour comparer les deux masters, placer également **Passage/Scenes/Mont-V42.blend** à côté d’Angle, en conservant la même bibliothèque Tournage. Exécuter les commandes depuis la racine de l’atelier. L’environnement de référence utilise Python 3.11, bpy 4.5.17 et NumPy 1.26. Les figures et le carnet utilisent Matplotlib, Pillow, ReportLab, Open Sans et Liberation Serif. La variable POLICES peut désigner la racine des dossiers open-sans et liberation.

~~~sh
python3 Atelier/extraire.py Passage/Scenes/Mont-V42.blend avant
python3 Atelier/integrer.py Angle/Scenes/Mont-V43.blend
python3 Atelier/mesurer.py
python3 Atelier/verifier.py
python3 Atelier/profils.py
python3 Atelier/figures.py
python3 Atelier/coupes.py
python3 Atelier/relief.py 1240 10
python3 Atelier/matieres.py Angle/Scenes/Mont-V43.blend 1440 12
python3 Atelier/carnet.py
~~~

Pour régénérer le modèle dans une copie de travail où la cible est absente, employer `python3 Atelier/integrer.py Passage/Scenes/Mont-V42.blend Angle/Scenes/Mont-V43.blend`. La reconstruction écrit ses propres métadonnées et empreintes. L’extraction utilise l’image 398. Les résultats d’origine peuvent être contrôlés avant toute modification avec `shasum -a 256 -c SHA256SUMS`.

## Sources et droits

[© IGN, LiDAR HD 0367-6847, vol du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0](Droits/IGN.md) · [Photographie de Tanya Dedyukhina, CC BY 3.0 et plans de Corroyer et Gout](Droits/Barbacane.md) · [Droits sur les apports du projet](DROITS.md).

Origine Lambert-93 à 367 760 m / 6 846 810 m. Altitudes IGN69. Le fichier lidar.npz contient des extraits de la dalle. Le script Atelier/nuage.py permet de les régénérer depuis le LAZ d’origine avec laspy et lazrs.

Les contrôles JavaScript sont facultatifs. Depuis le répertoire contenant les deux fichiers HTML, les commandes `node Atelier/tests/comparer-test.js` et `node Atelier/tests/coupes-test.js` vérifient les six paires d’images, le déplacement de la séparation, le choix des bandes et les 640 positions de coupe. Les lecteurs fonctionnent sans installation et sans réseau.
