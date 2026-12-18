# Méthode du contrôle

Ce contrôle porte sur le Mont extérieur. Il compare le [master V39](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d77c53d043230d47081f20319b0ea671098ce8a6/Films/Archives/V39) et une seconde lecture après application, en mémoire, de la [variante du jardin sud](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/90572f378e4e6a0bf6d6d5494fa2698c44848712/Films/Archives/Jardin-Sud). L’étude de couverture du chevet de la PR 37 reste séparée. Les deux empreintes du master et de sa bibliothèque sont vérifiées dans geometrie.py.

## Repère et données

LiDAR HD © IGN, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. [Télécharger la dalle](https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz). L’empreinte de la source est dans Mesures/dalle.json. Ajouter 367 760 m à X et 6 846 810 m à Y pour obtenir du Lambert-93 (EPSG 2154). Les altitudes sont en mètres IGN69. Nord en haut. Le fichier compte 14 791 744 échos, dont 3 096 184 dans le carré local de 380 m. Le nombre décodé concorde avec l’en-tête de la dalle. Les seuls contrôles par bande utilisent les passages 21 et 22 de cette acquisition.

Le calcul compare des surfaces, avec des limites de visibilité. Les seuils généraux de l’IGN, 50 cm en plan et 10 cm en altitude pour l’erreur quadratique moyenne, ne sont pas des garanties à l’échelle d’une pierre. Des surfaces du Mont ont déjà été ajustées à ce relevé. Les deux bandes ne remplacent pas une seconde campagne indépendante.

## Altimétrie

1. Extraction de la géométrie à l’image 398, masques et modificateurs de rendu actifs, en coordonnées monde. Projection verticale des triangles par interpolation barycentrique, au centre de pixels de 10 cm. La surface la plus haute est conservée. La mer illustrative, le volume atmosphérique, les instances de collection et les principaux objets de végétation sont écartés. Des ornements ou des plantations mêlés à d’autres maillages peuvent rester. Cette projection simplifiée ne reproduit ni les transparences ni les déplacements du matériau au rendu.
2. Les premiers retours du fichier dans |X| < 158 m, |Y| < 148 m et Z ≥ 6 m servent à l’analyse. Pour la statistique, on retient les classes 2 (sol) et 6 (bâti) séparément. Les classes 1 et 67 restent disponibles en coupe. Pour un point, l’écart signé est Z de Blender moins Z du laser. Le point n’est retenu dans les statistiques stables que si les 9 × 9 pixels voisins sont à 4 m ou davantage avec une amplitude inférieure à 1,50 m. Ce filtre atténue les effets des arêtes. Aucun recalage global n’est appliqué.
3. Par classe et carré de 1 m, au moins cinq retours stables, valeur absolue de l’écart médian ≥ 1 m, médiane des distances signées à l’enveloppe locale ≥ 0,60 m, écart absolu médian à la médiane ≤ 0,28 m et étendue des Z laser ≤ 2,35 m. Les carrés de même signe se touchant par un bord ou un coin forment un groupe à partir de quatre carrés. Cette méthode cible les plages continues et écarte certains fleurons, arêtes et murs minces.
4. Deux bandes concordent si chacune donne au moins cinq retours, une médiane du même signe d’au moins 0,80 m en valeur absolue, et si les deux médianes diffèrent de moins de 0,60 m. Le tri privilégie cette concordance, puis le produit de la surface en cellules par l’amplitude de la médiane. Le nom d’objet est celui qui recouvre le plus d’échos du groupe. Il aide à retrouver la zone. Un toit absent, un surplomb ou une erreur de classification peut expliquer un grand écart attribué à un pavé.
5. Les fichiers v39.json et jardin.json donnent toutes les populations et quantiles. La carte des hauteurs conserve la V39. La fenêtre commune jardin_sol contient 15 154 échos de sol du secteur élargi du jardin, entre 33 et 45 m. L’écart absolu médian passe de 1 à 3 cm, le centile 90 de 12 à 14 cm et le nombre d’écarts supérieurs à 1 m de 185 à 166. Les légères variations du sol reflètent aussi la nouvelle matière du chemin. Elles ne justifient pas un déplacement global du pré.

## Murs et garde-corps

A désigne la V39 et M la variante. Les identifiants des groupes peuvent changer entre les deux. Pour le suivi, comparer les paires de segments. Le contrôle distingue trois analyses.

