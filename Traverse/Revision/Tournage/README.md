# Le Mont-Saint-Michel · Revue avant tournage

Ouvrir **Traverse-Tournage.blend** avec Blender 4.5 LTS. Le fichier est autonome pour les trois parcours de jour. Il est livré séparément pour éviter une seconde copie de 725 Mio dans le dossier de contrôle. Extraire le dossier complémentaire à côté du fichier pour disposer aussi de la visite interactive. Le lanceur **Visiter.command** et le sous-dossier **scripts** doivent se trouver au même niveau que le fichier Blender.

- **Tournage.pdf** rassemble les décisions, les comparaisons de référence, les planches des films et le contrôle des raccords.
- **Comparer.html** fonctionne hors ligne. Les 68 paires de vues comprennent les 60 contrôles courants, sept vues de détail et un cadre isolé en studio. Glisser la séparation ou basculer entre les deux versions. Les écarts de caméra aux trois raccords font partie de la révision.
- [Visite.md](Visite.md) donne les commandes de promenade. Le mode de visite allégé n’affiche pas l’intégralité des matériaux de Cycles.
- [mesures/echelle.md](mesures/echelle.md) détaille les dimensions et le contrôle des appuis.

## Tourner

La Traversée est ouverte à l’image 398 sur les 1 721 images de la caméra principale. Les poses, durées, focales et expositions de ce parcours sont conservées. Le rendu est configuré en 2 560 × 1 440 à 20 i/s, PNG 16 bits. La sortie relative est `//rendus/TR/`.

Pour **Vol sacré** ou **Sous le chœur**, ouvrir le texte intégré **Tournage • choisir un plan.py** dans l’éditeur de texte de Blender. Indiquer le code de la prise sur la ligne PLAN puis lancer le texte avec Alt + P. Cette opération remplace les clés de la caméra et de la scène en mémoire et applique le profil de lumière du film. Enregistrer chaque prise dans une copie séparée. Rouvrir le fichier maître pour changer de plan. Aucune exécution automatique à l’ouverture. Les profils intègrent les 3 456 poses et ne dépendent pas du réseau.

| Code | Plan | Images locales | Durée |
|---|---|---|---|
| VM01 | Tour du Mont | 1–336 | 14 s |
| VM02 | Approche des remparts | 1–144 | 6 s |
| VM03 | Grande Rue | 1–216 | 9 s |
| VM04 | Auberge | 1–192 | 8 s |
| VM05 | Fournil puis rue | 1–168 | 7 s |
| VM06 | Portail et nef | 1–216 | 9 s |
| VM07 | Voûtes | 1–168 | 7 s |
| SC01 | Depuis la baie | 1–240 | 10 s |
| SC02 | À hauteur de pavé | 1–312 | 13 s |
| SC03 | Grand Degré | 1–312 | 13 s |
| SC04 | Le seuil | 1–336 | 14 s |
| SC05 | Lever les yeux | 1–360 | 15 s |
| SC06 | Crypte des Gros Piliers | 1–456 | 19 s |

Les prises à 24 i/s sont réglées sur 1 920 × 1 080, PNG 16 bits, AgX et Cycles. Les durées restent compatibles avec le montage et les pistes sonores d’origine. Chaque prise recommence à l’image 1. Les numéros indiqués sur les planches du PDF sont ceux du film entier. À titre d’exemple, l’image 589 du vol est l’image locale 109 de VM03.

Pour calculer une plage directement depuis un terminal situé dans le dossier de tournage, utiliser une commande de ce type.

```sh
blender -b Traverse-Tournage.blend --disable-autoexec --python-exit-code 1 -P atelier/tourner.py -- VM03 108 110 ./essais 1920 100
```

Les deux derniers arguments sont facultatifs et fixent la largeur et le plafond d’échantillons. Les PNG sont déposés dans un sous-dossier du nom du plan, sans écraser les images existantes. Utiliser des dossiers distincts par version et définition. Prévoir l’espace disque des séquences. Le profil de calcul reste celui du fichier. Le pilote historique dans atelier/Production est fourni pour la traçabilité. Il régénère les anciens mouvements et remplace les réglages de lumière.

**Cameras-Tournage.blend** contient les caméras seules pour le remontage. La bibliothèque **Cameras-des-deux-films.blend** est la source, **Cameras-Raccords.blend** l’étape intermédiaire avant harmonisation des expositions. Leurs profils de lumière sont appliqués dans la maquette par le sélecteur de prise. **La Veille** utilise le décor de nuit distinct du projet, avec une géométrie allégée pour l’axe nord. Ses sources se trouvent dans atelier/nuit, et trois rendus de contrôle dans nuit.

## Portée de la revue

Les 11 têtes de branche distantes et les quatre têtes des demandes d’intégration ont été comparées avec le relevé de la passe précédente. Le point de départ est Traverse-Passages.blend, SHA-256 `c1557be86eac710f5572bd59972a12417fe8e601f1a58480fa507801ccbd25ae`. Il réunit les travaux antérieurs sur les façades, le chevet, les fenêtres et les passages. Les autres films et le rendu de projection V18 d’origine sont conservés.

