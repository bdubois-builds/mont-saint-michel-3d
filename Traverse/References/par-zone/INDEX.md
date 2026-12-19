# Références Mont-Saint-Michel classées par partie

Bibliothèque de références pour les agents de modélisation : chaque dossier-feuille est **une partie du Mont** que l'on peut confier à un agent, avec ses photos, un README, un manifest (licences, URL) et, pour les lacunes, une analyse LiDAR. **Aucune modélisation n'a été faite ici.**

Généré le 9 déc. 2026 (heure de New York). Contenu : 1560 photos Commons classées (sur 1 560), 91 vues de rue Panoramax, images de vidéos YouTube (versées au dépôt avec l'accord de chaque chaîne, voir `LICENCES.md`), et les images POP Mémoire du ministère de la Culture (`documents/pop-memoire/images/`, listées dans `manifest.csv`). Une même image peut figurer dans 2–3 parties (rôle primaire ou secondaire) : 2331 liens au total, un seul fichier sur le disque (lien physique).

## Comment s'en servir (agent qui reprend une partie)

1. Choisis une partie dans l'arbre ci-dessous. Ouvre son `README.md` : description, comptes par source, 5 meilleures références, directions couvertes / manquantes, problèmes connus du modèle, images à confirmer, LiDAR.
2. Regarde `contact_sheet.jpg` (toutes sources, usage local) ou `contact_sheet_cc.jpg` (sans YouTube) avant de choisir tes références. Légende : C=Commons, Cv=Commons tiré d'une vidéo CC, P=Panoramax, V=YouTube, * rôle secondaire, ? classement incertain.
3. Les images sont dans `commons/`, `panoramax/`, `video/` (liens physiques vers `/workspace/msm-references`, `/workspace/msm-refs-par-zone/_sources/panoramax`, `/workspace/msm-video-refs` : ne pas supprimer ces dossiers sources). Pour les vues lointaines, des sous-dossiers `depuis-S`, `depuis-NO`… indiquent le secteur de la caméra.
4. `manifest_partie.csv` (par partie) et `manifest.csv` (global) donnent pour chaque image : rôle, confiance du classement (visuel / tag / titre / plage-video), flag, source, licence, URL de la page et de l'image, URL vidéo + horodatage, GPS, secteur de prise de vue, cap.
5. **Ne te fie pas à un classement marqué « à confirmer » / « ? » sans l'avoir regardé.** « Verdict » = nombre de photos (Commons + Panoramax) classées sans doute : **bon** ≥ 12, **partiel** 2–11, **aucun** ≤ 1 (les images de vidéos sont comptées à part et ne suffisent pas pour un verdict « bon »).
6. Repère : Blender, 1 unité = 1 m, origine Lambert-93 (367 760 ; 6 846 810), Z NGF-IGN69, +Y = nord. Les images YouTube sont versées avec l'accord de chaque chaîne (voir `LICENCES.md`) : garde le crédit de la chaîne et cite l'URL + horodatage.
7. Ne modélise pas depuis le LiDAR seul : il donne hauteurs, emprises, pentes et volumes (toitures, rochers), pas les murs ni le décor (voir la section LiDAR).
8. **Images POP Mémoire** (ministère de la Culture, source `pop-memoire`) : 447 images, rangées une seule fois dans `documents/pop-memoire/images/<REF>.jpg` (non copiées dans les dossiers des parties). Chacune a une ou plusieurs lignes dans `manifest.csv` et dans le `manifest_partie.csv` de sa partie (`part` = la partie, `title` = légende de la notice, `page_url` = notice POP, `library_path` = fichier). Un `flag` « à confirmer » signale une légende ou un thème POP trop général pour trancher la salle. Plans, coupes et maquettes figurent aussi dans `documents/plans-gravures`. Crédit : © Ministère de la Culture, publiées avec son accord.

## Arbre des parties (verdict · photos sûres / photos · images de vidéo)

~~~
abbaye/
  exterieur/
    chevet-arcs-boutants  [BON]  19/20 photos, 14 vidéo, 2 à confirmer
    fleche-tour-croisee  [BON]  62/65 photos, 31 vidéo, 6 à confirmer
    tourelle-escalier  [PARTIEL]  2/5 photos, 6 vidéo, 4 à confirmer, LACUNE
    transept-sud  [AUCUN]  0/0 photos, 2 vidéo
    transept-nord  [PARTIEL]  8/8 photos, 4 vidéo
    pignon-nord  [PARTIEL]  3/4 photos, 2 vidéo, 1 à confirmer, LACUNE
    nef-flancs  [PARTIEL]  7/11 photos, 12 vidéo, 7 à confirmer
    facade-ouest-terrasse  [BON]  67/68 photos, 20 vidéo, 1 à confirmer
    merveille-faces  [BON]  34/44 photos, 4 vidéo, 14 à confirmer, LACUNE
    toitures-vues-hautes  [AUCUN]  1/1 photos, 12 vidéo, LACUNE
    vues-generales-abbaye  [BON]  21/25 photos, 5 vidéo, 4 à confirmer
  interieur/
    eglise-nef  [BON]  65/66 photos, 35 vidéo, 36 à confirmer
    choeur-deambulatoire  [PARTIEL]  11/11 photos, 44 vidéo, 35 à confirmer
    transept-croisee  [AUCUN]  1/1 photos, 0 vidéo
    eglise-mobilier-details  [PARTIEL]  7/7 photos, 0 vidéo
    cloitre  [BON]  80/80 photos, 29 vidéo
    refectoire  [BON]  36/36 photos, 9 vidéo
    salle-des-chevaliers  [BON]  35/35 photos, 9 vidéo, 9 à confirmer
    salle-des-hotes  [BON]  35/35 photos, 9 vidéo, 9 à confirmer
    crypte-gros-piliers  [BON]  31/31 photos, 2 vidéo
    crypte-saint-martin  [BON]  16/16 photos, 0 vidéo
    crypte-notre-dame-sous-terre  [PARTIEL]  10/10 photos, 0 vidéo
    promenoir-des-moines  [PARTIEL]  10/10 photos, 0 vidéo
    aumonerie-citerne  [PARTIEL]  11/11 photos, 0 vidéo
    grande-roue-poulain  [PARTIEL]  8/8 photos, 10 vidéo
    salles-diverses  [BON]  38/38 photos, 32 vidéo, 22 à confirmer, LACUNE
portes-chatelet-grand-degre/
  avancee-boulevard  [BON]  52/52 photos, 7 vidéo, 7 à confirmer
  porte-du-roy  [BON]  32/32 photos, 0 vidéo
  chatelet  [BON]  22/23 photos, 19 vidéo, 20 à confirmer
  grand-degre  [BON]  24/26 photos, 23 vidéo, 25 à confirmer
  belle-chaise-salle-des-gardes  [PARTIEL]  10/10 photos, 0 vidéo
remparts/
  chemin-de-ronde  [BON]  92/93 photos, 75 vidéo, 1 à confirmer
  remparts-cote-mer  [AUCUN]  0/0 photos, 22 vidéo, LACUNE
  tour-du-roi  [BON]  19/19 photos, 0 vidéo, LACUNE
  tour-de-la-liberte  [PARTIEL]  3/3 photos, 0 vidéo, LACUNE
  tour-basse  [PARTIEL]  2/2 photos, 0 vidéo, LACUNE
  tour-boucle  [BON]  18/18 photos, 0 vidéo
  tour-gabriel  [BON]  18/18 photos, 0 vidéo
  tour-du-nord  [PARTIEL]  10/10 photos, 0 vidéo
  tour-de-la-reine  [PARTIEL]  10/10 photos, 0 vidéo
  tour-de-l-arcade  [PARTIEL]  4/4 photos, 0 vidéo, LACUNE
  tour-denis  [AUCUN]  0/0 photos, 0 vidéo, LACUNE
  enceinte-fanils  [PARTIEL]  5/5 photos, 0 vidéo
village/
  grande-rue  [BON]  312/312 photos, 41 vidéo
  ruelles-escaliers  [BON]  62/62 photos, 74 vidéo, 23 à confirmer (venelles nommées encore peu fournies)
  saint-pierre-cimetiere  [BON]  122/122 photos, 11 vidéo, 11 à confirmer
  maisons-remarquables  [BON]  126/126 photos, 0 vidéo
  toits-du-bourg  [BON]  75/75 photos, 30 vidéo
  jardins  [BON]  44/44 photos, 2 vidéo
  chapelle-saint-aubert  [BON]  25/25 photos, 0 vidéo
site/
  greve-chaussee-passerelle  [BON]  65/65 photos, 27 vidéo
  vues-lointaines-baie  [BON]  193/193 photos, 4 vidéo
  vues-aeriennes  [PARTIEL]  11/11 photos, 32 vidéo
  nuit  [BON]  57/57 photos, 0 vidéo
  bois-nord-rochers  [AUCUN]  0/3 photos, 9 vidéo, 12 à confirmer, LACUNE
documents/
  plans-gravures  [AUCUN]  1/1 photos, 0 vidéo
  details-decor  [AUCUN]  1/1 photos, 0 vidéo
~~~

## Tableau récapitulatif

| Partie | Verdict | Photos sûres | Photos (total) | Images vidéo | Incertaines | Lacune connue |
|---|---|---:|---:|---:|---:|---|
| [abbaye/exterieur/chevet-arcs-boutants](abbaye/exterieur/chevet-arcs-boutants/README.md) | bon | 19 | 20 | 14 | 2 |  |
| [abbaye/exterieur/fleche-tour-croisee](abbaye/exterieur/fleche-tour-croisee/README.md) | bon | 62 | 65 | 31 | 6 |  |
| [abbaye/exterieur/tourelle-escalier](abbaye/exterieur/tourelle-escalier/README.md) | partiel | 2 | 5 | 6 | 4 | oui |
| [abbaye/exterieur/transept-sud](abbaye/exterieur/transept-sud/README.md) | aucun | 0 | 0 | 2 | 0 |  |
| [abbaye/exterieur/transept-nord](abbaye/exterieur/transept-nord/README.md) | partiel | 8 | 8 | 4 | 0 |  |
| [abbaye/exterieur/pignon-nord](abbaye/exterieur/pignon-nord/README.md) | partiel | 3 | 4 | 2 | 1 | oui |
| [abbaye/exterieur/nef-flancs](abbaye/exterieur/nef-flancs/README.md) | partiel | 7 | 11 | 12 | 7 |  |
| [abbaye/exterieur/facade-ouest-terrasse](abbaye/exterieur/facade-ouest-terrasse/README.md) | bon | 67 | 68 | 20 | 1 |  |
| [abbaye/exterieur/merveille-faces](abbaye/exterieur/merveille-faces/README.md) | bon | 34 | 44 | 4 | 14 | oui |
| [abbaye/exterieur/toitures-vues-hautes](abbaye/exterieur/toitures-vues-hautes/README.md) | aucun | 1 | 1 | 12 | 0 | oui |
| [abbaye/exterieur/vues-generales-abbaye](abbaye/exterieur/vues-generales-abbaye/README.md) | bon | 21 | 25 | 5 | 4 |  |
| [abbaye/interieur/eglise-nef](abbaye/interieur/eglise-nef/README.md) | bon | 65 | 66 | 35 | 36 |  |
| [abbaye/interieur/choeur-deambulatoire](abbaye/interieur/choeur-deambulatoire/README.md) | partiel | 11 | 11 | 44 | 35 |  |
| [abbaye/interieur/transept-croisee](abbaye/interieur/transept-croisee/README.md) | aucun | 1 | 1 | 0 | 0 |  |
| [abbaye/interieur/eglise-mobilier-details](abbaye/interieur/eglise-mobilier-details/README.md) | partiel | 7 | 7 | 0 | 0 |  |
| [abbaye/interieur/cloitre](abbaye/interieur/cloitre/README.md) | bon | 80 | 80 | 29 | 0 |  |
| [abbaye/interieur/refectoire](abbaye/interieur/refectoire/README.md) | bon | 36 | 36 | 9 | 0 |  |
| [abbaye/interieur/salle-des-chevaliers](abbaye/interieur/salle-des-chevaliers/README.md) | bon | 35 | 35 | 9 | 9 |  |
| [abbaye/interieur/salle-des-hotes](abbaye/interieur/salle-des-hotes/README.md) | bon | 35 | 35 | 9 | 9 |  |
| [abbaye/interieur/crypte-gros-piliers](abbaye/interieur/crypte-gros-piliers/README.md) | bon | 31 | 31 | 2 | 0 |  |
| [abbaye/interieur/crypte-saint-martin](abbaye/interieur/crypte-saint-martin/README.md) | bon | 16 | 16 | 0 | 0 |  |
| [abbaye/interieur/crypte-notre-dame-sous-terre](abbaye/interieur/crypte-notre-dame-sous-terre/README.md) | partiel | 10 | 10 | 0 | 0 |  |
| [abbaye/interieur/promenoir-des-moines](abbaye/interieur/promenoir-des-moines/README.md) | partiel | 10 | 10 | 0 | 0 |  |
| [abbaye/interieur/aumonerie-citerne](abbaye/interieur/aumonerie-citerne/README.md) | partiel | 11 | 11 | 0 | 0 |  |
| [abbaye/interieur/grande-roue-poulain](abbaye/interieur/grande-roue-poulain/README.md) | partiel | 8 | 8 | 10 | 0 |  |
| [abbaye/interieur/salles-diverses](abbaye/interieur/salles-diverses/README.md) | bon | 38 | 38 | 32 | 22 | oui |
| [portes-chatelet-grand-degre/avancee-boulevard](portes-chatelet-grand-degre/avancee-boulevard/README.md) | bon | 52 | 52 | 7 | 7 |  |
| [portes-chatelet-grand-degre/porte-du-roy](portes-chatelet-grand-degre/porte-du-roy/README.md) | bon | 32 | 32 | 0 | 0 |  |
| [portes-chatelet-grand-degre/chatelet](portes-chatelet-grand-degre/chatelet/README.md) | bon | 22 | 23 | 19 | 20 |  |
| [portes-chatelet-grand-degre/grand-degre](portes-chatelet-grand-degre/grand-degre/README.md) | bon | 24 | 26 | 23 | 25 |  |
| [portes-chatelet-grand-degre/belle-chaise-salle-des-gardes](portes-chatelet-grand-degre/belle-chaise-salle-des-gardes/README.md) | partiel | 10 | 10 | 0 | 0 |  |
| [remparts/chemin-de-ronde](remparts/chemin-de-ronde/README.md) | bon | 92 | 93 | 75 | 1 |  |
| [remparts/remparts-cote-mer](remparts/remparts-cote-mer/README.md) | aucun | 0 | 0 | 22 | 0 | oui |
| [remparts/tour-du-roi](remparts/tour-du-roi/README.md) | bon | 19 | 19 | 0 | 0 | oui |
| [remparts/tour-de-la-liberte](remparts/tour-de-la-liberte/README.md) | partiel | 3 | 3 | 0 | 0 | oui |
| [remparts/tour-basse](remparts/tour-basse/README.md) | partiel | 2 | 2 | 0 | 0 | oui |
| [remparts/tour-boucle](remparts/tour-boucle/README.md) | bon | 18 | 18 | 0 | 0 |  |
| [remparts/tour-gabriel](remparts/tour-gabriel/README.md) | bon | 18 | 18 | 0 | 0 |  |
| [remparts/tour-du-nord](remparts/tour-du-nord/README.md) | partiel | 10 | 10 | 0 | 0 |  |
| [remparts/tour-de-la-reine](remparts/tour-de-la-reine/README.md) | partiel | 10 | 10 | 0 | 0 |  |
| [remparts/tour-de-l-arcade](remparts/tour-de-l-arcade/README.md) | partiel | 4 | 4 | 0 | 0 | oui |
| [remparts/tour-denis](remparts/tour-denis/README.md) | aucun | 0 | 0 | 0 | 0 | oui |
| [remparts/enceinte-fanils](remparts/enceinte-fanils/README.md) | partiel | 5 | 5 | 0 | 0 |  |
| [village/grande-rue](village/grande-rue/README.md) | bon | 312 | 312 | 41 | 0 |  |
| [village/ruelles-escaliers](village/ruelles-escaliers/README.md) | bon | 62 | 62 | 74 | 23 |  |
| [village/saint-pierre-cimetiere](village/saint-pierre-cimetiere/README.md) | bon | 122 | 122 | 11 | 11 |  |
| [village/maisons-remarquables](village/maisons-remarquables/README.md) | bon | 126 | 126 | 0 | 0 |  |
| [village/toits-du-bourg](village/toits-du-bourg/README.md) | bon | 75 | 75 | 30 | 0 |  |
| [village/jardins](village/jardins/README.md) | bon | 44 | 44 | 2 | 0 |  |
| [village/chapelle-saint-aubert](village/chapelle-saint-aubert/README.md) | bon | 25 | 25 | 0 | 0 |  |
| [site/greve-chaussee-passerelle](site/greve-chaussee-passerelle/README.md) | bon | 65 | 65 | 27 | 0 |  |
| [site/vues-lointaines-baie](site/vues-lointaines-baie/README.md) | bon | 193 | 193 | 4 | 0 |  |
| [site/vues-aeriennes](site/vues-aeriennes/README.md) | partiel | 11 | 11 | 32 | 0 |  |
| [site/nuit](site/nuit/README.md) | bon | 57 | 57 | 0 | 0 |  |
| [site/bois-nord-rochers](site/bois-nord-rochers/README.md) | aucun | 0 | 3 | 9 | 12 | oui |
| [documents/plans-gravures](documents/plans-gravures/README.md) | aucun | 1 | 1 | 0 | 0 |  |
| [documents/details-decor](documents/details-decor/README.md) | aucun | 1 | 1 | 0 | 0 |  |

Total : 57 parties — bon 30, partiel 19, aucun 8.

<!-- PLANS-INDEX-BEGIN -->
## Sources complémentaires : plans, coupes, élévations, cartes, photos (9 déc. 2026)

Ajouts : planches de Corroyer (1877, domaine public), album Corroyer / Delmaet et Durandelle (1876), plans anciens, plan-relief, nouvelles photos Commons. Détail par partie dans `<partie>/plans/` et `<partie>/README.md`. Les documents sont dans `manifest.csv` (source différente de commons / panoramax / youtube ; colonne view_type : plan, coupe, élévation, vue, carte, photo, photo-maquette). À demander : `documents/A_DEMANDER.md`. Chronométrage : `documents/TIMING_sources.md`.

**Couverture.** Avant : bon 30, partiel 19, aucun 8 (photos seulement). **Après ajout des nouvelles photos Commons** (mêmes seuils) : bon 31, partiel 18, aucun 8. **Avec documents** (règle : +1 niveau si la partie a au moins 3 documents primaires non photographiques : plan, coupe, élévation, vue, carte ; aide à la modélisation, pas couverture photographique) : bon 34, partiel 17, aucun 6.

| Partie | Verdict avant | + photos ajoutées | Documents (primaires / total) | Verdict après photos | Verdict avec documents | Lacune |
|---|---|---:|---:|---|---|---|
| [abbaye/exterieur/chevet-arcs-boutants](abbaye/exterieur/chevet-arcs-boutants/README.md) | bon | 3 | 1 / 5 | bon | bon |  |
| [abbaye/exterieur/tourelle-escalier](abbaye/exterieur/tourelle-escalier/README.md) | partiel | 0 | 0 / 0 | partiel | partiel | oui |
| [abbaye/exterieur/transept-sud](abbaye/exterieur/transept-sud/README.md) | aucun | 0 | 0 / 0 | aucun | aucun |  |
| [abbaye/exterieur/transept-nord](abbaye/exterieur/transept-nord/README.md) | partiel | 0 | 1 / 2 | partiel | partiel |  |
| [abbaye/exterieur/pignon-nord](abbaye/exterieur/pignon-nord/README.md) | partiel | 0 | 0 / 3 | partiel | partiel | oui |
| [abbaye/exterieur/nef-flancs](abbaye/exterieur/nef-flancs/README.md) | partiel | 2 | 0 / 7 | partiel | partiel |  |
| [abbaye/exterieur/facade-ouest-terrasse](abbaye/exterieur/facade-ouest-terrasse/README.md) | bon | 1 | 6 / 10 | bon | bon |  |
| [abbaye/exterieur/merveille-faces](abbaye/exterieur/merveille-faces/README.md) | bon | 1 | 6 / 13 | bon | bon | oui |
| [abbaye/exterieur/toitures-vues-hautes](abbaye/exterieur/toitures-vues-hautes/README.md) | aucun | 0 | 0 / 11 | aucun | aucun | oui |
| [abbaye/exterieur/vues-generales-abbaye](abbaye/exterieur/vues-generales-abbaye/README.md) | bon | 0 | 10 / 16 | bon | bon |  |
| [abbaye/interieur/eglise-nef](abbaye/interieur/eglise-nef/README.md) | bon | 0 | 8 / 13 | bon | bon |  |
| [abbaye/interieur/choeur-deambulatoire](abbaye/interieur/choeur-deambulatoire/README.md) | partiel | 0 | 4 / 6 | partiel | bon ↑ |  |
| [abbaye/interieur/transept-croisee](abbaye/interieur/transept-croisee/README.md) | aucun | 0 | 0 / 5 | aucun | aucun |  |
| [abbaye/interieur/cloitre](abbaye/interieur/cloitre/README.md) | bon | 0 | 5 / 6 | bon | bon |  |
| [abbaye/interieur/refectoire](abbaye/interieur/refectoire/README.md) | bon | 0 | 3 / 8 | bon | bon |  |
| [abbaye/interieur/salle-des-chevaliers](abbaye/interieur/salle-des-chevaliers/README.md) | bon | 0 | 5 / 8 | bon | bon |  |
| [abbaye/interieur/salle-des-hotes](abbaye/interieur/salle-des-hotes/README.md) | bon | 0 | 1 / 3 | bon | bon |  |
| [abbaye/interieur/crypte-gros-piliers](abbaye/interieur/crypte-gros-piliers/README.md) | bon | 0 | 2 / 5 | bon | bon |  |
| [abbaye/interieur/crypte-notre-dame-sous-terre](abbaye/interieur/crypte-notre-dame-sous-terre/README.md) | partiel | 0 | 1 / 1 | partiel | partiel |  |
| [abbaye/interieur/promenoir-des-moines](abbaye/interieur/promenoir-des-moines/README.md) | partiel | 0 | 2 / 7 | partiel | partiel |  |
| [abbaye/interieur/aumonerie-citerne](abbaye/interieur/aumonerie-citerne/README.md) | partiel | 0 | 1 / 4 | partiel | partiel |  |
| [abbaye/interieur/salles-diverses](abbaye/interieur/salles-diverses/README.md) | bon | 0 | 2 / 16 | bon | bon | oui |
| [portes-chatelet-grand-degre/avancee-boulevard](portes-chatelet-grand-degre/avancee-boulevard/README.md) | bon | 0 | 1 / 6 | bon | bon |  |
| [portes-chatelet-grand-degre/porte-du-roy](portes-chatelet-grand-degre/porte-du-roy/README.md) | bon | 5 | 5 / 6 | bon | bon |  |
| [portes-chatelet-grand-degre/chatelet](portes-chatelet-grand-degre/chatelet/README.md) | bon | 1 | 4 / 6 | bon | bon |  |
| [portes-chatelet-grand-degre/grand-degre](portes-chatelet-grand-degre/grand-degre/README.md) | bon | 1 | 4 / 5 | bon | bon |  |
| [portes-chatelet-grand-degre/belle-chaise-salle-des-gardes](portes-chatelet-grand-degre/belle-chaise-salle-des-gardes/README.md) | partiel | 1 | 3 / 7 | partiel | bon ↑ |  |
| [remparts/chemin-de-ronde](remparts/chemin-de-ronde/README.md) | bon | 4 | 0 / 5 | bon | bon |  |
| [remparts/remparts-cote-mer](remparts/remparts-cote-mer/README.md) | aucun | 1 | 5 / 27 | aucun | partiel ↑ | oui |
| [remparts/tour-du-roi](remparts/tour-du-roi/README.md) | bon | 1 | 0 / 0 | bon | bon | oui |
| [remparts/tour-de-la-liberte](remparts/tour-de-la-liberte/README.md) | partiel | 3 | 0 / 0 | partiel | partiel | oui |
| [remparts/tour-basse](remparts/tour-basse/README.md) | partiel | 2 | 0 / 1 | partiel | partiel | oui |
| [remparts/tour-boucle](remparts/tour-boucle/README.md) | bon | 3 | 1 / 3 | bon | bon |  |
| [remparts/tour-gabriel](remparts/tour-gabriel/README.md) | bon | 4 | 3 / 3 | bon | bon |  |
| [remparts/tour-du-nord](remparts/tour-du-nord/README.md) | partiel | 4 | 0 / 0 | bon | bon ↑ |  |
| [remparts/tour-de-l-arcade](remparts/tour-de-l-arcade/README.md) | partiel | 2 | 0 / 0 | partiel | partiel | oui |
| [remparts/tour-denis](remparts/tour-denis/README.md) | aucun | 0 | 0 / 14 | aucun | aucun | oui |
| [village/grande-rue](village/grande-rue/README.md) | bon | 2 | 1 / 6 | bon | bon |  |
| [village/ruelles-escaliers](village/ruelles-escaliers/README.md) | partiel | 2 | 2 / 4 | partiel | partiel | oui |
| [village/maisons-remarquables](village/maisons-remarquables/README.md) | bon | 2 | 0 / 0 | bon | bon |  |
| [village/toits-du-bourg](village/toits-du-bourg/README.md) | bon | 0 | 1 / 4 | bon | bon |  |
| [village/chapelle-saint-aubert](village/chapelle-saint-aubert/README.md) | bon | 0 | 1 / 1 | bon | bon |  |
| [site/vues-lointaines-baie](site/vues-lointaines-baie/README.md) | bon | 0 | 1 / 2 | bon | bon |  |
| [site/vues-aeriennes](site/vues-aeriennes/README.md) | partiel | 0 | 21 / 23 | partiel | bon ↑ |  |
| [site/bois-nord-rochers](site/bois-nord-rochers/README.md) | aucun | 0 | 0 / 4 | aucun | aucun | oui |
| [documents/plans-gravures](documents/plans-gravures/README.md) | aucun | 0 | 16 / 27 | aucun | partiel ↑ |  |
<!-- PLANS-INDEX-END -->

## Ce qui manque vraiment (en clair)

- **Aucune photo fiable** : transept sud, toitures / vues hautes (quelques images de drone seulement), côté mer des remparts (que des images vidéo), bois du nord et rochers, tour Denis (démolie en 1732, voir plus bas).
- **Très peu de photos** : tourelle d'escalier (2 clichés sûrs + 3 candidats + images de drone), pignon nord (3 clichés depuis le cloître + 1 candidat + drone), tour Basse (2), tour de la Liberté (3), transept nord (8 dont 5 vues du cloître).
- **Ruelles et escaliers** : 5 photos sûres seulement ; le reste est de l'image vidéo (plages horaires approximatives).

## LiDAR et relevés : ce qu'on a et ce qu'il permet

**Données trouvées.** (1) LiDAR HD IGN, dalle 0367-6847 (mission 25LHDEE, acquisition du 4 mars 2026, Licence Ouverte 2.0), citée dans le dépôt (Traverse/Documentation/Degre.md, Sources.md, Controle/Altitudes.txt) mais **absente du dépôt et de la boîte** : je l'ai téléchargée (77 Mo, 14 791 744 points) dans `/workspace/msm-lidar/` et extrait 6,7 M de points autour du Mont. (2) Les grilles de marche du modèle (eglise.npz, crypte.npz, bourg.npz, parvis.npz) sont dérivées du modèle, pas des relevés. (3) Le « scan » Drones-Center (photogrammétrie CC BY 4.0) n'existe que **dans les .blend** (Traverse.blend 587 Mo, Mont-Saint-Michel-Merveille.blend 569 Mo) : je ne l'ai pas ouvert (pas de Blender). Il porte les faces verticales que le LiDAR aérien n'a pas. (4) Les nuages de points intérieurs d'Art Graphique & Patrimoine n'ont jamais été obtenus (Sources.md).

**Lecture générale.** 12–40 pts/m² sur les toits et les sols (plusieurs bandes de vol), classes IGN utilisables (sol 2, végétation 3–5, bâti 6) ; sol visible sous les arbres. Mais seulement ≈0,5–2 pts/m² sur les murs et 4–18 % de points « verticaux » : les façades sont sous-échantillonnées, les ruelles sous les toits ou les arbres n'ont pas de sol. Ce que le LiDAR donne : **hauteurs d'égout et de faîtage, emprises, pentes, profil du rocher, tracé des falaises**. Ce qu'il ne donne pas : baies, rose, escalier à vis, étages, parements.

| Zone lacune | Ce que le LiDAR donne | Ce qu'il ne donne pas | Figure |
|---|---|---|---|
| Pignon nord / flanc nord de la nef | ≈27 pts/m² ; profil du pignon et rampants ; faîtage du bras nord ≈ 99,1–99,9 m NGF ; nef ≈ 102 m ; contreforts du flanc nord visibles | mur du pignon ≈1,1 pt/m² (pas de rose) ; flanc nord caché sous ≈80 m NGF par les toits du cloître/Merveille | abbaye/exterieur/pignon-nord/lidar/lidar_pignon-nord.png ; abbaye/exterieur/nef-flancs/lidar/lidar_flanc-nord-nef.png |
| Merveille face nord | ≈40 pts/m² ; profil en gradins du mur et du rocher (92 → 50 m NGF) ; toits 92,8 m ; mur ≈2,1 pts/m² | baies, parement ; pied du mur masqué par ≈95 000 pts de végétation | abbaye/exterieur/merveille-faces/lidar/lidar_merveille-face-nord.png |
| Bois du nord / rochers | sol sous canopée (356 000 pts), arbres (461 000 pts), pente du rocher, falaises et bâti | rochers verticaux sous-échantillonnés ; texture | site/bois-nord-rochers/lidar/lidar_bois-nord-rochers.png |
| Tourelle d'escalier | petite structure ronde ≈4 m, sommet 103,6 m NGF, 25 pts/m² en toiture | murs ≈0,5 pt/m² : ni escalier ni ouvertures | abbaye/exterieur/tourelle-escalier/lidar/lidar_tourelle-escalier.png |
| Tours Liberté / Basse / Roy | emprise ronde, couronnement ≈25–28 m NGF, 12–23 pts/m² | faces sur la mer (3–7 % de points verticaux) | remparts/tour-de-la-liberte/lidar/lidar_tour-liberte.png ; tour-basse ; tour-du-roi |
| Tour Denis | rien : démolie en 1732, fondations ≈1,5 m sous la grève (Inrap 2011) | tout | remparts/tour-denis/README.md |
| Étages de la Grande Rue | toitures, égouts, faîtages, emprises, pente de la rue (sol à 100 % sur l'axe) | façades (6,8 % de points verticaux) : étages et ouvertures invisibles | village/grande-rue/lidar/lidar_grande-rue-haut-du-bourg.png |
| Ruelles / escaliers latéraux | sol visible sur 78–94 % des axes pour Poste, Gué, Grand Degré, Truie qui File, Cocus ; pente approximative | Chemin des Remparts 31 %, Ruelle de l'Église 29 %, Cimetière 40 %, Escalier de la Liberté 20 % ; marches non résolues | village/ruelles-escaliers/lidar/lidar_ruelles-escaliers.png |

Vue d'ensemble : site/vues-aeriennes/lidar/lidar_overview_topdown.png. Scripts et mesures : tools/lidar/ (metrics_*.json). Limite de méthode : points « verticaux » estimés par normales locales (10 voisins) ; densités murales par zone indicatives ; la tuile s'arrête à y≈190 m (nord) et x≈240 m (est).

## Sources et licences

- Commons : 1 560 images (CC BY / CC BY-SA / CC0 / domaine public ; 89 sont des images extraites de vidéos CC, usage interne). Auteur, licence, URL dans le manifest.
- Panoramax : 91 vues (thosam, msm50170, amcrepin ; CC BY-SA 4.0), URL dans le manifest ; téléchargées en local (1920 px max).
- YouTube : images tirées de 9 vidéos, versées au dépôt avec l'accord de chaque chaîne (voir `LICENCES.md`) ; crédit de la chaîne, URL et horodatage dans manifest.csv.
- POP Mémoire : 339 images © Ministère de la Culture (France), Médiathèque du patrimoine et de la photographie, publiées avec l'accord du ministère (voir `LICENCES.md`).
- LiDAR : © IGN, Licence Ouverte 2.0. OSM (positions des tours) : ODbL.

## Reconstruire

Scripts dans tools/ : classify.py (règles + corrections visuelles), link.py (liens physiques), build_docs.py (README, planches, manifests), build_index.py (ce fichier). Les classements « visuel » ont été faits sur planches contact ; tous les autres viennent des tags du manifest Commons, du titre ou de plages horaires de vidéo.

<!-- ENRICH-INT-BEGIN -->
## Enrichissement des salles intérieures (15 déc. 2026)

Sept nouveaux dossiers sous abbaye/interieur/ (chacun avec README, manifest, planche contact) : tribunes-abbatiale, logis-abbatiaux, cellier, escalier-nord-sud, chapelle-saint-etienne, cachots, notre-dame-des-trente-cierges. Dix dossiers existants complétés (crypte-notre-dame-sous-terre, crypte-saint-martin, aumonerie-citerne, promenoir-des-moines, grande-roue-poulain, eglise-nef, refectoire, salle-des-chevaliers, salle-des-hotes, salles-diverses). Détail, sources, lacunes : documents/INTERIEURS_ENRICHISSEMENT_2026-12-15.md.

| Salle (dossier) | Avant : photos / plans | Après : photos / plans |
|---|---|---|
| tribunes-abbatiale | nouveau dossier (éléments épars ailleurs) | 14 / 9 |
| logis-abbatiaux | nouveau dossier (éléments épars ailleurs) | 1 / 19 |
| cellier | nouveau dossier (éléments épars ailleurs) | 4 / 6 |
| escalier-nord-sud | nouveau dossier (éléments épars ailleurs) | 8 / 6 |
| chapelle-saint-etienne | nouveau dossier (éléments épars ailleurs) | 22 / 7 |
| cachots | nouveau dossier (éléments épars ailleurs) | 16 / 0 |
| notre-dame-des-trente-cierges | nouveau dossier (éléments épars ailleurs) | 14 / 0 |
| crypte-notre-dame-sous-terre | 10 / 1 | 23 / 4 |
| crypte-saint-martin | 16 / 0 | 24 / 4 |
| aumonerie-citerne | 11 / 4 | 26 / 8 |
| promenoir-des-moines | 10 / 7 | 20 / 10 |
| grande-roue-poulain | 8 / 0 | 52 / 0 |
| eglise-nef | 66 / 13 | 66 / 17 |
| refectoire | 36 / 8 | 38 / 9 |
| salle-des-chevaliers | 35 / 8 | 37 / 8 |
| salle-des-hotes | 35 / 3 | 36 / 3 |
| salles-diverses | 38 / 17 | 41 / 17 |

Avant/après : photos = images Commons (hors images de vidéos) ; plans = plans, coupes, planches et pages de livres (Corroyer, Gout, Commons). Un même plan peut figurer dans plusieurs dossiers (liens, rôle « secondaire »).
<!-- ENRICH-INT-END -->

(15 déc. 2026, soir) Ajouts : 107 images POP de plus (446 au total), les planches XIII à XXI de Gout 1910 et 21 originaux pleine définition de scans Gallica, copiés depuis Wikimedia Commons (source `commons-gallica-hd`, fichiers `gallicahd_*`). Voir `documents/plans-gravures/README.md` et `documents/pop-memoire/README.md`.

(15 déc. 2026, nuit) Ajouts : 17 plans de Corroyer (1872-1888) des Archives départementales de la Manche et l'estampe « Le Mont Saint-Michel (au poisson) » de Gabriel-Belot, reproductions publiées par histoirepontorson.eu (sources `pontorson-ad50` et `pontorson-bnf`, fichiers `ad50_*` et `bnf_belot_*`, de 3 000 à 6 600 px). Le plan général 28 Fi 133 (3928×5242) est la variante de 1877 du plan de 1874 déjà présent (`wc_015`, 1046×1400). S'y ajoutent 9 planches hors-texte de Gout 1910 : les frontispices des tomes 1 et 2, les cartes de la baie (planches II à IV), les carreaux émaillés (V et VI) et les peintures des chapelles Saint-Étienne (VII) et des Trente Cierges (VIII). Enfin, l'image POP APMDP051232 (Grand Degré) a été récupérée. La gravure de Nicolas de Fer (1705, 1 Fi 5-472) n'a pas été ajoutée : elle est déjà présente (`wc_017`).

(15 déc. 2026, nuit, suite) Ajouts depuis histoirepontorson.eu, fichiers originaux sans suffixe : le plan de Bellin (1764, 3326×4253), « Le Mont-Saint-Michel au 17ème » (BnF GE D-1305, 5321×3951), le plan de Nicolas de Fer de la BnF (GE DD-2987 (1096), 5226×3659 ; version haute définition du plan wc_014, 1024×729), le « Plan du Mont-Saint-Michel (16..-17..) » (BnF GE SH 18 PF 38 DIV 7 P 1 D, 5259×3829), le plan général des propriétés de l'État de 1903 (1 Fi 5-1173, 3912×2655) et trois cartes des enclos et des digues de la baie (1 Fi 5-555, 1 Fi 5-556, 1 Fi 5-583). Non ajoutés, car déjà présents en meilleure définition : les deux plans de Desquesmes (1833), le plan de Sagot (1850) et le plan de Jaussaud dit Labé (1757).

(16 déc. 2026) Ajouts depuis histoirepontorson.eu, fichiers originaux sans suffixe : 159 gravures, dessins et photos anciennes du Mont-Saint-Michel (vues générales, digue et grève, village et Grande Rue, portes, Châtelet et Grand Degré, remparts et tours, cloître, terrasse de l’ouest, dessins de Bouet vers 1847, de Champin, dessins de 1842, gravures de Jollain, Doré, Peeters et Rochebrune, photos de l’agence Rol de 1922, vues aériennes IGN de 1921, albums familiaux Javary). Trois d’entre elles sont la même image qu’une image POP déjà présente, en plus haute définition : 1 Fi 5-523 Bouet (2696×3859, contre 508×750 pour AP07R06572), 1 Fi 5-533 côté Est (3952×2705, contre 750×506 pour AP07R06365) et 28 Fi 89 terrasse de l’ouest (2499×1780, contre 674×512 pour AP66N00024). Non ajoutés : 1 Fi 5-1215, copie plus petite et coloriée de la gravure de Jollain ; 1 Fi 6-544, image de confrérie qui ne montre pas le monument ; 5 Fi 88, lithographie de Pontorson. Les conditions de réutilisation des reproductions publiées par histoirepontorson.eu n’ont pas été vérifiées. Détail dans documents/plans-gravures/README.md.

<!-- VILLAGE-20261217-START -->
## Complément du 17 déc. 2026 : passe « village et ruelles »

404 photos nouvelles, rangées par sous-zone dans des sous-dossiers de `commons/` et `panoramax/` de chaque partie (les fichiers déjà présents ne bougent pas). Sources : **Wikimedia Commons** (catégories du village, des rues, des maisons, de Saint-Pierre et du cimetière ; 288 images, copies réduites à 1 920 px au plus, auteur et licence dans le manifest) et **Panoramax** (séquences de rue géolocalisées ; 116 images en définition SD 1 920 px, licence CC BY-SA 4.0 ou Licence Ouverte 2.0 selon la séquence, producteur crédité). Classement par sous-zone fait à l’œil sur planches-contact, aidé pour Panoramax par la voie OpenStreetMap la plus proche du point GPS. Chaque ligne ajoutée porte le flag « ajout village 17/12/2026 ». Les lignes « à confirmer » déjà présentes ne sont pas recomptées.

**Vidéos YouTube** : trois marches filmées ont été téléchargées et découpées en images (A walk around the world `s3aqcPtH8yk` et `5EMjtOt5qd8`, chaîne déjà approuvée ; Haswell Travelled `P5NASyRh_O4`, chaîne non encore approuvée), mais le tri, le filtre de netteté et le dédoublonnage n’ont pas été terminés avant la clôture : **aucune image vidéo n’a été ajoutée** pour le village. POP / Mérimée : pas de nouvel ajout dans cette passe.

| Partie | Photos Commons + Panoramax avant → après | Ajoutées (Commons / Panoramax) | Sous-dossiers de sous-zone (images) |
|---|---|---|---|
| [village/grande-rue](village/grande-rue/README.md) — Grande Rue (par tronçon) | 180 → 312 | 132 (83 / 49) | `grande-rue-basse-entree` (9), `grande-rue-depuis-haut` (1), `grande-rue-entree-portes` (6), `grande-rue-facades` (5), `grande-rue-haute-escaliers-grand-degre` (14), `grande-rue-hotels-poulard` (7), `grande-rue-pres-escalier-de-la-poste` (3), `grande-rue-rue` (87) |
| [village/ruelles-escaliers](village/ruelles-escaliers/README.md) — Ruelles, venelles et escaliers | 5 → 62 | 57 (20 / 37) | `chemin-des-remparts` (15), `chemin-des-remparts-interieur` (5), `escalier-tour-de-la-liberte` (2), `escaliers-truie-qui-file` (5), `impasse-tour-basse` (4), `impasse-tour-boucle` (3), `ruelle` (6), `ruelle-des-cocus` (2), `ruelles-non-nommees` (9), `venelle-de-mal-clos` (1), `venelle-du-tripot` (5) |
| [village/saint-pierre-cimetiere](village/saint-pierre-cimetiere/README.md) — Saint-Pierre et cimetière | 86 → 122 | 36 (36 / 0) | `cimetiere` (18), `saint-pierre-abords` (7), `saint-pierre-croix` (1), `saint-pierre-exterieur` (4), `saint-pierre-statue-jeanne-darc` (6) |
| [village/maisons-remarquables](village/maisons-remarquables/README.md) — Maisons remarquables | 43 → 126 | 83 (83 / 0) | `ancien-hotel-licorne` (2), `ancien-presbytere` (3), `auberge-saint-pierre` (3), `facades` (35), `hotel-mouton-blanc` (2), `hotel-saint-pierre` (3), `hotellerie-escu-de-bretaigne` (2), `hotellerie-sirene` (3), `immeubles-entree` (1), `logis-saint-symphorien` (2), `logis-tiphaine-exterieur` (1), `maison-adossee-remparts` (1), `maison-artichaut` (1), `maison-attenante-truie` (1), `maison-de-l-eperon` (1), `maison-dite-les-terrasses` (4), `maison-grande-rue-remparts` (1), `maison-piquerel` (2), `maison-ponceau-eudes` (2), `pot-de-cuivre` (3), `truie-qui-file` (3), `villa-bellevue` (3), `villa-saint-michel` (4) |
| [village/toits-du-bourg](village/toits-du-bourg/README.md) — Toits du bourg | 12 → 75 | 63 (63 / 0) | `toits-du-bourg` (63) |
| [village/jardins](village/jardins/README.md) — Jardins et terrasses | 41 → 44 | 3 (3 / 0) | `jardins-terrasses` (3) |
| [village/chapelle-saint-aubert](village/chapelle-saint-aubert/README.md) — Chapelle Saint-Aubert | 25 → 25 | 0 (0 / 0) | — |
| [portes-chatelet-grand-degre/avancee-boulevard](portes-chatelet-grand-degre/avancee-boulevard/README.md) — Avancée / boulevard (entrée du village) | 49 → 52 | 3 (0 / 3) | `avancee-boulevard` (3) |
| [portes-chatelet-grand-degre/porte-du-roy](portes-chatelet-grand-degre/porte-du-roy/README.md) — Porte du Roy / boulevard (entrée du village) | 17 → 32 | 15 (0 / 15) | `porte-du-roy-boulevard` (15) |
| [remparts/chemin-de-ronde](remparts/chemin-de-ronde/README.md) — Chemin de ronde de la Barbacane (côté village) | 81 → 93 | 12 (0 / 12) | `chemin-de-ronde-barbacane` (12) |

**Encore mince** : ruelle des Cocus (2 vues Panoramax), venelle de Mal Clos (1), ruelle des Pieds Rouges (0 retenue : la seule vue GPS proche montre la baie), escalier de la Poste (vues GPS proches mais montrant la Grande Rue, rangées dans `grande-rue/panoramax/grande-rue-pres-escalier-de-la-poste/`), escalier de la tour de la Liberté (2), Logis Tiphaine extérieur (1), Maison de l’Artichaut (1), jardins (3 nouvelles), intérieur du chemin des Remparts côté maisons. Pas de nouvelles images vidéo triées.
<!-- VILLAGE-20261217-END -->

<!-- PASSE2-20261217-START -->
## Complément du 17 déc. 2026 (2e passe) : zones minces

35 photos nouvelles : 21 Wikimedia Commons, 11 Panoramax (grève, licence CC BY-SA 4.0), 3 POP Mémoire (rangées dans `documents/pop-memoire/images/`). Doublons écartés par titre Commons, identifiant Panoramax et référence POP.

| Partie | Fichiers image avant → après (hors video/) | Ajouts |
|---|---|---|
| [village/jardins](village/jardins/README.md) | 48 → 50 | 2 Wikimedia Commons, 1 POP Mémoire |
| [village/maisons-remarquables](village/maisons-remarquables/README.md) | 135 → 135 | 2 POP Mémoire |
| [remparts/enceinte-fanils](remparts/enceinte-fanils/README.md) | 7 → 14 | 4 Wikimedia Commons, 3 Panoramax |
| [remparts/tour-basse](remparts/tour-basse/README.md) | 10 → 10 | aucune image libre nouvelle trouvée |
| [remparts/tour-de-la-liberte](remparts/tour-de-la-liberte/README.md) | 12 → 19 | 2 Wikimedia Commons, 5 Panoramax |
| [remparts/tour-de-la-reine](remparts/tour-de-la-reine/README.md) | 12 → 16 | 1 Wikimedia Commons, 3 Panoramax |
| [remparts/tour-de-l-arcade](remparts/tour-de-l-arcade/README.md) | 16 → 17 | 1 Wikimedia Commons |
| [remparts/tour-denis](remparts/tour-denis/README.md) | 19 → 19 | aucune image libre nouvelle trouvée |
| [site/bois-nord-rochers](site/bois-nord-rochers/README.md) | 19 → 30 | 11 Wikimedia Commons |

Les comptes incluent les planches `contact_sheet*.jpg`, comme les chiffres de départ ; les images POP (dans `documents/pop-memoire/images/`) ne sont pas dans ces comptes. Les planches n’ont pas été régénérées.

**Images de vidéos du village** (949 images à 1 image / 2 s, hors dépôt) : 48 retenues et rangées dans les dossiers `video/` (hors dépôt). Haswell Travelled `P5NASyRh_O4` : 43 (cleared=no) ; A walk around the world `s3aqcPtH8yk` + `5EMjtOt5qd8` : 5 (cleared=yes). `5EMjtOt5qd8` (passerelle au coucher du soleil) et `s3aqcPtH8yk` (intérieur de l’abbaye) ne montrent pas les ruelles ; seules quelques vues des Fanils et du versant nord-ouest en sont tirées. Détail dans `documents/video-refs/COVERAGE_SUMMARY.md`.

**Encore mince** : ruelle des Cocus, venelle de Mal Clos, ruelle des Pieds Rouges et escalier de la Poste (aucune photo libre nouvelle identifiable sur Commons, Panoramax ou POP), Logis Tiphaine extérieur (la catégorie Commons ne contient que l’intérieur du musée ; seul le jardin vient de POP), tour Basse et tour Denis (rien de nouveau), identification des tours vues de la grève à confirmer (voir la note Gout dans `remparts/tour-denis/README.md`).
<!-- PASSE2-20261217-END -->

<!-- PASSE3-20261217-START -->
## Complément du 17 déc. 2026 (3e passe) : vues plongeantes sur les jardins et vues vers le bas

16 photos nouvelles, toutes de Wikimedia Commons (licences libres : CC BY-SA 4.0, CC BY-SA 3.0, CC BY 3.0, domaine public). Doublons écartés par titre et par empreinte du fichier.

| Type | Partie | Photos avant → après (hors video/) | Ajouts |
|---|---|---|---|
| A : vue plongeante depuis les hauteurs / remparts sur les jardins derrière les maisons | [village/jardins](village/jardins/README.md) | 50 → 65 | 15 Wikimedia Commons (`commons/vues-plongeantes/`) |
| B : vue depuis un palier vers le bas des escaliers | [village/ruelles-escaliers](village/ruelles-escaliers/README.md) | 89 → 90 | 1 Wikimedia Commons (`commons/vues-vers-le-bas/`), vue vers le bas le long du rempart, pas depuis un palier d'escalier |

Les comptes incluent les planches `contact_sheet*.jpg`. Panoramax : aucune image retenue (escaliers et rues photographiés en montée ou à plat). POP Mémoire : aucune image nouvelle retenue (escaliers vus en montée ; le jardin du Logis Tiphaine APMH0089023 est déjà présent). Aucune nouvelle image YouTube indexée pour ces deux angles.

**Encore mince** : vues prises depuis un palier d'escalier et regardant vers le bas des marches (type B).
<!-- PASSE3-20261217-END -->

<!-- PASSE4-20261217-BEGIN -->
## Ajout 4e passe — 17 décembre 2026 (pinacles de l'abbaye, +74 photos Wikimedia Commons)

Collecte ciblée sur les pinacles gothiques de l'abbaye (chevet flamboyant, arcs-boutants, culées, crochets, fleurons, gâbles, gargouilles, balustrades, escalier de dentelle, flèche et tour de croisée, toitures et tourelle). Sources vérifiées : Wikimedia Commons (+74 photos retenues après dédoublonnage et tri visuel ; rangées dans `<zone>/commons/pinacles/cc4_*.jpg`), POP Mémoire (aucune nouvelle notice illustrée libre au-delà des 76 déjà présentes pour le chevet et des 16 pour la flèche), Panoramax (104 clichés autour de l'abbaye vérifiés visuellement, tous pris au niveau des rues/grève sans détail exploitable des pinacles).

| Zone | Avant | Ajout | Après |
|---|---:|---:|---:|
| `abbaye/exterieur/chevet-arcs-boutants` | 128 | +48 | 176 |
| `abbaye/exterieur/fleche-tour-croisee` | 112 | +18 | 130 |
| `abbaye/exterieur/merveille-faces` | 106 | +1 | 107 |
| `abbaye/exterieur/toitures-vues-hautes` | 31 | +5 | 36 |
| `abbaye/exterieur/tourelle-escalier` | 15 | +2 | 17 |
<!-- PASSE4-20261217-END -->

<!-- PASSE5-20261218-BEGIN -->
## Complément du 18 déc. 2026 (5e passe) : ruelles du bourg, tours Basse et Denis, vues vers le bas, dessins de pinacles, accès à Notre-Dame-sous-Terre

1 photo nouvelle, de Wikimedia Commons (CC BY-SA 4.0). Doublons écartés par titre Commons, identifiant Panoramax, référence POP et comparaison d'empreinte visuelle avec les images déjà présentes.

| Cible | Partie | Ajouts |
|---|---|---|
| 1. Ruelles et extérieurs du bourg (ruelle des Cocus, venelle de Mal Clos, ruelle des Pieds Rouges, escalier de la Poste, extérieur du Logis Tiphaine) | [village/ruelles-escaliers](village/ruelles-escaliers/README.md), [village/maisons-remarquables](village/maisons-remarquables/README.md) | aucune image libre nouvelle identifiable |
| 2. Tour Basse et tour Denis | [remparts/tour-basse](remparts/tour-basse/README.md), [remparts/tour-denis](remparts/tour-denis/README.md) | aucune image libre nouvelle identifiable |
| 3. Vues depuis un palier vers le bas des escaliers | [village/ruelles-escaliers](village/ruelles-escaliers/README.md) | 1 Wikimedia Commons (`commons/vues-vers-le-bas/cc5_2a9c88ff4f.jpg`) : vue plongeante sur le Grand Degré le long du rempart, prise en hauteur, pas depuis un palier |
| 4. Dessins cotés de pinacles isolés de l'abbaye | [abbaye/exterieur/chevet-arcs-boutants](abbaye/exterieur/chevet-arcs-boutants/README.md) | aucun dessin de détail de pinacle isolé trouvé |
| 5. Escaliers d'accès et entrée de la chapelle Notre-Dame-sous-Terre | [abbaye/interieur/crypte-notre-dame-sous-terre](abbaye/interieur/crypte-notre-dame-sous-terre/README.md) | aucune image libre nouvelle ; les deux photos d'entrée déjà présentes (`ND Sous Terre - Entree (01)` et `(02)`) restent les seules vues de l'accès |

**Encore mince** : les cinq cibles ci-dessus restent lacunaires, sauf l'ajout d'une vue plongeante sur le Grand Degré.
<!-- PASSE5-20261218-END -->
