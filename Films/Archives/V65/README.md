# Mont-Saint-Michel · Marches et murets · V65

La visite suit les 50 plans du village. Cette livraison reprend les quatre ressauts et la saillie relevés en [V64](../V64/), deux angles de courtine et trois portions de muret. Toutes les mesures portent sur les maillages Blender. Les photos présentées ici sont des rendus du projet. Aucun nouveau relevé LiDAR ni nouveau calage sur photographie n’a été effectué pour cette passe.

## Voir les reprises

- [Carnet illustré](Carnet.pdf) · 15 pages avec carte, dix comparaisons, plan du calvaire, quatre coupes et bilan. Les repères, les numéros en pied de page et la table des matières sont cliquables.
- [Comparer.html](Comparer.html) · télécharger le fichier puis l’ouvrir localement dans un navigateur. La carte, le curseur, le bouton **Voir le détail** et le plein écran fonctionnent hors connexion. Les liens des originaux 4K demandent une connexion si les images intégrées ont été réduites.
- [Inventaire des murets](Controle/revue.md) · coordonnées dans la scène et comparaison avec la V64. Le repérage de deux surfaces voisines ne suffit pas à justifier une démolition.

| Vue | Plan | Sujet | V64 | V65 |
|---|---|---|---|---|
| A | P034 | Calvaire de Saint-Pierre | [Avant](Avant/A.jpg) | [Après](Photos/A.jpg) |
| B | P027 | Ruelle de l’Église | [Avant](Avant/B.jpg) | [Après](Photos/B.jpg) |
| C | P049 | Arrivée au jardin haut | [Avant](Avant/C.jpg) | [Après](Photos/C.jpg) |
| D | P049 | Pied de la promenade | [Avant](Avant/D.jpg) | [Après](Photos/D.jpg) |
| E | P049 | Muret du jardin haut | [Avant](Avant/E.jpg) | [Après](Photos/E.jpg) |
| F | P009 | Courtine côté escalier | [Avant](Avant/F.jpg) | [Après](Photos/F.jpg) |
| G | P009 | Retour face à la baie | [Avant](Avant/G.jpg) | [Après](Photos/G.jpg) |
| H | P015 | Montée aux Poulains | [Avant](Avant/H.jpg) | [Après](Photos/H.jpg) |
| I | P015 | Tronçon ouest | [Avant](Avant/I.jpg) | [Après](Photos/I.jpg) |
| J | P015 | Tronçon est | [Avant](Avant/J.jpg) | [Après](Photos/J.jpg) |

Chaque paire conserve position, cible, focale, lumière et exposition. Les temps renvoient au plan local V64 à 15 images par seconde. Les axes de visée sont choisis pour inspecter les reprises. En A, la caméra des tirages reste fixe pour comparer le pied du socle. Le nouveau trajet est visible dans Blender et sur le plan page 13.

## Vérifications

Les [profils](Controle/profils.json) recoupent les mêmes témoins espacés d’environ 10 cm sur les bandes situées à 30 cm de l’axe. Chaque coupe comprend 93 points par version. Les sauts sont des écarts de hauteur entre deux sondes. Le seuil de travail de 24 cm ne constitue pas un critère d’accessibilité.

| Voie | Bande et station V64 | Écart initial | Après reprise |
|---|---|---:|---:|
| w949028513 · ruelle | droite 17 | 27,21 cm | 16,125 cm |
| w949681037 · palier | gauche 4 | 27,85 cm | 19,117 cm |
| w949712892 · palier | gauche 23 | 26,52 cm | 17,616 cm |
| w949713956 · parement | droite 13 | 25,02 cm | 0,304 cm |