- Les 337 images de la scène ont été vérifiées par empreinte. Les coordonnées UV sont contrôlées sur les polygones utilisant un matériau avec texture UV. L’alerte retient un double de l’aire UV inférieur à 2 × 10⁻¹¹ sur une face d’aire géométrique supérieure à 10⁻⁷ en coordonnées locales. Cela ne garantit pas une densité de texture parfaite sur chaque pierre.
- Le profil solaire de chaque film est repris après la préparation des scènes. Le renvoi de ciel devient légèrement bleuté. L’éclairage de la baie reste chaud. Une courbe continue compense la traversée du passage sombre. Les sources visibles dans les chapelles et le chœur sont traitées séparément. Les valeurs d’émission ne mesurent pas la transmission du verre.
- Trois raccords du vol ont été adoucis sur 126 images au total. La bibliothèque de raccords conserve les autres poses. L’étape suivante modifie aussi les courbes d’exposition de VM02 à VM05 et de SC02. Les réglages sont dans mesures/exposition.json. Les écarts d’axe, de focale et de vitesse figurent dans mesures/verification-raccords.json. Les maxima des vingt pas centraux sont distincts des maxima sur les plans entiers, indiqués dans mesures/mouvement-final.csv. Les rotations les plus rapides de la rue et des boutiques sont à revoir à vitesse réelle, notamment VM04 à l’image globale 746 et VM05 à l’image 954. Le changement d’allure à la fin du tour et l’écart maximal de 18,2 cm dans la nef sont des choix de mise en scène.
- Les 5 177 poses animées, les six poses reconstruites et les 5 166 segments continus ont été testés contre les maillages évalués à l’image 398. Sonde de proximité à 20 cm, cinq rayons vers le plan proche et un rayon de liaison entre les poses successives. Les instances de collections sont comprises. Les instances purement procédurales, les déformations animées, les bords complets du plan proche et les arcs exacts entre les images échappent à ce test. Les coupures franches ne sont jamais reliées.
- Les 60 paires de travail utilisent Cycles à 400 px de large, trois échantillons, avec débruitage, marée de référence et décor figé. Les sept vues de rapprochement utilisent 624 px et six échantillons. Le cadre relève d’un essai de studio à huit échantillons. Les épreuves de raccord à 448 px activent le flou de caméra. Les quatre extraits de détail dans extraits-1080 utilisent une fenêtre de rendu de la sortie 1 920 × 1 080 en PNG 16 bits, huit échantillons et limite des textures à 2 048 px comme pour les épreuves. Les valeurs des CSV sont mesurées sur les PNG après AgX, en gris codé 0,2126 R + 0,7152 V + 0,0722 B. Les seuils des zones très sombres et très claires sont 10 et 249 sur 255.
- Les six poses V18 ont été reconstituées d’après les captures du film de 90 secondes. Les six extraits correspondants se trouvent dans photos/V18. La lumière, la focale et la trajectoire d’origine ne sont pas connues avec exactitude. L’ajustement de +0,42 IL de la troisième vue est un repère de cadrage indépendant. Il ne modifie pas la projection d’origine.
- Il s’agit d’une revue avant tournage. La validation temporelle à pleine définition reste à réaliser sur les séquences de production, en priorité les plombs fins devant le jour, le reflet de l’eau, le feu et les changements d’exposition. Les six intérieurs du village sont des créations du projet. Les mesures de la scène ne sont pas des cotes architecturales certifiées.

## Reproduire la révision

Utiliser Python 3.11 avec bpy 4.5.17 et NumPy. Les scripts de contrôle d’images utilisent aussi Pillow et ReportLab, avec les fontes DejaVu. Les opérations ci-dessous s’effectuent dans un nouveau dossier, avec les sous-dossiers atelier, mesures, scripts et les bibliothèques fournies. Les outils d’assemblage refusent d’écraser la scène. Il faut donc laisser le fichier de sortie hors de ce nouveau dossier au départ.

```sh
python atelier/test_plans.py
python atelier/assembler.py ../Passages/Traverse-Passages.blend Traverse-Tournage.blend
python atelier/verifier.py Traverse-Tournage.blend
python atelier/verifier_boutique.py ../Passages/Traverse-Passages.blend Traverse-Tournage.blend
LOT=1 python atelier/epreuves.py ../Passages/Traverse-Passages.blend avant
LOT=1 python atelier/epreuves.py Traverse-Tournage.blend apres
python atelier/detail_boutique.py ../Passages/Traverse-Passages.blend Traverse-Tournage.blend details
python atelier/obturateur.py Traverse-Tournage.blend
python atelier/nuit/nuit.py -- --dossier nuit --largeur 672 --samples 6 --flou --images 1 145 288
python atelier/bilan.py
python atelier/comparer.py
python atelier/livret.py
```

Les résultats image par image peuvent varier selon le matériel et le débruitage. Les fichiers de vérification et les réglages sont conservés dans mesures. Le dossier de révision Git contient les programmes et les relevés. Les visuels, la maquette et les données de visite sont distribués séparément.

## Crédits

Projet Mont-Saint-Michel 3D, bdubois-builds, CC BY 4.0 pour les contributions originales à la maquette et aux images. Extérieurs dérivés de Drones-Center pour le Centre des monuments nationaux, 2022. Cette révision modifie les matériaux, la géométrie, le cadrage et la lumière. Code sous GPL-3.0-or-later. Voir [crédits](Credits-modele.md), [licences](Licences-modele.md) et [sources photographiques](Licences-references.md). Les photographies restent sous leurs licences respectives. Les fichiers des témoins photographiques sont fournis sans modification de cadrage dans la présente révision.

- 1189, 1190 et vues du chemin, [registre des photos du passage](photos/lectures-passage.csv).
- Photos du chœur, [registre des sources](Sources-choeur.md).
- Pont et passerelle, [sources du Grand Degré](photos/credits-pont.md).
- Archives du projet, [crédits de la projection](photos/V18/Credits-V18.md).
