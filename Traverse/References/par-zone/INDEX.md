# Bibliothèque de références du Mont-Saint-Michel, classée par zone

Objectif : confier à un agent **une seule partie du Mont à la fois** et qu'il y trouve exactement les photos, les vues et les données LiDAR qui la concernent. Aucune modélisation ici.

Générée le 9 décembre 2026 (heure de New York) à partir de : 1 560 photos Wikimedia Commons (/workspace/msm-references), 91 vues Panoramax (branche rue-fidelite-photos), 369 images extraites de vidéos YouTube, les références déjà dans le dépôt, et le LiDAR HD de l'IGN.

- 2331 lignes de manifeste = 2020 fichiers uniques ; une image peut figurer dans plusieurs parties (liens en dur, pas de copie).
- Par source : Commons 1657 (dont 94 images tirées de vidéos CC), Panoramax 101, vidéos YouTube 573 (lignes, avec doublons entre parties).

## Comment s'en servir (agent qui reprend une partie)

1. Choisir la ligne dans le tableau ci-dessous, ouvrir le "README.md" de la partie.
2. Regarder d'abord la planche "contact_sheet_cc.jpg", puis les 5 meilleures références, puis les directions de vue manquantes.
3. Les fichiers sont dans "<partie>/commons/", "<partie>/panoramax/" (versionnés, réduits à 900 px dans git) et "<partie>/video/" (**locaux seulement**, jamais dans git).
4. Les listes "à confirmer" signalent des photos dont le lieu n'est pas sûr ; ne pas s'appuyer dessus sans les regarder.
5. "manifest.csv" (à la racine et dans chaque partie) liste chaque fichier : chemin, source, licence, auteur, URL, horodatage vidéo, GPS, position Blender (bx, by), secteur, cap.
6. Repère : 1 unité = 1 m, origine Lambert-93 (367760, 6846810), Z en NGF, +Y au nord ; la croisée du transept est vers (0, 0). "Secteur" = direction de la position du photographe vue de la croisée (N, NE, E…), utilisée quand il est à plus de 60 m.
7. Le LiDAR de chaque lacune est dans "<partie>/lidar/" (figure PNG) ; les scripts et métriques sont dans "tools/lidar/". Le nuage lui-même (77 Mo) n'est pas dans git (télécharger la tuile IGN LHD_FXX_0367_6847).
8. Respecter les licences : CC BY / BY-SA exigent l'attribution (auteur + licence dans le manifeste). Les images de vidéos YouTube sont © leurs auteurs : usage interne seulement, jamais publiées ni versionnées.

## Verdicts

- **bon** : au moins 8 photos CC primaires sûres, et moins de la moitié des photos CC marquées à confirmer.
- **partiel** : 2 à 7 photos sûres, ou beaucoup de photos à confirmer, ou surtout des vues secondaires.
- **aucun** : pas de photo CC sûre (au mieux des images vidéo ou des indices à confirmer).

Colonnes : CC = photos Commons (dont images de vidéos CC), PX = Panoramax, VID = images de vidéos YouTube (locales), sûres = photos CC primaires non marquées à confirmer, ? = fichiers à confirmer (toutes sources). ⚠ = lacune connue du modèle.

### Abbaye, extérieur

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [chevet-arcs-boutants](abbaye/exterieur/chevet-arcs-boutants/README.md) | 23 | 0 | 11 | 22 | 2 | **bon** |  |
| [fleche-tour-croisee](abbaye/exterieur/fleche-tour-croisee/README.md) | 78 | 0 | 18 | 68 | 6 | **bon** |  |
| [tourelle-escalier](abbaye/exterieur/tourelle-escalier/README.md) ⚠ | 5 | 0 | 6 | 2 | 4 | **partiel** (60% des photos CC à confirmer) | PARTIEL — empreinte et hauteur seulement |
| [transept-sud](abbaye/exterieur/transept-sud/README.md) | 0 | 0 | 2 | 0 | 0 | **aucun** (vidéo seulement) |  |
| [transept-nord](abbaye/exterieur/transept-nord/README.md) | 10 | 0 | 2 | 2 | 0 | **partiel** | PARTIEL — mêmes données que le pignon nord |
| [pignon-nord](abbaye/exterieur/pignon-nord/README.md) ⚠ | 4 | 0 | 2 | 3 | 1 | **partiel** | PARTIEL — la forme oui, le détail non |
| [nef-flancs](abbaye/exterieur/nef-flancs/README.md) | 11 | 0 | 12 | 10 | 4 | **bon** | PARTIEL — côté nord surtout |
| [facade-ouest-terrasse](abbaye/exterieur/facade-ouest-terrasse/README.md) | 68 | 0 | 20 | 67 | 1 | **bon** |  |
| [merveille-faces](abbaye/exterieur/merveille-faces/README.md) ⚠ | 44 | 0 | 4 | 34 | 14 | **bon** | BON pour le gabarit, aucun pour le détail |
| [toitures-vues-hautes](abbaye/exterieur/toitures-vues-hautes/README.md) ⚠ | 1 | 0 | 12 | 1 | 0 | **aucun** (indices à confirmer seulement) |  |
| [vues-generales-abbaye](abbaye/exterieur/vues-generales-abbaye/README.md) | 27 | 0 | 3 | 22 | 4 | **bon** |  |

