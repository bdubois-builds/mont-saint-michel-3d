# Contrôle des hauteurs et reprise des bras du transept

L’assemblage de départ intègre les reprises de la croisée, de la tourelle et du bourg. Les premiers échos du relevé aérien révèlent **deux hauteurs de comble par bras**. Le toit continu de chaque bras était trop bas près de la tour et trop haut près du pignon terminal. Les écarts médians absolus sur les quatre zones atteignaient 1,49 à 2,18 m. Après reconstruction, ils vont de 3,0 à 6,2 cm sur les mêmes 2 847 retours. Les deux séries de mesures ont été calculées directement sur les maillages évalués des fichiers `Traverse.blend` produits par [assembler.py](assembler.py) puis [corriger.py](corriger.py).

## Mesurer les versants

Dans le [repère du beffroi](../Construction/bras_transept.py), l’axe `u` va vers le chevet et l’axe `v` vers le bras nord. [releves.py](releves.py) ajuste deux plans par comble en limitant l’influence des points atypiques par une perte robuste `soft_l1` de seuil 8 cm. [toitures.py](toitures.py) retient l’axe et l’altitude au milieu de chaque zone, arrondis et constants sur sa longueur. Les pentes sont les dénivelés par mètre horizontal. Les faîtages indiqués sont ceux de l’ardoise avant la couverture de zinc.

| Comble | Intervalle v (m) | Axe u (m) | Faîtage NGF (m) | Pente ouest / est | Échos | Avant, médiane / P90 (m) | Après, médiane / P90 (m) |
|---|---|---:|---:|---|---:|---|---|
| Nord, près de la tour | 6,20 à 8,55 | −0,49 | 101,83 | 0,918 / 0,905 | 239 | 1,491 / 2,197 | 0,030 / 0,095 |
| Nord, vers le cloître | 10,00 à 17,70 | −1,06 | 98,84 | 1,065 / 1,032 | 1 227 | 2,176 / 3,502 | 0,058 / 0,151 |
| Sud, près de la tour | −9,00 à −6,30 | 0,37 | 102,64 | 1,025 / 1,077 | 210 | 1,921 / 2,672 | 0,062 / 0,184 |
| Sud, vers le logis | −19,10 à −10,40 | 0,415 | 98,71 | 1,045 / 1,044 | 1 171 | 1,948 / 2,678 | 0,043 / 0,109 |

À chaque premier retour de hauteur supérieure à 89 m situé à moins de 3,60 m de l’axe `u = 0`, un rayon vertical descend sur les triangles du transept. Tous rencontrent le maillage dans ces quatre intervalles. Le P90 est l’écart absolu que 90 % des mesures ne dépassent pas. Ces observations ont aussi servi à l’ajustement. La mesure décrit la concordance au relevé sur les pans centraux. Les rives, pignons, ressauts et occultations sont hors de cet échantillon.

## Raccords vérifiés

- Les profils changent à 9,45 m au nord et 10 m au sud. Chaque ressaut reçoit un pignon de raccord, des solins et des chéneaux. La balustrade au sud de la tourelle descend de 3,20 m, conformément aux [vues 064](../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_064.jpg) et [065](../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_065.jpg) et au [contrôle de la tourelle](../References/photos/benchmark/pilote-tourelle/README.md). Le jour sombre du pignon nord reprend la [vue 033](../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_033.jpg). Sa profondeur et les détails de lucarne restent interprétés.
- Les parties hautes du scan et des voûtes qui traversaient les pans ont été rabattues localement, avec un retrait maximal de 4,20 m sur des sommets du bras nord. Le pied du pignon nord culmine à 96,30 m au-dessus des oculi. Sur le dernier mètre, l’épaisseur de la zone de transition passe de 65 à 31 cm. Sur l’extrait testé, les 3 520 sommets des vitraux et montures conservent leurs coordonnées. Le test Blender d’intersection de triangles ne trouve aucun croisement de ces vitraux et montures avec le nouvel objet du transept.
- Le nouvel objet compte 10 189 faces. La projection UV suit la pente et l’échelle métrique des matériaux. Le contrôle ne trouve ni face d’aire nulle ni UV aplati. Les pièces se recouvrent aux solins et aux raccords de maçonnerie. Ces tests ne certifient pas l’étanchéité topologique du bâtiment entier.
- Sur les images de départ `Tourelle` et `Croisee` de 448 pixels de haut, aucun des 500 et 974 rayons atteignant les fonds sombres des grandes baies dans l’extrait de la tour n’est masqué par les scans « Abbatiale » et « Flèche et clocher ». Deux des 64 rayons vers les baies basses de `Tourelle` rencontrent le scan en bordure de toit. Ces résultats ne justifient pas une découpe supplémentaire du clocher.

## Autres secteurs de la scène assemblée

Les écarts verticaux comparent la première intersection sur le composant testé à l’altitude IGN. Aucune valeur n’est écartée en fonction de l’erreur. Pour les murs et la statue, la distance 3D au triangle le plus proche évite de comparer le pied d’une paroi à son sommet.

