# Mont-Saint-Michel · Le passage de la Merveille

**V42 · Reprise de l’angle nord-est de l’abbaye**

[Voir les sept planches](Mont-V42.pdf) · [Télécharger l’atelier hors ligne](Mont-V42-Atelier.zip) · [Récupérer le master](telecharger.py)

## Examiner le raccord

Décompresser l’atelier et ouvrir **Comparer.html**. Le curseur fait apparaître la V41 à gauche et la V42 à droite. Six cadrages Cycles montrent la sortie côté jardin, les paliers, le mur extérieur, les deux débouchés et l’escalier. Les images de 1 240 × 744 pixels utilisent les triangles extraits du master rouvert, une palette commune de contrôle et une lumière fixe par paire. La coupe du décor en périphérie et l’éclairage simplifié limitent le jugement sur la lumière intérieure.

Le relevé montre une cour reliée au tablier, un chemin de ronde plus élevé et une surface inclinée entre les deux. La V41 exposait une partie du passage inférieur au ciel. La V42 restitue la cour à 51,93 m, la ronde à 54,75 m et la volée à flanc de mur. Le retour extérieur reprend la courbe au nord. Sur le côté est, un seul couronnement remplace deux pentes qui se croisaient. Les pavés du bas, les marches publiques et la caméra active restent en place.

Dans Blender, les dix objets de **V42 • Passage de la Merveille** emploient les matériaux de pierre, de couverture et de fer du projet. Pour retrouver la géométrie précédente dans une copie, désactiver la collection en vue et au rendu puis désactiver les deux modificateurs **V42 • Emprises remplacées** sur **Passage haut · barbacane** et **Murets, terrasses et garde-corps**. La bibliothèque commune reste inchangée. Les 126 objets des raccords de murs V40 et les interventions V41, dont la tour Boucle, restent dans le master.

## Relire les mesures

Les cellules L08 et L14 sont reprises de l’étude précédente. Chaque premier retour IGN de classe 6 dans ces cellules est inclus. Les nombres diffèrent de la liste de détection initiale, qui exigeait aussi des conditions de stabilité. La comparaison emploie exactement les mêmes retours dans les deux versions.

| Emprise | Points | Médiane verticale absolue V41 | V42 | 90ᵉ percentile vertical V42 | Médiane 3D V42 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retour haut L08 | 155 | 8,276 m | 1,25 cm | 4,50 cm | 1,19 cm |
| Cour L14 | 108 | 5,373 m | 5,13 cm | 20,35 cm | 3,96 cm |
| Cadre élargi, zones incluses | 1 213 | 5,407 m | 7,00 cm | 3,41 m | 3,75 cm |

Le [contrôle vertical](Mesures/residus.csv) mesure la différence signée entre le premier triangle rencontré depuis le haut et le point relevé. La colonne abs de [bilan.json](Mesures/bilan.json) donne la médiane des valeurs absolues. La colonne med conserve le signe. Le [contrôle 3D](Mesures/surface.csv) donne la distance au triangle le plus proche. Un point haut de parapet et un point bas de façade peuvent avoir la même position en plan. Parmi les 231 écarts verticaux supérieurs à 1 m, 210 points sont à moins de 20 cm du maillage en 3D. Sur les 1 213 points, 31 restent à au moins 20 cm d’une surface, avec un maximum de 36 cm. Le cadre va de 38,8 à 48,6 m en X et de 41,9 à 52,4 m en Y. Filtrer la colonne zone sur cadre pour éviter de recompter L08 et L14.

La distance 3D peut atteindre une surface voisine. Les mesures caractérisent l’ajustement au même nuage qui a servi au calage. Elles ne valident ni la précision absolue du LiDAR, ni les parties cachées, ni la totalité du Mont.

[Parcours V26](Mesures/camera.csv) · [Contrôles des liaisons](Mesures/controle.json) · [Objets et masques](Mesures/construction.json)