### Abbaye, intérieur

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [eglise-nef](abbaye/interieur/eglise-nef/README.md) | 66 | 0 | 35 | 8 | 93 | **partiel** (88% des photos CC à confirmer) |  |
| [choeur-deambulatoire](abbaye/interieur/choeur-deambulatoire/README.md) | 20 | 0 | 35 | 20 | 35 | **bon** |  |
| [transept-croisee](abbaye/interieur/transept-croisee/README.md) | 1 | 0 | 0 | 1 | 0 | **aucun** (indices à confirmer seulement) |  |
| [eglise-mobilier-details](abbaye/interieur/eglise-mobilier-details/README.md) | 7 | 0 | 0 | 7 | 0 | **partiel** |  |
| [cloitre](abbaye/interieur/cloitre/README.md) | 91 | 0 | 18 | 91 | 0 | **bon** |  |
| [refectoire](abbaye/interieur/refectoire/README.md) | 39 | 0 | 6 | 39 | 0 | **bon** |  |
| [salle-des-chevaliers](abbaye/interieur/salle-des-chevaliers/README.md) | 35 | 0 | 9 | 35 | 9 | **bon** |  |
| [salle-des-hotes](abbaye/interieur/salle-des-hotes/README.md) | 35 | 0 | 9 | 35 | 9 | **bon** |  |
| [crypte-gros-piliers](abbaye/interieur/crypte-gros-piliers/README.md) | 33 | 0 | 0 | 33 | 0 | **bon** |  |
| [crypte-saint-martin](abbaye/interieur/crypte-saint-martin/README.md) | 16 | 0 | 0 | 16 | 0 | **bon** |  |
| [crypte-notre-dame-sous-terre](abbaye/interieur/crypte-notre-dame-sous-terre/README.md) | 10 | 0 | 0 | 10 | 0 | **bon** |  |
| [promenoir-des-moines](abbaye/interieur/promenoir-des-moines/README.md) | 10 | 0 | 0 | 10 | 0 | **bon** |  |
| [aumonerie-citerne](abbaye/interieur/aumonerie-citerne/README.md) | 11 | 0 | 0 | 11 | 0 | **bon** |  |
| [grande-roue-poulain](abbaye/interieur/grande-roue-poulain/README.md) | 10 | 0 | 8 | 10 | 0 | **bon** |  |
| [salles-diverses](abbaye/interieur/salles-diverses/README.md) ⚠ | 40 | 0 | 30 | 40 | 22 | **bon** |  |

### Portes, Châtelet, Grand Degré

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [avancee-boulevard](portes-chatelet-grand-degre/avancee-boulevard/README.md) | 34 | 15 | 7 | 49 | 7 | **bon** |  |
| [porte-du-roy](portes-chatelet-grand-degre/porte-du-roy/README.md) | 17 | 0 | 0 | 17 | 0 | **bon** |  |
| [chatelet](portes-chatelet-grand-degre/chatelet/README.md) | 23 | 0 | 19 | 22 | 20 | **bon** |  |
| [grand-degre](portes-chatelet-grand-degre/grand-degre/README.md) | 30 | 0 | 19 | 23 | 25 | **bon** |  |
| [belle-chaise-salle-des-gardes](portes-chatelet-grand-degre/belle-chaise-salle-des-gardes/README.md) | 10 | 0 | 0 | 10 | 0 | **bon** |  |

