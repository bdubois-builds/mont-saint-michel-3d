# Mont-Saint-Michel · Les raccords du village

**V64** · Cinq corrections du modèle à partir des [observations de la promenade V63](../V63). La scène de base [Voirie V62](../V62) et la promenade d’origine restent disponibles.

[Comparer les cinq cadrages hors connexion](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V64/Comparer.html) · [Carnet de huit pages](Carnet.pdf) · [Plan de contrôle des voies](Voirie.pdf) · [Coordonnées des 34 repères](Controle/reperes.csv)

![Le palier et le muret à Saint-Pierre après la reprise du calepinage](Photos/F15.jpg)

Enregistrer **Comparer.html**, puis ouvrir le fichier dans un navigateur. Les dix images y sont incorporées. Faire glisser la séparation ou choisir *Avant* et *Après*. Le zoom permet de regarder les joints des pierres. Les deux boutons de téléchargement conservent les originaux JPEG.

## Du toit des maisons au chemin de ronde

| Vue de la promenade V63 | Avant | Après | Détail à observer |
|---|---|---|---|
| P027 · 00:05,2 | [F14](Avant/F14.jpg) | [F14](Photos/F14.jpg) | À droite des marches, le terrain ne traverse plus la toiture de la maison 062. Huit points de plantation qui dépassaient sur les ardoises ont été retirés. |
| P023 · 00:05,8 | [F07](Avant/F07.jpg) | [F07](Photos/F07.jpg) | La lisière du pré accompagne la courbe de l’allée. Les 683 moellons de la rampe remplacent 785 blocs sur 12,14 m. Les bancs, le noyau du mur et le couronnement restent en place. |
| P006 · 00:13,4 | [F13](Avant/F13.jpg) | [F13](Photos/F13.jpg) | Le sable remonte au bord de la chaussée des Fanils. Sur 130 profils, le dénivelé médian passe de 18,1 à 3,8 cm. La cote des pavés est conservée. |
| P035 · 00:02,5 | [F15](Avant/F15.jpg) | [F15](Photos/F15.jpg) | Le lit de pose ferme une lacune de 1,12 m². Les 171 dalles remplacent les anciens rangs sur 13,32 m². Le muret rejoint la descente sous quatre chaperons. |
| P042 · 00:09,1 | [F16](Avant/F16.jpg) | [F16](Photos/F16.jpg) | Le tilleul est ramené côté jardin. Les feuilles du lierre longent le parement. Le contact détecté sur le chemin des Remparts disparaît. |

Chaque paire reproduit le cadrage, la focale, le ciel, la position du soleil et l’exposition enregistrés dans [points.json](Atelier/points.json). Les dix vues sont des rendus du Mont en 3D, en 1 920 × 1 080, sous Cycles avec un maximum de 40 échantillons adaptatifs. Les fiches de prise de vue et les empreintes des nouveaux tirages accompagnent les images dans [Photos](Photos).

**Le plan P023 évolue dans Blender.** Sur les 350 positions de caméra examinées, 214 empiétaient sur le pré. Après la correction, aucune ne dépasse la lisière contrôlée. Les extrémités de l’axe restent fixes. Sa longueur en plan passe de 31,49 à 32,03 m. F07 conserve volontairement la caméra V63 pour isoler les changements de géométrie. Les autres 49 trajets ne changent pas. Les films V63 n’ont pas été remplacés.

## Contrôles après réouverture

| Mesure | Référence V62 ou V63 | V64 |
|---|---:|---:|
| Voies du réseau | 348 | 348 |
| Raccords continus sur l’axe | 355 | 355 |
| Segments de voie en double | 0 | 0 |
| Stations de contrôle | 27 924 | 27 930 |
| Signalements verticaux, dont prioritaires | 35 dont 0 | 34 dont 0 |
| Contacts horizontaux | 0 sur 111 348 | 0 sur 111 372 |
| Images avec un objet proche du bord du cadre | 70 | 66 |
| Images où le rayon sous la caméra touche une face raide | 565 | 564 |

