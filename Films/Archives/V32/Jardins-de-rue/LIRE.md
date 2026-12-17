# Jardins de rue · Mont-Saint-Michel

La V32 complète les abords de la montée depuis la Grande Rue jusqu’aux jardins de la Croix de Jérusalem. L’église Saint-Pierre et les maisons restent celles de la maquette précédente.

## Regarder

- Ouvrir [Visite.html](Visite.html) dans un navigateur. Le fichier fonctionne hors ligne. Glisser sur une image pour comparer l’état initial à la reprise, puis agrandir chaque photo de référence. Les liens des auteurs et des licences ouvrent les sources en ligne.
- Le [carnet](Carnet-Jardins.pdf) présente les douze cadrages, les crédits et les contrôles. Les deux [tirages Cycles](Rendus/Tirages) à 1 440 × 810 px détaillent le chaperon du mur et les massifs au coude des escaliers.
- Le [plan au 1:300](Plan-Jardins.pdf) s’imprime en A3 à 100 %. Le [DXF](Etudes/Jardins.dxf) contient les polylignes de couronnement, les contacts au sol, le vol et les caméras en XYZ, en mètres dans le repère du film.

## Ouvrir dans Blender 4.5 LTS

| Fichier | Contenu |
| --- | --- |
| [Plantations.blend](Scenes/Plantations.blend) | Les 22 maillages et leurs matériaux dans une collection réutilisable. Pour les placer dans une copie du décor V30 ou V31, choisir Fichier → Ajouter → Plantations.blend → Collection → V32 • Jardins de rue et Croix de Jérusalem. Garder les coordonnées d’origine. |
| Jardins.blend | Secteur autonome issu de Grande-Rue.blend V30 avec les ajouts V32. Textures embarquées, vol de montée V29 préservé, 216 images à 24 i/s. Les boutiques situées en aval relèvent de l’autre secteur. |
| Mont-V32.blend | Maître dérivé de Mont-V31.blend. Les deux parcours de 216 et 960 images sont conservés. La caméra globale V27 et les 2 304 images du film restent actives. La bibliothèque doit se trouver dans Tournage/Traverse-Tournage.blend, à côté du dossier Jardins-de-rue. |

Le ZIP de l’atelier contient la collection, les études, les images et les scripts. Les deux grandes scènes se récupèrent avec le [téléchargeur de la V32](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V32/telecharger.py). Lancer `python3 telecharger.py tout` depuis le dossier contenant Jardins-de-rue. Le script vérifie les empreintes avant de créer les fichiers.

Les deux grandes scènes intègrent déjà les plantations. Masquer la collection V32 pour revenir au décor précédent. Les douze caméras fixes sont dans la collection 32, masquée dans la vue de travail. Les cadrages du carnet utilisent le secteur autonome, l’image 39, le format 16:9 et l’exposition inscrite dans la propriété EV de chaque caméra. Les paramètres du film restent distincts.

## Interprétation et vérifications

Les positions ont été ajustées au maillage des trois murs, des pentes et du pré. Les 4 967 lignes du [registre de contacts](Etudes/Racines.csv) décrivent des points d’appui avant enfoncement des racines. Les écarts mesurés concernent la maquette, sans présumer de la précision sur site. Le nombre de végétaux et leur floraison sont des choix visuels. Les détails du calvaire sont simplifiés pour les vues d’ensemble.

Les [contrôles du maître](Etudes/Controle-Mont-V32.json) et du [secteur autonome](Etudes/Controle-Jardins.json) comparent les positions et rotations enregistrées et recherchent des intersections des segments de caméra avec les nouveaux maillages. La distance de chaque pose est plafonnée à 5 m. Ce contrôle du centre optique ne garantit ni le dégagement de tout le champ ni l’absence de défaut dans chaque image du film.

Consulter les [crédits photographiques](Etudes/Reperes.csv), les [droits](DROITS.md), les [notices](Droits) et la [procédure de reconstruction](Atelier/REPRODUIRE.md). Les photos sont des repères de comparaison. Elles ne servent pas de textures au modèle.