- **Calvaire** · w948635360, contact initial de 46,72 cm à droite. Le trajet conserve ses deux extrémités et passe au sud de la marche haute. Seules les 58 premières positions de P034 sont concernées. La caméra se décale de 43,1 cm au maximum. La marche basse demeure au départ.
- **Voirie** · [348 voies](Controle/reseau-apres.json), 2 740,085 m en plan. Sur 27 933 stations et 139 665 sondes verticales, les alertes passent de 34 à 29, toutes liées à la pente. Les rives extérieures sont indicatives. Les [355 raccords](Controle/raccords-apres.json) forment une seule composante, sans segment en double. Cinq raccords demandent encore une lecture de la pente ou de la végétation. Aucun contact pour les [111 384 sondes latérales](Controle/laterales-apres.json).
- **Visite** · [30 436 positions](Controle/marche-v65.json), sans traversée de paroi, défaut d’appui ou cadrage bouché. Il reste 629 positions distinctes à examiner, avec 66 bords proches et 564 fortes pentes. Les catégories peuvent se cumuler.
- **Courtine** · deux angles, six joints et 48 sommets soudés. Les recouvrements en plan des couronnements passent de 0,291 et 0,276 m² à zéro aux deux retours. Voir les [mesures par joint](Controle/reprises.json).
- **Jardin haut et Poulains** · 74 dalles sur 50,15 m relient les deux ouvrages conservés. Le [contrôle des tablettes](Controle/tablettes.json) teste leur couverture en plan et 1 150 coupes transversales, soit 5 750 sondes. Aucun trou intérieur ni recouvrement entre les dessus ajoutés. Aux Poulains le décalage local aux bords reste inférieur à 5 mm. Au jardin haut, un chant vertical descend jusqu’à 29,9 cm pour rejoindre le niveau inférieur. Le dessin de ces raccords est une hypothèse à confirmer, notamment près du retour M68 où trois travées restent intactes.
- **À poursuivre** · 112 groupes signalés contre 114, dont 78 proches des voies. Les contrôles portent sur une sélection de couronnements identifiés par nom et matériau. Ils ignorent les murs sans couronnement reconnu et les instances. Les tablettes sont testées à part. Aucune extrapolation à tous les murs du Mont.

## Ouvrir la visite

Dans un dossier vide, enregistrer [telecharger.py](telecharger.py) et exécuter avec Python 3.11 ou plus récent.

```sh
python3 telecharger.py --blender
python3 telecharger.py --blender --verifier
```

Ouvrir ensuite **Village/Scenes/Passages.blend** dans Blender 4.5 LTS et choisir la caméra active. Les marqueurs de la chronologie sélectionnent les 50 plans. Conserver les chemins relatifs des huit bibliothèques. L’option `--blender` récupère également la scène V64 de départ pour reconstruire la V65. Sans cette option, le programme récupère le dossier d’étude seul et permet de le vérifier avec `python3 telecharger.py --verifier`.

## Situer les points à revoir dans Blender

Une fois la scène ouverte, charger [Atelier/reperes.py](Atelier/reperes.py) dans l’éditeur de texte de Blender et lancer le script. La collection **V65 • Repères de contrôle** sépare les 78 points près des voies, les 34 autres points de maçonnerie et les 29 pentes. Les cubes indiquent un recouvrement, les sphères des rives proches et les axes une pente. Les identifiants B001 à B112 renvoient à l’[inventaire](Controle/revue.md).

Chercher par exemple **B056** dans le gestionnaire de collections, sélectionner le repère puis utiliser *Vue → Cadrer la sélection* dans la vue 3D. Les propriétés personnalisées donnent les ouvrages et coordonnées. Les repères sont des objets vides exclus du rendu. Le script n’enregistre rien sur le disque et une seconde exécution ne les duplique pas.

## Reproduire dans une copie de travail

Calcul initial sous Python 3.11 avec bpy 4.5.17 LTS, NumPy 1.26, SciPy et Shapely 2.1.2. Les tirages utilisent Cycles OptiX, AgX, 80 échantillons au maximum et le ciel CC0 [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky). Les originaux sont des JPEG 3 840 × 2 160. Les mesures et images recalculées peuvent avoir des empreintes différentes. Exécuter ces opérations sur une copie après vérification des originaux.

```sh
python3 Atelier/scene.py --verifier
python3 Atelier/verification.py
python3 Atelier/profils.py
python3 Atelier/tablettes.py
python3 Atelier/paralleles.py Village/Scenes/Retouches.blend avant
python3 Atelier/paralleles.py Village/Scenes/Passages.blend apres
python3 Atelier/revue.py
python3 Atelier/tirages.py avant
python3 Atelier/tirages.py apres
```

Pour reconstruire depuis la V64, déplacer d’abord `Passages.blend` hors de la copie de travail et exécuter `python3 Atelier/scene.py` sans option. Les tirages sortent dans `Avant65` et `Photos65`. Copier les **deux** séries recalculées et leurs notices dans `Avant` et `Photos` de la copie avant de relancer `python3 Atelier/edition.py` avec Pillow, ReportLab et les polices Liberation Sans et Serif. Les [cadrages](Atelier/cadrages.json), [notes](Controle/notes.json), [contrôles](Controle/validation.json) et [empreintes](SHA256SUMS) accompagnent la restitution.

Axes adaptés du projet, © contributeurs [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Voir les [conditions du projet](DROITS.md) et les [notices des sources](Droits/).