- **Faces et objets.** Pour les objets maillés sélectionnés au rendu, les faces quasi verticales d’au moins 0,15 m² sont comparées par l’ensemble de leurs sommets monde arrondis au millimètre. Les faces opposées d’éléments adjacents expliquent de nombreuses coïncidences. Les seuls objets ayant une géométrie entière répétée selon l’empreinte des sommets et de la topologie sont des éléments de pelouse. Le registre parois.csv recherche également les grands pans quadrangulaires presque verticaux de même orientation. Il donne 21 618 couples de pans voisins, y compris des doublages, des tableaux de baies et des fondations. Ils ne s’ajoutent pas au compte des conflits. Relire par exemple le mur de la Croix et le glacis V29, avec 7,96 m en commun et 5,4 cm de décalage, avant de qualifier un doublon.
- **Lignes de couronnement.** 4 527 faces de tête visibles du réseau initial dans la V39 et 4 282 avec le jardin. Les anciens corps sont masqués par endroits. On ajoute 85 segments des axes V29, 116 profils V33 et les dessus identifiables des parapets, des courtines et des couvertines V24 à V26 et du jardin. La largeur de la V29 est nominale, celle de la V33 reprend le débord du chaperon. Les 215 nouveaux chaperons du jardin sont inclus. Les segments M suivis de chiffres renvoient aux faces source du réseau, P aux axes V29, T aux profils V33 et F aux faces évaluées des autres objets. Leurs noms et sommets sont fournis par axes-M.csv. La série de groupes M01, M02, etc. est distincte de ces clés.
- **Recouvrement.** Le filtre compare les axes proches et parallèles à environ 12° près, avec plus de 25 cm et de 35 % de la plus courte portée en commun, un jeu inférieur à 38 cm et un écart de niveau inférieur à 82 cm au milieu. Il retient aussi les quasi-superpositions à moins de 8 cm, angle inférieur à environ 4,4° et plus de 68 % de recouvrement longitudinal, même lorsque les niveaux diffèrent. Les continuités de 28 mm du générateur initial sont ainsi écartées. Les profils de remplacement à l’intérieur d’un même ouvrage ne sont pas comparés entre eux dans ce filtre. Regroupement spatial à 2,25 m dans XYZ par famille de jeu. Le cumul de longueurs sert au tri, des tronçons peuvent y contribuer plusieurs fois.

Les tablettes de l’ancien réseau sont des prismes de 10 cm. Leurs quadrilatères sont intersectés en plan puis découpés selon les deux plans d’altitude. Une rencontre est signalée si la surface commune où la différence verticale reste inférieure à 9,8 cm dépasse 50 cm². Ce test tient compte des rampes. Il ne prouve ni une erreur historique ni un doublon de l’ensemble du mur. Les profils mixtes restent à contrôler en coupe. Une valeur de jeu négative décrit un recouvrement horizontal seulement.

Le dégagement est un indicateur de visibilité en plongée. On compare neuf points de chaque axe à l’enveloppe avec une tolérance de 13 cm. Le groupe reçoit la moyenne des moins bons scores de chaque paire. Un indice supérieur à 0,65 fait remonter les intersections dans la liste. Les lignes longues et proches sans collision remontent si leur cumul atteint 5 m, le jeu médian est ≤ 16 cm et la différence de hauteur médiane ≤ 40 cm. Lire une vue du chemin avant toute dépose.

## Refaire le calcul

Depuis ce dossier, définir V39 et LAZ vers la scène et la dalle. Conserver la bibliothèque Tournage à côté du dossier Choeur. JARDIN désigne le dossier Atelier de la PR 38. BPY lance Python 3.11 avec bpy 4.5.17, NumPy 1.26 et laspy 2.7 avec lazrs 0.9. Les étapes hors Blender utilisent Python 3.12 avec NumPy 2.3, SciPy 1.17, Pillow 13 et ReportLab 4.4. Installer les fontes Open Sans et Liberation Serif aux chemins indiqués dans carnet.py pour refaire le PDF.

```sh
A="$PWD/Atelier"
mkdir -p calcul
cd calcul
g++ -std=c++17 -O3 -fPIC -shared -o vue.so "$A/vue.cpp"
"$BPY" "$A/lire_ign.py" "$LAZ"
"$BPY" "$A/geometrie.py" "$V39" "$JARDIN"
python3 "$A/ecarts.py"
python3 "$A/murs.py"
python3 "$A/contacts.py"
python3 "$A/parois.py"
python3 "$A/synthese.py"
python3 "$A/carnet.py"
python3 "$A/carte.py"
"$BPY" "$A/repere_3d.py"
python3 "$A/verifier.py" ../Mesures .
```

Le test de la carte, facultatif, emploie Playwright et Chromium. Il charge le HTML directement en mémoire et coupe le réseau. Le carnet et la maquette sont composés pour cette révision et ces identifiants. Revoir titres, repères et textes avant de les utiliser sur un autre état. Les fichiers Sources contiennent les axes et profils d’exécution des terrasses et les images 515 à 801 de la trajectoire de contrôle V25.

## Vérifier une prochaine scène avant le rendu

Depuis le dossier du contrôle, utiliser la référence brut0.txt pour la V39 ou brut1.txt pour la version avec jardin. Le contrôle s’applique au réseau historique dont le nom, le matériau et les profils restent reconnus.

```sh
"$BPY" Atelier/extraire_murets.py "$NOUVELLE_SCENE" nouvelle.txt
python3 Atelier/garde.py Mesures/brut1.txt nouvelle.txt
```

Le script renvoie 1 en cas de nouvelle paire nécessitant une relecture, 0 si la liste n’augmente pas. L’empreinte géométrique des paires conserve les multiplicités même si les indices changent. Une paire corrigée mais encore proche est à relire. Les faces affichées sont celles du modèle évalué. Le test avec --test injecte en mémoire une copie identique puis décalée de 8 cm. Pour les nouvelles collections ou les murs d’une autre génération, refaire également l’inventaire général. Aucun test n’est branché automatiquement sur les exports du film.

[Crédits et licences du modèle](Droits/Credits-modele.md) · [Conditions des nouveaux apports](DROITS.md) · [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)
