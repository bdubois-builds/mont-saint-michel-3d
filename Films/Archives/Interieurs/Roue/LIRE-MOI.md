# La salle de la Roue

Étape 10 de l’abbaye du Mont-Saint-Michel · La Traversée

## Découvrir la salle

- **Galerie.html** regroupe les douze vues, cinq photos de référence et les six images de cadrage. Le fichier est autonome et se lit hors ligne.
- **Carnet-de-la-Roue.pdf** présente le plan, une coupe de la roue, cinq rapprochements photographiques et le parcours de caméra.
- **Salle-de-la-Roue.blend** s’ouvre dans Blender 4.5 LTS, avec les maillages et les matériaux intégrés. Aucune extension ni bibliothèque d’images n’est requise. Le mode solide simplifie les matières et la lumière. Le rendu de référence est celui de Cycles.
- **Inventaire-3D.xlsx** situe la salle dans le circuit. Sur les douze salles fermées retenues dans le classeur, cinq font partie de la visite V21 et trois disposent maintenant de leur propre module. Il reste à construire la crypte Saint-Martin, la chapelle Saint-Étienne, l’aumônerie et le cellier. L’escalier nord-sud est compté à part.

### Les deux scènes Blender

**La salle de la Roue** s’ouvre sur la vue 01. F12 calcule la vue active. Les douze caméras fixes sont regroupées dans « 09 • Prises de vue ». Sélectionner une caméra et utiliser Ctrl + 0 du pavé numérique pour changer de point de vue. La scène est réglée sur 2 400 × 1 500, avec 256 échantillons maximum. Les vues 11 et 12 se recadrent au format vertical 5 × 7, par exemple 1 500 × 2 100.

**Roue • Parcours 15 s** se choisit dans le menu Scène. Trois marqueurs de caméra commandent la lecture sur 360 images à 24 i/s. Les plans sont réglés en 2 560 × 1 072 avec un maximum de 96 échantillons, flou de mouvement et sortie PNG 16 bits vers le dossier Photogrammes. Les deux scènes partagent la géométrie. Pour modifier toutes les pièces du treuil ensemble, conserver leur alignement sur le repère « Roue • axe du poulain ».

| Temps | Images | Mouvement |
|---|---|---|
| 0–6 s | 1–144 | Le long de la fosse, approche du tambour |
| 6–10 s | 145–240 | Trois torons, détail du câble avec mise au point suivie |
| 10–15 s | 241–360 | Au revers du treuil, déplacement derrière la grille |

Le dossier **Rendus** contient les vues Cycles débruitées. Les vues 01, 02 et 10 ont été calculées en 1 280 × 800 avec 15 échantillons. Les vues 11 et 12 sont en 800 × 1 120 avec 12 échantillons. Les sept autres vues sont en 896 × 560 avec 10 échantillons. **Cadrages** contient les deux extrémités de chaque mouvement en 640 × 268 avec 6 échantillons. La vidéo complète et le son restent à produire. Le treuil est présenté à l’arrêt.

## Géométrie et limites