| Secteur | Échos | Médiane absolue (m) | P90 absolu (m) | Portée |
|---|---:|---:|---:|---|
| Nef romane | 4 008 | 0,042 | 0,411 | Deux versants, faîtage inclus, hors extrémités |
| Cône de la tourelle | 217 | 0,226 | 0,415 | Rayon inférieur à 1,95 m et altitude supérieure à 97 m |
| Archange | 65 | 0,240 | 0,487 | Distance 3D au-dessus de 155 m |
| Parvis occidental | 1 742 | 0,031 | 0,071 | Zone centrale de la terrasse |
| Terrasse du Saut-Gaultier | 976 | 0,030 | 0,083 | Emprise praticable |
| Grand Degré | 2 572 | 0,087 | 4,244 | Tous les premiers retours dans l’emprise praticable |
| Ardoises du bourg | 106 675 | 0,068 | 3,042 | Classe bâtiment, 77 objets numérotés |
| Saint-Pierre | 6 040 | 0,288 | 2,391 | Toits de la nef, du clocher et du chœur |
| Courtines et mâchicoulis | 4 615 | 0,136 | 0,543 | Distance 3D, classes sol et bâti en projection sur l’objet |
| Corps de la tour Gabriel, avant | 2 858 | 0,102 | 0,933 | Même test sur le secteur ouest, X < −100 m et Y < −25 m |
| Corps de la tour Gabriel, après | 3 134 | 0,105 | 0,870 | L’emprise du nouveau mur intercepte des échos différents |

Le sommet de l’archange atteint 158,724 m contre un dernier point mesuré à 158,46 m. L’épi de la tourelle monte à 103,62 m contre 103,58 m. Le point le plus haut détecté par le laser peut manquer la pointe réelle. Le cône présente un biais médian de +0,22 m. Les distances sur les remparts couvrent seulement la partie visible du ciel qui se projette sur les deux composants testés. Les toitures en recouvrement, les cheminées et la classification automatique limitent l’interprétation des écarts du bourg et de Saint-Pierre. Voir aussi la [mesure de la nef](nef.md).

**Grand Degré.** Le P90 élevé appelle une vérification du sol. Sur 2 572 premiers retours, 360 sont distants de plus d’un mètre des marches. Le rayon peut toucher un autre ouvrage en surplomb. Pour les mêmes positions, le P90 entre le maillage et le plan de circulation [degre_nav.py](../Construction/degre_nav.py) vaut 4 mm, comme sur la terrasse. Le contrôle historique [controle_degre.py](../Construction/controle_degre.py) inclut les retours multiples entre 63,1 et 80,6 m puis écarte les points distants de plus de 1 m du sol théorique. Il conserve 2 513 échos sur 2 907 pour le Grand Degré (médiane 0,070 m, P90 0,218 m) et les 1 126 échos du Saut-Gaultier (0,030 m et 0,090 m). [altitudes.py](../Construction/altitudes.py) donne les médianes de 80,02 m au parvis, 80,08 m devant la porte et 78,81 m dans le jardin du cloître.

**Tour Gabriel.** La médiane générale masque un problème local du côté du sentier. Sur l’assemblage de départ, un rayon à 279° issu de la [caméra au pied de la tour](../Construction/Rue/zones/ouest/vues-ouest.json) touche la maçonnerie simplifiée à X = −103,77 m, avant le parement détaillé à −106,61 m. Dans deux cellules de 50 × 54 cm centrées à −103,69 m et −104,18 m, les trois échos disponibles se situent autour de 13,5 m NGF. À −106,15 m, la médiane des neuf échos atteint 19,44 m. À 270°, le même recul se retrouve jusqu’à −107,78 m. À 290° et 300°, le bâti avance au contraire jusqu’à −103,33 m et −101,91 m, avec des médianes à 19,68 et 21,98 m. Le défaut de superposition concerne donc une partie de l’approche est.

[gabriel.py](gabriel.py) recule localement la maçonnerie jusqu’à 3,64 m et conserve le retour nord. Dans le fichier final, le rayon à 279° rencontre le premier parement à X = −105,54 m. Le parement détaillé reste en retrait d’environ un mètre à cet endroit. Pour comparer des points identiques, la fenêtre de contrôle du parapet couvre −110 < X < −100, −54 < Y < −50,5 et 19,2 < Z < 19,55 m. Les 91 premiers retours classés sol, bâtiment ou divers bâtis passent d’une distance 3D médiane de **0,715 à 0,114 m** au maillage principal. Le P90 passe de 1,305 à 0,342 m. Ce contrôle spécifique ne mesure pas les assises basses ni l’ensemble du chemin.

## Source et reproduction

© IGN, LiDAR HD, dalle 0367-6847, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). La dalle contient 14 791 744 échos. Les coordonnées locales en mètres sont X = E − 367 760 et Y = N − 6 846 810 en Lambert-93, Z en NGF-IGN69. Le fichier intermédiaire contient 1 122 003 premiers retours à plus de 6 m dans le carré de 380 m centré sur l’origine.

Les empreintes SHA-256 de l’[archive de référence](https://github.com/bdubois-builds/mont-saint-michel-3d/releases/download/v1.0.0/Sources-geographiques.zip) et des fichiers extraits ont été vérifiées.

| Fichier | SHA-256 |
|---|---|
| Sources-geographiques.zip | `750225760aca589173af866d4d1644a62d5fd78152aad58e6f196f358213c6b0` |
| LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz | `c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b` |

Depuis la racine du dépôt, avec l’archive extraite à côté, utiliser Python avec NumPy, laspy et lazrs. SciPy sert à reproduire l’ajustement. Blender 4.5 LTS charge uniquement les composants contrôlés, sans enregistrer la scène. Pour comparer les versions, relancer la dernière commande en donnant successivement les deux fichiers assemblés.

```sh
dalle=../Sources-geographiques/sources/lidar/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz
python Traverse/Construction/altitudes.py "$dalle"
python Traverse/Construction/controle_degre.py "$dalle"
python Traverse/Revision/releves.py --points "$dalle" /tmp/premiers.npy
python Traverse/Revision/releves.py --ajuster /tmp/premiers.npy
blender -b -t 1 --python-exit-code 1 -P Traverse/Revision/releves.py -- Traverse/Traverse.blend /tmp/premiers.npy
```