### Remparts et tours

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [chemin-de-ronde](remparts/chemin-de-ronde/README.md) | 71 | 19 | 66 | 89 | 1 | **bon** |  |
| [remparts-cote-mer](remparts/remparts-cote-mer/README.md) ⚠ | 0 | 0 | 22 | 0 | 0 | **aucun** (vidéo seulement) |  |
| [tour-du-roi](remparts/tour-du-roi/README.md) ⚠ | 19 | 0 | 0 | 2 | 0 | **partiel** | PARTIEL — le plus pauvre des trois |
| [tour-de-la-liberte](remparts/tour-de-la-liberte/README.md) ⚠ | 3 | 0 | 0 | 3 | 0 | **partiel** | PARTIEL — plan et hauteur au sommet |
| [tour-basse](remparts/tour-basse/README.md) ⚠ | 2 | 0 | 0 | 2 | 0 | **partiel** | PARTIEL — plan et hauteur au sommet |
| [tour-boucle](remparts/tour-boucle/README.md) | 18 | 0 | 0 | 18 | 0 | **bon** |  |
| [tour-gabriel](remparts/tour-gabriel/README.md) | 18 | 0 | 0 | 18 | 0 | **bon** |  |
| [tour-du-nord](remparts/tour-du-nord/README.md) | 10 | 0 | 0 | 10 | 0 | **bon** |  |
| [tour-de-la-reine](remparts/tour-de-la-reine/README.md) | 10 | 0 | 0 | 10 | 0 | **bon** | NON ÉVALUÉ |
| [tour-de-l-arcade](remparts/tour-de-l-arcade/README.md) ⚠ | 4 | 0 | 0 | 4 | 0 | **partiel** | PARTIEL — hauteur seulement |
| [tour-denis](remparts/tour-denis/README.md) ⚠ | 0 | 0 | 0 | 0 | 0 | **aucun** (tour détruite en 1732, fondations enfouies) | AUCUN — la tour n'existe plus |
| [enceinte-fanils](remparts/enceinte-fanils/README.md) | 5 | 0 | 0 | 5 | 0 | **partiel** |  |

### Village

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [grande-rue](village/grande-rue/README.md) | 134 | 46 | 41 | 136 | 0 | **bon** | PARTIEL — volumes et toits, pas les étages |
| [ruelles-escaliers](village/ruelles-escaliers/README.md) ⚠ | 16 | 1 | 62 | 5 | 23 | **partiel** (71% des photos CC à confirmer) | PARTIEL — ruelles ouvertes oui, ruelles couvertes non |
| [saint-pierre-cimetiere](village/saint-pierre-cimetiere/README.md) | 86 | 0 | 11 | 86 | 11 | **bon** |  |
| [maisons-remarquables](village/maisons-remarquables/README.md) | 43 | 0 | 0 | 43 | 0 | **bon** |  |
| [toits-du-bourg](village/toits-du-bourg/README.md) | 5 | 10 | 27 | 15 | 0 | **bon** |  |
| [jardins](village/jardins/README.md) | 43 | 0 | 0 | 38 | 0 | **bon** |  |
| [chapelle-saint-aubert](village/chapelle-saint-aubert/README.md) | 25 | 0 | 0 | 25 | 0 | **bon** |  |

### Site (baie, grève, vues aériennes)

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [greve-chaussee-passerelle](site/greve-chaussee-passerelle/README.md) | 69 | 0 | 23 | 69 | 0 | **bon** |  |
| [vues-lointaines-baie](site/vues-lointaines-baie/README.md) | 187 | 10 | 0 | 187 | 0 | **bon** |  |
| [vues-aeriennes](site/vues-aeriennes/README.md) | 18 | 0 | 25 | 18 | 0 | **bon** | — |
| [nuit](site/nuit/README.md) | 57 | 0 | 0 | 48 | 0 | **bon** |  |
| [bois-nord-rochers](site/bois-nord-rochers/README.md) ⚠ | 3 | 0 | 9 | 0 | 12 | **aucun** (vidéo seulement) | BON — c'est la meilleure source du versant nord |

### Documents

| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |
|---|--:|--:|--:|--:|--:|---|---|
| [plans-gravures](documents/plans-gravures/README.md) | 1 | 0 | 0 | 1 | 0 | **n/a** (documents, pas des photos) |  |
| [details-decor](documents/details-decor/README.md) | 1 | 0 | 0 | 1 | 0 | **n/a** (documents, pas des photos) |  |

Total : 57 parties, 38 bon, 11 partiel, 6 aucun, 2 documents.

## Points d'attention sur le classement

