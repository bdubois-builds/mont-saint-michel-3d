# Salle des Hôtes et crypte des Gros Piliers

Les huit photos des [références 1.0](../References/NOTICE-photos.md) couvrent deux salles. Les planches complémentaires regroupent [35 vues de la salle des Hôtes](../References/photos/contact_sheets/fondations-salle-des-hotes.jpg) et [33 vues de la crypte](../References/photos/contact_sheets/fondations-crypte-gros-piliers.jpg), dont deux attributions incertaines dans cette dernière série. Plusieurs clichés de la version 1.0 y figurent aussi. Les vues individuelles du mur sud et du pavement apportent deux contrôles supplémentaires.

## Ce qui a changé dans la salle des Hôtes

| Vue | Observation | Correction ou limite |
|---|---|---|
| [F01](../References/F01.jpg) | Les pierres du mur alternaient du gris bleuté au brun avec beaucoup de contraste. Le dallage perdait les lignes brillantes dans l'axe des fenêtres. | Écart des teintes réduit, lumière chaude des appliques renforcée. Sur 809 dalles, chaque rive recule de 5 mm pour dégager le joint poli. Les reflets dépendent encore de l'angle et de l'échantillonnage. |
| [F02](../References/F02.jpg) | Les six fûts centraux recevaient le même granit brun que les grosses piles. Les fonds des deux cheminées étaient uniformément sombres. | Granit blond sur les fûts libres, traînées de suie distinctes dans les deux foyers. Le contraste de lumière naturelle dépend du soleil choisi pour la scène. |
| [F03, photo complémentaire 031](../References/par-zone/abbaye/interieur/salle-des-hotes/commons/fondations-salle-des-hotes_031.jpg) | Les trois ouvertures côté sud sont visibles. La photo montre trois portes ouvertes. Dans la maquette, la porte à gauche reste fermée. | Les nouvelles teintes s'appliquent également au mur sud. L'ouverture de la troisième porte supposerait de reconstruire sa destination au-delà du mur. Le parcours actuel reste inchangé. |
| [F04](../References/F04.jpg) | Les crochets manquaient de relief entre les grandes feuilles. Les voûtains paraissaient granuleux. | Ajout de douze tiges terminées par des boutons sur chacun des six chapiteaux libres. Relief du plâtre réduit. Le rail visible à gauche de la photo et les accidents de sculpture ne sont pas reproduits. |

## Ce qui a changé dans la crypte

| Vue | Observation | Correction ou limite |
|---|---|---|
| [F05](../References/F05.jpg) et [détail 014](../References/par-zone/abbaye/interieur/crypte-gros-piliers/commons/fondations-crypte-gros-piliers_014.jpg) | Le dessin initial répétait 36 cercles identiques. Le gros plan montre quatre quadrilobes, chacun composé de quatre carreaux, et une bordure à volutes. | Reconstruction du premier tapis en relief, avec 16 carreaux centraux, les volutes et le filet périphérique. Les petits motifs et l'usure restent interprétés. Le cadrage de détail s'appelle **Quadrilobes**. |
| [F06](../References/F06.jpg) | L'ancienne caméra montrait le premier panneau une seconde fois. La rosace du second panneau était très peu éclairée, sans la double frise visible sur le cliché. | Cadrage de comparaison dirigé vers le second tapis. La rosace est entourée de deux rangées de feuilles. L'éclairage local est renforcé. Le pilier à gauche et la petite porte du fond ne coïncident pas avec la photo. La vue de détail s'appelle **Rosace**. |
| [F07](../References/F07.jpg) | Le contre-jour blanchissait les parois du puits et effaçait les fers. | Les quatorze barreaux ont une section plus généreuse. La source dans le puits est plus faible et plus froide. Le jour reste simulé sous le sol de l'abside. |
| [F08](../References/F08.jpg) | La chaux traversait par endroits les blocs des fûts courbes, sous forme de traits verticaux. L'éclairage vers les bancs tirait vers l'orange. | Recul de 5 mm des cylindres de mortier des 22 supports, avec conservation de la pierre extérieure. Joints de chaux plus clairs et éclairage plus froid du côté des bancs. L'ambiance reste plus lumineuse que sur cette photo très sombre. |
| [F09](../References/F09.jpg) | Le manteau paraissait orange, la bordure était absente et le globe sombre. | Or pâli, deux galons de relief à cabochons bleus, lapis éclairci et source de reflet élargie. Les visages, les broderies et le socle restent stylisés. |

## Reproduire les contrôles

Le [module de correction](fondations.py) traite les objets de la collection des fondations en place. Aucun fichier image supplémentaire n'est requis. Les auteurs et licences sont indiqués dans la [notice](../References/NOTICE-photos.md) et le [registre des vues complémentaires](../References/photos/manifest.csv).

Pour comparer les épreuves dans le composant autonome, restaurer la maquette Blender 1.0 à côté du code et exécuter à la racine du dépôt avec Blender 4.5 LTS.

```sh
blender -b --disable-autoexec --python-exit-code 1 -P Traverse/Revision/verifier_fondations.py
blender -b --disable-autoexec --python-exit-code 1 -P Traverse/Revision/rendre_fondations.py -- epreuves-fondations 480 8
```

Le [contrôle de sol](verifier_fondations.py) compare les deux états de Profondeurs sur les 171 755 cellules de la grille à pas de 6,4 cm. Sur 170 810 cellules où le composant contient un sol, le plus grand changement vertical mesuré est de 7,59 mm. Les 945 autres cellules se situent au raccord supérieur avec le réfectoire, absent du composant autonome dans les deux états. Aucun nouvel obstacle vertical n'apparaît entre 5,5 cm et 1,90 m au-dessus du sol prévu. Ce test porte sur les maillages bruts et les centres des cellules.

Les [épreuves](rendre_fondations.py) utilisent Cycles sur processeur avec AgX et débruitage. Le fichier d'origine reste intact. La scène temporaire neutralise les marqueurs de caméras. Chaque paire conserve la même focale, la même pose, le même format et la même exposition. Le composant isolé n'inclut ni les volumes extérieurs ni les appoints lumineux ajoutés au montage final. Les teintes peuvent donc varier entre les deux scènes.

Les [plans et coupes de référence](../Documentation/Fondations.md) guident les implantations. Les positions des piles, les sept travées de la salle, le sol des Hôtes à 69,36 m et celui de la crypte à 71,80 m sont conservés. Les angles des photos sans relevé intérieur ont été rapprochés visuellement. Ils ne permettent pas de déduire une précision métrique sur le monument.

Pour vérifier en plus la sauvegarde du composant, ajouter `-- chemin/vers/Profondeurs.blend` à la commande de contrôle en désignant le fichier corrigé. À la réouverture, les 20 maillages ont les mêmes empreintes que le résultat en mémoire pour les sommets, les indices de faces, les affectations de matières et l'attribut de patine. Six maillages diffèrent de la version 1.0. Les neuf caméras d'origine conservent leur pose, leur focale et leur décalage vertical.
