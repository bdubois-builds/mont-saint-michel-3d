# Le village du Mont-Saint-Michel · V59

[Le carnet de restitution](Carnet.pdf) · [La visite à télécharger](Regarder-V59.html) · [L’atlas à télécharger](Atlas.html) · [Les tirages 4K](Photos/) · [Les scènes Blender](Village/Scenes/) · [Les crédits](Droits/Village.md)

## Découvrir le modèle

Télécharger **Regarder-V59.html** avec le bouton de téléchargement de GitHub. L’ouvrir dans un navigateur. Les aperçus et les photos témoins sont intégrés. Le tirage en pleine définition et la notice sont accessibles en ligne. Dans la sauvegarde complète, ouvrir **index.html** pour utiliser les fichiers locaux. Le plan permet de retrouver les cadrages. Les seuils ouvrent les scènes correspondantes. Les vues d’une même façade et les photos de comparaison ne coïncident pas nécessairement en perspective ou en date.

Le carnet présente **20 vues extérieures et 12 intérieures**, calculées en 3 840 × 2 160 avec Blender 4.5.17 LTS et Cycles. Commencer par [la vue d’ensemble](Photos/R01.jpg), [la Grande Rue](Photos/R05.jpg), [la ruelle des Cocus](Photos/R08.jpg), [les joints de zinc](Photos/R14.jpg) et [les fenêtres de cour](Photos/R21.jpg). Le sommaire du PDF est cliquable. Les liens des tirages du PDF utilisent GitHub.

**Atlas.html** contient un plan autonome, consultable hors connexion. Sélectionner un immeuble ou un tronçon pour retrouver les dimensions issues du modèle, les interventions et les mesures de l’axe antérieur. Les itinéraires révisés de Gabriel et de la tour Basse peuvent être superposés au tracé initial. La surface IGN comprend les constructions et la végétation.

| Lieu | Ouverture de la visite | Portée de la restitution |
|---|---|---|
| [La Mère Poulard](Photos/H01.jpg) | R02 ou R03 | Cuisine, cheminée, cuivres et salle basse. La communication des deux pièces et le mobilier de la salle sont interprétés. |
| [Logis Tiphaine](Photos/T01.jpg) | R16 | Chambre à baldaquin, armures, croisée et cabinet boisé. Le repère du verger situe le quartier et reste approximatif. |
| [Saint-Pierre](Photos/S01.jpg) | R15 | Nef, bas-côté, tribune, chœur et chapelle. État du retable avec croix. Les verres et les statues sont stylisés. |

Ces espaces sont construits en volume dans trois scènes locales. Le changement de scène conserve la lecture des seuils. Les sources ne permettent pas de garantir le placement de chaque pièce derrière sa façade. Il n’y a pas de traversée continue en collision depuis la rue, ni d’intérieur nouveau pour chaque maison.

## Sauvegarder et ouvrir dans Blender

Pour constituer une sauvegarde depuis le dépôt, récupérer uniquement **sur_ssd.py** puis lancer depuis le dossier de destination avec Python 3.9 ou plus récent.

~~~sh
python3 sur_ssd.py --dossier Mont-V59
cd Mont-V59
python3 telecharger.py
~~~

Depuis une archive V59 déjà décompressée, se placer à côté de **telecharger.py** et lancer seulement la dernière commande. Conserver la hiérarchie. La restauration récupère et vérifie les bibliothèques V19 et V58 déjà publiées, environ 1,6 Go supplémentaires. Les fichiers présents avec une empreinte différente sont préservés et signalés. Le téléchargement suppose l’accès au dépôt.

- **Village/Scenes/Demeures.blend** contient les trois scènes intérieures éditables, sans dépendance aux maquettes extérieures.
- **Village/Scenes/Village.blend** rassemble les quatre scènes. Il utilise Demeures.blend et les bibliothèques restaurées dans Accords/Scenes et Tournage. Dans Blender, choisir la scène en haut à droite, puis la caméra active avec le pavé numérique 0. Les flèches gauche et droite passent entre les repères de la chronologie, à partir de 398 pour le village et de 1 pour les intérieurs.
- **V59 • Itinéraires • contrôle** contient 348 courbes en coordonnées locales. Activer le moniteur de la collection dans le gestionnaire de scènes pour examiner les tracés, qui sont exclus du rendu. Le modèle V58 et ses archives restent intacts.

## Ce qui a changé

Les [fiches des maisons](Donnees/Maisons.csv) et [la liste des voies](Donnees/Rues.csv) décrivent le périmètre du modèle. Cet inventaire ne certifie pas l’exhaustivité cadastrale du village réel.