La référence de plan est la figure 16 d’Édouard Corroyer, [Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877](https://archive.org/details/descriptiondelab00corr). Le repère C″ correspond aux soubassements du Saut-Gaultier, au départ du plan incliné. Le nord est à gauche dans l’extrait fourni. Les pages 196 et 197 retracent l’évolution des installations. Les photographies 040 à 047 du fonds du projet montrent les deux faces du treuil, le câble, le traîneau et la galerie. **References.csv** donne les auteurs, titres, sources et licences.

Les trois berceaux sont ici parallèles. Les piles et les dimensions des percements adaptent la trame du plan au décor du film. Les cotes ont été estimées d’après ce plan et les photos. La portée, le profil de chaque voûte, les assemblages, l’usure, la profondeur de la fosse et la position exacte des seuils restent des hypothèses de restitution.

| Élément | Paramètres du modèle |
|---|---|
| Travée du treuil | 10,60 m de longueur, 3,24 m de largeur courante, sommet du berceau à 5,54 m |
| Tambour | 6 m de diamètre nominal et 1,34 m de largeur, axe à 2,03 m du sol |
| Charpente | 120 planches, 60 tasseaux intérieurs, deux flancs de 16 rayons alternés |
| Bobine | Neuf tours de corde, trois torons en volume, renvoi au seuil |
| Fosse | Fond à environ 1,40 m sous le dallage, retour sous le bâti |
| Traîneau | Quatre galets, deux longerons et deux chaînes de suspension |

Le fil du bois suit les pièces. La pierre, les joints, le métal et les taches sont procéduraux. L’éclairage sépare le jour du poulain des sources chaudes de visite. Les ouvertures restent libres, le ciel est procédural. L’ambiance des clichés varie selon l’heure et l’exposition. Les visiteurs et la signalétique ne sont pas représentés. Le modèle s’arrête aux galeries et au départ du plan incliné. La corde ne descend pas sur toute la rampe.

## Implantation dans le Mont

**Implantation.blend** sert à vérifier les volumes. Le fichier de la salle autonome suffit pour le rendu. Pour rouvrir l’implantation ailleurs, conserver cette organisation. Les trois dernières bibliothèques font partie des livraisons précédentes et restent extérieures à cette archive.

    Roue/Implantation.blend
    Roue/Salle-de-la-Roue.blend
    Promenoir/Promenoir-des-moines.blend
    Chevaliers/Mont-et-Chevaliers.blend
    Tournage/Traverse-Tournage.blend

Le repère est situé à (−18,80 m, −31,20 m, 69,91 m), avec une rotation de 1,68° dans le décor. Son axe Y suit la rampe. Un modificateur réversible masque 1 863 faces du fond de baie et de la crête du glacis sur une copie liée du décor. Les prolongements de la voie rejoignent les huit sommets d’extrémité des rails du film et remontent les 50,7 cm jusqu’au seuil. Leur profil est interprété. L’éclairage et les ouvertures peuvent différer dans cet assemblage. Les fichiers du film et des autres salles sont conservés. La visite guidée de V21 et ses grilles de navigation sont inchangées.

**Controle.txt** consigne les tests du fichier autonome après réouverture. Le contrôle géométrique porte sur 2 160 points de l’enveloppe du tambour, 21 600 directions depuis douze positions et les 360 positions de caméra. **Controle-implantation.txt** décrit la lecture des bibliothèques et la jonction des deux rails. Ces mesures concernent la maquette. Elles ne constituent ni un relevé du monument ni une simulation mécanique.

## Reproduire les vues

Exécuter depuis le dossier Roue avec Blender 4.5 LTS. Travailler sur une copie pour préserver les modifications manuelles. Les deux dernières commandes nécessitent aussi le fichier Promenoir/Implantation.blend pour la reconstruction du raccord.

    blender -b --factory-startup --python-exit-code 1 -P Atelier/roue.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/controle.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 1280 15 Rendus 1 10 2
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 800 12 Rendus 11 12
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 896 10 Rendus 4 7 5 8 9 6 3
    blender -b --factory-startup --python-exit-code 1 -P Atelier/moments.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/implantation.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/implantation.py -- --controle

Pour refaire le carnet, l’inventaire et la galerie, les scripts Python utilisent aussi les photographies du dossier Mont-Saint-Michel/Traverse/References/par-zone, le classeur du Promenoir, OpenPyXL, ReportLab, Noto Sans et Noto Serif.

## Crédits

Projet Mont-Saint-Michel 3D, bdubois-builds · La Traversée. Nouvelle géométrie, adaptation des matériaux, mise en lumière et prises de vue de la salle de la Roue. Modèle et rendus originaux sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), scripts sous GPL-3.0-or-later. Les conditions du décor de tournage figurent dans **Credits-modele.md** et **Licences-modele.md**. Les photos, reproduites à partir des aperçus du projet, gardent leurs licences respectives. Leurs crédits sont indiqués sous les images et dans **References.csv**. Extrait de plan d’Édouard Corroyer, 1877, domaine public.
