# Le Mont-Saint-Michel · La nef vue du cloître

### V53 · Le croisillon nord

[Voir le survol de six secondes](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Drone-V53.mp4) · [Feuilleter le carnet de 16 pages](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Mont-V53.pdf) · [Ouvrir la vue du raccord](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Images/Grand-Jonction.jpg)

[![La nef et le bras nord au cours du survol](Images/Survol.jpg)](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Drone-V53.mp4)

La caméra longe les quatre fenêtres hautes, remonte vers les lucarnes puis redescend sur la petite baie de la coursière. Vers la troisième seconde, observer le retour du mur contre les ardoises. Cette prise courte utilise 144 images Cycles à 24 images par seconde. Les deux vues fixes du [bras nord](Images/Grand-Bras.jpg) et de la [jonction](Images/Grand-Jonction.jpg) permettent de regarder les matériaux à plus grande échelle.

## Visiter la restitution

- [Télécharger l’atelier](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Mont-V53-Atelier.zip), décompresser l’archive puis ouvrir **V53/Comparer.html** en local. Les treize cadrages avant et après gardent la même lumière et la même caméra. Le film, les planches, le carnet, les mesures, les sources de construction et les crédits sont inclus. Les fichiers Blender se téléchargent séparément.
- [Ouvrir le secteur seul dans Blender 4.5](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/croisillon-v53/Films/Archives/V53/Croisillon-V53.blend). Les images sont embarquées. Utiliser la lecture de la chronologie pour suivre la visite. Deux parcours de quinze secondes et seize points de vue permettent de revoir la nef et la galerie. La commande `python3 recuperer_extrait.py` télécharge et vérifie également cet extrait depuis l’atelier.
- Pour retrouver tout le Mont, exécuter `python3 telecharger.py` dans le dossier V53 avec Python 3.9 ou plus récent. Prévoir 2 Go disponibles. Conserver ensemble **Croisillon/Scenes/Mont-V53.blend** et la bibliothèque **Tournage/Traverse-Tournage.blend**. La scène complète conserve la flèche V52 et les 2 304 positions du trajet général.

## Ouvrages et limites

L’[axonométrie du secteur](Images/Axo-Nord.jpg) et son [revers](Images/Axo-Revers.jpg) isolent les pièces construites. La nouvelle collection comprend les assises et les claveaux, les appuis, les contreforts et leurs glacis, le pignon, les versants en ardoise, les solins et les cinq lucarnes. Les verrières hautes d’origine sont dégagées et la petite baie reçoit une menuiserie en retrait. La répartition fine des pierres, le dessin du vitrage de la coursière et les ferrures restent des interprétations. L’état antérieur est accessible en désactivant ensemble la collection et les deux masques décrits dans la [notice technique](Atelier/NOTICE.md).

| Contrôle local | V52 | V53 |
| --- | ---: | ---: |
| Rayons atteignant les vitres ou leurs fers | 178 sur 268 | 268 sur 268 |
| Distance médiane au maillage | 2,96 cm | 2,21 cm |
| Seuil sous lequel se trouvent 90 % des points | 21,28 cm | 12,84 cm |
| Écarts supérieurs à 50 cm | 249 | 51 |

Les [mesures](Mesures/comparaison.json) portent sur les mêmes 4 998 retours IGN dans quatre emprises. Le nuage a servi à régler les ouvrages. Ces distances au triangle le plus proche ne mesurent donc ni une précision absolue, ni une erreur verticale. Sur les 223 points du mur de la coursière, la médiane augmente de 3,19 à 4,43 cm.

Le [détail des 51 écarts](Mesures/residus.csv) recense 44 points sur le bras et 7 en partie haute. Cinquante proviennent de la bande 21. Dans l’échantillon retenu, 48 ont un voisin à moins de 45 cm en plan dans l’autre bande, seulement trois à moins de 20 cm dans l’espace. Ces trois points se concentrent à l’angle du pignon près de x = 4,05 m et y = 17,6 à 18 m. Pour la suite, examiner en premier cet angle en coupe dans les deux passages. Au droit des murs, deux voisins en plan peuvent correspondre à des faces distinctes.

## Références et réutilisation

[Photographies et projections documentaires](Droits/Croisillon.md) · [Relevé aérien](Droits/IGN.md) · [Droits du projet](DROITS.md) · [Empreintes des pièces de l’atelier](SHA256SUMS)

Relevé © IGN, LiDAR HD, mission 25LHDEE, dalle 0367-6847, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Projections DC d’après le modèle du Centre des monuments nationaux et de Drones-Center, 2022, sous licence CC BY. Voir les notices pour les attributions complètes et les transformations effectuées.