Le contrôle suit les voies à intervalles d’au plus 10 cm, en distinguant l’axe, les bandes à 30 cm et les rives. Les rayons horizontaux traversent les 60 cm centraux à trois hauteurs et suivent aussi l’axe. Les 50 plans totalisent 30 436 positions. Aucune traversée de paroi, perte d’appui ou obstruction centrale n’est détectée selon les seuils du test. Ces sondages ponctuels ne garantissent pas l’accessibilité du site.

**À vérifier dans les prochains relevés.** Le [plan de contrôle](Voirie.pdf) distingue les 29 alertes de face raide des quatre ressauts et de la saillie près de la croix. Deux ressauts sont à 13 cm l’un de l’autre en plan, sur des axes voisins du jardin haut. Un nez de marche peut déclencher une alerte. Les [repères CSV](Controle/reperes.csv) donnent la voie, la station, le côté selon le sens du tracé, le point de contact, le nom de l’objet et les plans empruntant la voie. X et Y sont en mètres locaux et en Lambert-93, Z en mètres NGF-IGN69. Le saut compare deux stations successives. La hauteur relative compare le contact à la cote de l’axe.

Les fichiers [reseau-apres.json](Controle/reseau-apres.json), [raccords-apres.json](Controle/raccords-apres.json) et [laterales-apres.json](Controle/laterales-apres.json) sont les références V62. Les fichiers [controle.json](Controle/controle.json), [chemins.json](Controle/chemins.json), [cameras.json](Controle/cameras.json) et [constats.json](Controle/constats.json) décrivent la V63. Les mesures actualisées sont dans [validation.json](Controle/validation.json), les fichiers portant le suffixe `-v64`, [etude.json](Controle/etude.json), [allee.json](Controle/allee.json) et [blender.json](Controle/blender.json).

## Vérification des murets et des garde-corps

Le [relevé des contours](Controle/murets.json) compare 2 283 829 faces dans 326 maillages sélectionnés par leur nom. Il recherche des sommets identiques au millimètre dans le même ordre cyclique. Les 60 paires retrouvées étaient déjà présentes en V62. Les [contrôles de voisinage](Controle/jonctions.json) confirment que les pièces se prolongent de part et d’autre du joint dans les 60 cas. On conserve les 56 contacts entre fers du garde-corps de la tour du Nord et les quatre contacts dans le mur de la Croix.

Ce test exclut les instances non développées. Il peut laisser passer des murs distincts décalés, une superposition partielle ou deux faces orientées en sens inverse. Il complète la comparaison visuelle des parements et la recherche de segments de voie en double.

## Portée du contrôle LiDAR

Sur la grève des Fanils, l’écart vertical absolu médian aux 830 échos au sol de l’IGN passe de **13,5 à 8,6 cm**, le 95e centile de **31,8 à 21,0 cm**. Les mesures portent sur la zone dont le relief a changé de plus de 2 cm, hors support de voirie. La sélection et les cotes avant et après sont [documentées ici](Controle/ign-greve.json). Cet échantillon local a servi au travail sur la grève. Il ne permet pas de déduire une précision indépendante pour le Mont entier. Les pierres, la forme des chaperons, les galets et les plantations restent des propositions de restitution.

## Récupérer les fichiers

Dans un dossier vide, enregistrer [telecharger.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V64/telecharger.py) et utiliser Python 3.11 ou plus récent.

- `python3 telecharger.py` récupère cette archive et contrôle ses empreintes.
- `python3 telecharger.py --blender` récupère également les bibliothèques du Mont, soit plusieurs Go. Ouvrir ensuite **Village/Scenes/Retouches.blend** dans Blender 4.5 LTS. Les huit bibliothèques sont liées par chemins relatifs. Conserver toute l’arborescence.
- `python3 telecharger.py --verifier` contrôle les fichiers de l’archive déjà téléchargés. Ajouter `--blender` pour contrôler les scènes liées.

[Reproduire la scène et les mesures](Atelier/REPRODUIRE.md) · [Empreintes SHA-256](SHA256SUMS) · [Conditions de consultation](DROITS.md) · [Crédits et licences](Droits)

Axes adaptés du projet, © contributeurs [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Relief et points extraits du LiDAR HD © IGN, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, [Licence Ouverte 2.0](Droits/IGN.md). Éclairage par [Poly Haven](Droits/Ciels.md), CC0. Les licences des éléments tiers restent applicables.
