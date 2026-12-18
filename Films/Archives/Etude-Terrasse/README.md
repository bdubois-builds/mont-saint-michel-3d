# La terrasse du chevet

**Étude comparative sur un extrait de la V39.** La proposition concerne la couverture des chapelles et du déambulatoire de l’abbatiale et les trois panneaux entre les petits pinacles R05 et R08. La terrasse ouest, les jardins, les autres pièces et le film sont inchangés.

[Lire le carnet de quatre pages](Terrasse-du-chevet.pdf) · [Télécharger la scène Blender autonome](Modele/Terrasse-Chevet.blend) · [Consulter le relevé](Mesures/Niveaux.json)

## Comparer les deux états

Ouvrir `Modele/Terrasse-Chevet.blend` avec Blender 4.5 LTS. Le sélecteur de scène en haut à droite donne accès aux quatre vues. Le fichier contient les géométries du chevet, six images intégrées, les caméras et la lumière. Il ne dépend d’aucun autre fichier Blender. Utiliser F12 pour recalculer une vue.

| Point de vue | Étude | V39 |
| --- | --- | --- |
| Entre les arcs, vers la baie | [1 · Branches et redents](Images/Galerie-Etude.jpg) | [2 · Motifs en X](Images/Galerie-V39.jpg) |
| Plongée au pied des arcs | [3 · Couverture minérale](Images/Terrasse-Etude.jpg) | [4 · Zinc](Images/Terrasse-V39.jpg) |

Les deux comparaisons ont été calculées dans Cycles sur processeur, en 1 600 × 1 280 et 1 600 × 900, avec 12 échantillons par pixel et débruitage OpenImageDenoise. Les scènes enregistrées proposent 24 échantillons pour un nouveau rendu. Chaque paire garde la même caméra, le ciel de la V39, les deux sources solaires et le profil AgX à +0,20. Les JPEG sont issus du rendu direct. L’extrait de 107 objets de départ exclut le reste du Mont. L’environnement lointain et les réflexions induites par les bâtiments voisins peuvent donc différer du film.

## Interprétation et limites

- La V39 proposait du zinc à joints debout. [Paul Gout, tome II, page imprimée 658](https://archive.org/details/lemontsaintmiche02gout/page/658/mode/1up) décrit la réfection en ciment de ces terrasses. Il distingue l’ancienne couverture en plomb et les travaux de son époque. Le renvoi à la p. 698 dans les extraits de travail est à rectifier. Les vues de [Guibert](https://pop.culture.gouv.fr/notice/memoire/APTCF18109A) et de [Noël Le Boyer](https://pop.culture.gouv.fr/notice/memoire/AP43LE00243) montrent un aspect continu. Les photographies POP sont consultables aux liens indiqués. Aucun original POP n’est incorporé.
- La surface de l’essai reprend les 342,10 m² projetés de la V39, sa pente de 0,36 % et ses dix appuis. La patine et les congés de mortier sont proposés. Une vue récente et rapprochée du sol au pied d’un contrefort et du bord de la terrasse permettrait de préciser la finition et l’évacuation de l’eau actuelles.
- Les deux [vues de Guibert](https://pop.culture.gouv.fr/notice/memoire/APTCF18109B) constituent une même série. Les ouvertures guident le dessin des six motifs des trois panneaux axiaux. Les profils en profondeur sont interprétés. La caméra s’inspire de la vue depuis la terrasse, sans prétention de recalage photogrammétrique. Les 63 autres motifs et les quarante pinacles de la V39 sont conservés. Les nouvelles vues en couleur de la [PR 29](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/29) servent au repérage des lichens sur les crochets et des joints au pied des arcs. Les teintes des pinacles restent inchangées.

## Contrôle des hauteurs

Le [relevé antérieur](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/d77c53d043230d47081f20319b0ea671098ce8a6/Traverse/Revision/Abbaye360/arcs_boutants.md) situe la dalle à 90,57 m. La [note des pinacles](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/d99c490b429821cf0342a816ca2bac8f0517cf5d/Traverse/References/par-zone/abbaye/exterieur/chevet-arcs-boutants/pinacles/PINACLES.md) mentionne quelques échos à 96,04–96,14 m. Le contrôle utilise directement la dalle IGN et deux sélections distinctes.

1. Sur la couverture en retrait de 40 cm par rapport aux limites et aux appuis, la médiane de 2 292 premiers retours entre 88 et 98 m est de 90,59 m. Dans cette emprise, 1 348 sont entre 90,54 et 90,64 m et 10 entre 96,04 et 96,14 m. La pente et la rugosité ne sont pas déterminées par ce test.
2. Le rectangle est, plus large, s’étend de 367 782 à 367 796 m E et de 6 846 800 à 6 846 828 m N en Lambert-93. Parmi les 29 premiers retours à 96,04–96,14 m, la surface du chevet la plus proche en 3D est un pinacle pour 18 points, un arc-boutant pour 9 points et une autre maçonnerie pour 2 points. Le [tableau](Mesures/Retours-est.csv) donne les coordonnées et les distances. Ces proximités soutiennent le calage actuel sans identifier avec certitude la cible de chaque impulsion. Le LiDAR ne renseigne pas la composition de l’étanchéité.

## Reproduire les contrôles

Les scripts fonctionnent sous Python 3.11 avec bpy 4.5.17. Exécuter les commandes dans une copie de travail de ce dossier. Le script de comparaison charge une sélection du master V39, vérifie son empreinte et construit l’étude en mémoire. Choisir un dossier de sortie neuf pour éviter de remplacer les JPEG. Le mode `Modele` refuse de remplacer une scène déjà enregistrée. Le code du tailleur de pierre de la V39 est repris à l’identique dans `Atelier/balustrade_v39.py`.

```sh
python3 Atelier/verifier.py
python3 Atelier/comparer.py ../Choeur/Scenes/Mont-V39.blend 1600 12 Terrasse Galerie
python3 Atelier/altitudes.py /chemin/vers/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz
python3 Atelier/carnet.py /chemin/vers/chevet-arcs-boutants/commons/pinacles
```

Ajouter `Modele` à la commande de comparaison pour reconstruire la scène autonome si elle est absente. La reconstruction exige la [V39 et sa bibliothèque](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d77c53d043230d47081f20319b0ea671098ce8a6/Films/Archives/V39/Choeur). Le contrôle des altitudes utilise aussi NumPy, Shapely 2.1, laspy 2.7 et lazrs. Le carnet utilise ReportLab, Open Sans, Liberation Serif et les JPEG `cc4_01e5f7f15d.jpg` et `cc4_7eac66a689.jpg` du [dossier de référence](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d99c490b429821cf0342a816ca2bac8f0517cf5d/Traverse/References/par-zone/abbaye/exterieur/chevet-arcs-boutants/commons/pinacles).

## Crédits

Mont-Saint-Michel — La Traversée, extrait modifié du chevet de la V39. Voir [conditions](DROITS.md), [crédits](Droits/Credits-modele.md), [licences](Droits/Licences-modele.md) et [GPL](Droits/GPL-3.0.txt). Les ressources de tiers conservent leurs licences.

Photographies en page 3 du carnet, Francesco Bandarin, 6 mai 2005, [Mont-Saint-Michel and its Bay-108190](https://commons.wikimedia.org/wiki/File:Mont-Saint-Michel_and_its_Bay-108190.jpg) et [108200](https://commons.wikimedia.org/wiki/File:Mont-Saint-Michel_and_its_Bay-108200.jpg), [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/deed.fr). Photographies intégrales, sans retouche.

© IGN, LiDAR HD, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026. [Dalle 0367–6847](https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz), [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