- Sur 453 positions de caméra et trois lignes de sondage du sol, les 1 359 comparaisons restent dans la tolérance de 2 mm. La distance minimale de la caméra aux nouveaux objets est de 50,8 cm. La hauteur libre minimale sous les ajouts est de 2,90 m sur l’axe et 2,82 m en tenant compte des deux sondages latéraux à 22 cm.
- Les sondages du retour haut et de la rive du pont vérifient les deux niveaux, joints compris, à 7,5 mm près. Les trois profils de la nouvelle volée donnent 16 hauteurs régulières de 17,6 cm.
- Le contrôle local compare les triangles évalués, leurs coordonnées et leurs indices de matériaux. Sur 115 objets de départ, seuls les deux objets masqués diffèrent. Aucune animation du film n’a été recalculée.

## Documents et incertitudes

Les [références des plans](Mesures/plans.csv) indiquent la cote de travail, le chemin du fichier, son identifiant Git et son empreinte SHA-256 dans le dépôt au commit d77c53d043230d47081f20319b0ea671098ce8a6. Les deux extraits utilisés sont ceux d’Édouard Corroyer, 1877, fig. 15, et Paul Gout, 1910, t. II, p. 388–389, plan après restauration. Les plans anciens renseignent les dispositions générales. Leurs échelles de présentation sont indépendantes.

La section des arcs, les appuis sous le passage, les pierres de parement, le nombre exact de marches, la ferronnerie et la baie du retour couvert restent interprétés. Deux prises de vue de face, une à chaque entrée, et une vue oblique depuis le palier haut permettraient de les vérifier. Le secteur L15 au sud de cette étude reste à examiner séparément.

[© IGN, LiDAR HD 0367-6847, vol du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0](Droits/IGN.md) · [Droits sur les apports du projet](DROITS.md) · [Sources graphiques](Droits/Licences-references.md). Origine locale en Lambert-93 à 367 760 m / 6 846 810 m. Altitudes IGN69. L’outillage de maillage reprend les primitives de la [PR 40](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/40). La base de travail est le [master V41 de la PR 42](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/42).

## Restaurer et contrôler

Avec Python 3.9 ou supérieur, depuis un dossier du SSD disposant d’au moins 1,6 Go libres, exécuter `python3 telecharger.py`. Le script reconstitue **Passage/Scenes/Mont-V42.blend** et **Tournage/Traverse-Tournage.blend**. Conserver ces deux répertoires côte à côte. Ouvrir le premier fichier dans Blender 4.5 LTS. L’option `--verifier` contrôle les blocs sans créer les scènes. Les blocs de la bibliothèque sont mutualisés avec la V19. L’atelier ZIP contient le script, l’index de contrôle, les documents et les données de travail. Le téléchargement des scènes requiert l’accès au dépôt ou les blocs locaux des deux versions.

Les commandes ci-dessous partent de la racine de l’atelier, avec Python 3.11 équipé de bpy 4.5.17, NumPy et Shapely 2.1, puis Matplotlib, Pillow et ReportLab pour les figures et le carnet. Restituer également la V41 dans le même dossier avec son propre script de téléchargement. Les deux scènes partagent la bibliothèque V19.

~~~sh
python3 Atelier/extraire.py Calage/Scenes/Mont-V41.blend avant
python3 Atelier/integrer.py Passage/Scenes/Mont-V42.blend
python3 Atelier/mesurer.py
python3 Atelier/verifier.py
python3 Atelier/surfaces.py
python3 Atelier/profils.py
python3 Atelier/figures.py
python3 Atelier/relief.py 1240 12
python3 Atelier/carnet.py
~~~

Pour reconstruire la géométrie à partir de la V41, utiliser `python3 Atelier/integrer.py Calage/Scenes/Mont-V41.blend Passage/Scenes/Mont-V42.blend` dans une **copie** de l’atelier où le fichier cible est absent. Ce mode écrit une nouvelle empreinte de scène et un nouveau manifeste de construction. Le mode à un seul fichier vérifie l’empreinte et extrait les triangles après réouverture. Le script de carnet cherche les polices Open Sans et Liberation Serif dans /usr/share/fonts/truetype ou dans le répertoire indiqué par POLICES. Les points du secteur sont déjà inclus dans lidar.npz. Atelier/nuage.py permet d’en refaire l’extraction depuis la dalle d’origine avec laspy et lazrs.