- Les 71 images « abbaye-exterieur-divers » et la série « abbatiale-exterieur-fleche » côté nord ont été classées en les regardant ; les autres d'après les étiquettes de la source (tag), le titre ou la plage de temps pour la vidéo (confiance notée dans "conf" : tag, visuel, titre, plage-video).
- Aucune photo n'est étiquetée « tourelle d'escalier » : les références viennent de clichés où elle apparaît (clocher sud-ouest, vues de drone). Tour Denis : démolie en 1732, fondations à ~1,5 m sous la grève ; il n'y a rien à photographier. Tour de la Reine : classée par les étiquettes, mais introuvable dans OpenStreetMap.
- Intérieur de l'église : beaucoup de photos « nef ou chœur ? » restent à départager.
- Panoramax : l'ensemble de la marche de thosam du 14/07/2024 compte ~203 vues (baie → Grand Degré) ; le dépôt n'en a enregistré que 91, on a pris celles-là.

## LiDAR : ce que nous avons et ce qu'il donne

Tuile IGN LiDAR HD 0367_6847 (COPC LAZ, 14,79 M de points, fichier créé le 28/11/2026, mission 25LHDEE ; Licence Ouverte 2.0), classes sol / bâti / végétation / eau. Sur le Mont : ~25 à 40 pts/m² sur les toits, ~1 à 2 pts/m² sur les murs verticaux. Voir INDEX.md.

Limite générale : c'est un levé **aérien**. Les toits et les sommets sont très bien captés (25 à 40 pts/m²), mais les murs verticaux ne le sont que par des retours rasants (0,5 à 2 pts/m²) : on lit la silhouette, les hauteurs et l'emprise ; on ne lit ni fenêtres, ni remplages, ni étages, et les parties sous un surplomb ou sous un toit sont des trous. Pas d'intérieurs. Le maillage photogrammétrique « scan » du dépôt (Traverse.blend, 587 Mo) n'a pas été ouvert ici.

Hauteurs mesurées (NGF, max. des points) : flèche de l'Archange 158,08 m (la valeur du relevé est 158,72 m : le LiDAR sous-estime la pointe fine d'environ 0,6 m) ; bras nord ≈ 102,05 m (bâti) et jusqu'à 104,85 m (pointes) ; toit de la Merveille 92,76 m ; tour de la Liberté 25,88 m ; tour Basse 24,45 m ; tour du Roy 26,19 m ; tour de l'Arcade 21,79 m.

Figure d'ensemble : "site/vues-aeriennes/lidar/lidar_overview_topdown.png".