- Les 76 bâtiments numérotés ont une couverture. 60 reçoivent un calepinage en 3D, 5 gardent leur couverture d’ardoise détaillée et 11 sont entièrement en zinc. Le contrôle inclut 10 ouvrages annexes. Les nouveaux pans portent au total 230 948 ardoises. Les 19 souches reprises comptent 4 970 briques. La campagne détaille aussi 329 mitrons. Sur la nef de Saint-Pierre, 9,52 m² de remplissage non plan gardent la texture de couverture.
- Les sondages des façades portent sur 1 178 vitrages, dont 113 vitrines volontairement préservées. Les ajouts comprennent 606 rejets d’eau, 129 voilages, 54 barres forgées, 27 jardinières et 4 petits châssis de cour. Les châssis des maisons 069 et 071 et les implantations de décor relèvent d’hypothèses. Les retours et les boiseries déjà complexes restent dégagés.
- Les 348 tronçons couvrent 2 742,96 m en projection, dont 121 tronçons d’escaliers. Le pavage et les marches du projet sont réutilisés. 39 objets reçoivent les nouveaux traitements de surface en conservant leur géométrie. Une carte intégrée différencie l’usure au fil de la rue, les joints et les rives. 81 éclats de granit et 13 petits groupes de mousse occupent des joints sondés.
- Les 10 842 stations initiales donnent 10 766 appuis sur l’axe et 10 826 sur le profil dans la fenêtre de ±27 cm. Les 76 écarts axiaux ont un appui en contre-épreuve. Les résultats bruts restent dans [voies.json](Controle/voies.json). Le contrôle incluant les ouvrages en élévation [parcours.json](Controle/parcours.json) a fait ressortir des conflits avec les parapets et quelques éléments de décor.
- Le tracé de visite reprend 90 tronçons, y compris les raccords partagés. À Gabriel, la boucle passe sur les dalles du moulin et rejoint le degré. La courte antenne de la tour Basse s’arrête avant la courtine. [Les 388 points repris ou vérifiés](Controle/liaisons.json) ont un contact au sol. Sur 214 points intermédiaires à Gabriel, 211 touchent un dessus et 3 un chant de dalle. Ces rayons ne garantissent ni la largeur de passage, ni l’accessibilité, ni la continuité de toutes les collisions.

## Reproduire les tirages

Les scènes s’ouvrent dans Blender 4.5 LTS. Pour les scripts de calcul, utiliser Python 3.11 avec bpy 4.5.17, numpy inférieur à 2, scipy, shapely 2.1.2 et Pillow. Le rendu livré utilise OptiX sur GPU NVIDIA, AgX, des ciels HDRI Poly Haven vérifiés et un soleil orienté. Le ciel procédural des fichiers de travail permet une ouverture légère. Pour retrouver les éclairages du carnet, exécuter depuis la racine dans un dossier de sortie neuf.

~~~sh
python3 Atelier/prises.py Village/Scenes/Village.blend Tirages 3840 80 R01 R05 R12
python3 Atelier/prises.py Village/Scenes/Demeures.blend Tirages 3840 88 H01 S01 T01
~~~

Les 32 prises sont décrites dans [Cameras.csv](Donnees/Cameras.csv) et dans [Donnees/Prises](Donnees/Prises/). Le champ **exposition** indique la valeur effective. Le champ **ev** des métadonnées de prise conserve le décalage de repérage. La valeur de la courbe de film à l’image 398 a été conservée pour les premières vues puis fixée explicitement dans **Atelier/exposition.json** avec les ajustements des ruelles et des toitures. Des différences minimes avec les JPEG publiés sont possibles selon le GPU.

Pour réassembler à partir des bibliothèques, travailler dans une copie sans les fichiers de sortie et conserver les données de l’Atelier. Les programmes protègent les fichiers Blender déjà existants. Les rapports de contrôle sont réécrits lors d’une régénération.

~~~sh
python3 Atelier/pieces.py Village/Scenes/Demeures.blend
python3 Atelier/village.py Village/Scenes/Etude.blend
python3 Atelier/assembler.py Village.blend $(cat Controle/selection.txt)
~~~

Le fichier Étude est intermédiaire. Le dernier script ajoute les courbes et les repères sans changer les maillages rendus. Les scripts de contrôle parcours.py, sols.py et liaisons.py prennent le chemin du fichier Étude en argument. Les données de l’étape de recalage sont conservées dans Atelier/chemins.json. La révision des axes est décrite par Bureau/axes.py et Bureau/relief.py. Dans une copie de travail, la commande `python3 Bureau/visite.py .` régénère la visite locale, Bureau/atlas.py reconstitue le plan et Bureau/carnet.py le PDF avec ReportLab et les polices Open Sans et Liberation Serif.

## Sources et droits

Les documents de [l’inventaire](Donnees/Corpus.csv) sont distingués des liens vidéo simplement signalés. Le dépouillement a porté sur une sélection de photographies, les extraits vidéo disponibles et des séquences des deux films Commons répertoriés dans les [crédits du village](Droits/Village.md). Les 18 photos jointes conservent leur licence. La [table de positions](Donnees/Positions.csv) conserve à la fois les positions initiales et la reprojection des coordonnées de prise de vue.

L’édition s’appuie sur la [V58](../V58/) et les [25 fusions](Controle/Fusions.json) antérieures à la V59. Voir [DROITS.md](DROITS.md), les [crédits](Droits/), les mentions IGN, les licences des photographies et des logiciels, ainsi que [© contributeurs OpenStreetMap, ODbL](https://www.openstreetmap.org/copyright). Les nouveaux tracés dérivés des axes publics conservent l’ODbL.