| zone lacune | verdict LiDAR | ce qu'on peut en tirer / ce qui manque | figure |
|---|---|---|---|
| abbaye/exterieur/pignon-nord | PARTIEL — la forme oui, le détail non | Toits, rampants et sommet du pignon bien captés (27 pts/m²) : le profil du pignon et du bras nord se lit sur l'élévation vue du nord. Faces verticales : ~1,1 pt/m² sur le mur du pignon proprement dit (310 points pour ~280 m²) ; 13 % des points bâti de la zone sont des faces verticales : ni rose ni remplage. Sommet du bras nord ≈ 102,05 m NGF (points bâti), pointes jusqu'à 104,9 m ; le faîtage du modèle est à 99,90 m (README 360°) : à comparer avec la figure. La partie nord est cachée en partie derrière les toits de la Merveille (zones noires = pas de retour). | "abbaye/exterieur/pignon-nord/lidar/lidar_pignon-nord.png" |
| abbaye/exterieur/nef-flancs | PARTIEL — côté nord surtout | Flanc nord de la nef (côté cloître) : 25 pts/m² sur les toits, 7,8 % de points de faces verticales seulement, murs en partie cachés par les toits du cloître. Utile pour les altitudes d'égout, la position des contreforts et la hauteur des murs ; pas pour les baies. | "abbaye/exterieur/nef-flancs/lidar/lidar_flanc-nord-nef.png" |
| abbaye/exterieur/merveille-faces | BON pour le gabarit, aucun pour le détail | La mieux couverte des lacunes : ~40 pts/m² sur la zone, ~2,1 pts/m² sur le mur nord (5 345 points verticaux pour ~2 600 m²). La coupe nord-sud montre le profil exact du mur et des contreforts depuis le toit (~92,8 m NGF) jusqu'au rocher (~50 m) puis la pente du rocher. Fenêtres, arcs et textures non lisibles. | "abbaye/exterieur/merveille-faces/lidar/lidar_merveille-face-nord.png" |
| site/bois-nord-rochers | BON — c'est la meilleure source du versant nord | Versant nord (240 × 125 m) : 1,07 M de points dont 356 k de sol (le LiDAR traverse la canopée), 461 k de végétation haute, 81 k de bâti. On obtient un modèle de terrain fiable du rocher et la hauteur/position des arbres (canopée), donc de quoi poser le bois de l'abbaye et la falaise (pente moyenne ~45° de 70 m à 5 m NGF sur la coupe). Les falaises très raides sont mal échantillonnées. | "site/bois-nord-rochers/lidar/lidar_bois-nord-rochers.png" |
| abbaye/exterieur/tourelle-escalier | PARTIEL — empreinte et hauteur seulement | Un cercle distinct (Ø ≈ 3-4 m) apparaît en vue de dessus vers (−2,5 ; −12) dans le repère Blender, sommet à 103,6 m NGF (cône). Candidat probable de la tourelle (à confirmer avec la photo clocher sud-ouest) : positions, diamètre et hauteur exploitables ; ~0,5 pt/m² sur le fût donc ni escalier ni fenêtres. | "abbaye/exterieur/tourelle-escalier/lidar/lidar_tourelle-escalier.png" |
| remparts/tour-de-la-liberte | PARTIEL — plan et hauteur au sommet | Plan des toits/terrasses et hauteur au sommet (~25,9 m NGF) lisibles, 18 pts/m² ; faces verticales 6,1 % ; la tour est enchâssée dans les maisons : pas d'élévation propre. | "remparts/tour-de-la-liberte/lidar/lidar_tour-liberte.png" |
| remparts/tour-basse | PARTIEL — plan et hauteur au sommet | Sommet ~24,5 m NGF, 23 pts/m², 7,5 % de faces verticales. | "remparts/tour-basse/lidar/lidar_tour-basse.png" |
| remparts/tour-du-roi | PARTIEL — le plus pauvre des trois | Sommet ~26,2 m NGF mais seulement ~12 pts/m² et seulement 3,6 % de faces verticales (peu de bâti dans l'emprise) ; forme générale seulement. | "remparts/tour-du-roi/lidar/lidar_tour-roy.png" |
| remparts/tour-denis | AUCUN — la tour n'existe plus | Tour Denis : édifiée vers 1479, démolie en 1732 ; ses fondations sont ~1,50 m sous la grève (Inrap, fouille 2011). Rien à voir au LiDAR ni sur les photos actuelles ; à ne pas modéliser sauf choix de restitution. | — |
| remparts/tour-de-la-reine | NON ÉVALUÉ | Aucune entrée « Tour de la Reine » dans OpenStreetMap : tour non localisée dans le nuage. À situer d'abord grâce aux photos et au plan, ensuite lire le LiDAR avec les mêmes outils. | — |
| village/grande-rue | PARTIEL — volumes et toits, pas les étages | Zone côté est de la Grande Rue : 23 pts/m², 81 k points bâti ; le sol de la rue est vu à 100 % des 18 points de contrôle (sol classé). Les toitures (lignes d'égout et de faîtage, emprises) donnent la hauteur totale de chaque maison ; faces verticales 6,8 % seulement et masquées par l'étroitesse de la rue : pas de niveaux ni de fenêtres. Les étages restent à déduire des photos. | "village/grande-rue/lidar/lidar_grande-rue-haut-du-bourg.png" |
| village/ruelles-escaliers | PARTIEL — ruelles ouvertes oui, ruelles couvertes non | Sol classé visible sur 80-100 % des points de contrôle de l'escalier de la Poste, de la ruelle des Cocus (80 %, mais ~8 pts), du Grand Degré (80 %) et de l'escalier du Gué (78 %) ; seulement 25-31 % le long du Chemin de Ronde abbatial et du Chemin des Remparts (passages couverts ou sous arbres). Altitude de la pente exploitable, marches individuelles non. | "village/ruelles-escaliers/lidar/lidar_ruelles-escaliers.png" |

Pignon nord, flanc nord de la nef et face nord de la Merveille : même figure de zone (élévation vue du nord + coupe). Tour Boucle, tour Gabriel, tour du Nord : non traitées ; relancer "tools/lidar/zones2.py" en changeant la fenêtre.

## Contenu technique

- "tools/registry.py" : parties, descriptions, problèmes connus. "tools/classify.py" : règles de classement → "tools/assignments.csv". "tools/link.py" : crée les liens. "tools/build.py" et "tools/build_index.py" : README, planches, manifestes, INDEX. "tools/dl_panoramax.py" : télécharge les vues Panoramax.
- "_sources/" : index Panoramax et images téléchargées (local).