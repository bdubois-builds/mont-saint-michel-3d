# Relief et sommet du Mont-Saint-Michel

## Relevé aérien de référence

**© IGN, LiDAR HD, mission 25LHDEE, acquisition du 4 mars 2026, édition du 20 novembre 2026.** Téléchargement le 6 décembre 2026. L’IGN diffuse ce [jeu de données](https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd) sous [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). Conserver le crédit et la date de mise à jour lors de la réutilisation.

La [dalle 0367-6847](https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz) couvre l’îlot entier. Le fichier original COPC LAZ est conservé sans modification. Les trois dalles voisines à l’est et au nord ont été vérifiées puis écartées pour économiser de l’espace. Leurs liens de téléchargement figurent dans le champ `url_npl` du [catalogue local](wfs.json), extrait du [service de métadonnées de la Géoplateforme](https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=IGNF_LIDAR-HD_METADONNEE:metadata&BBOX=48.633,-1.515,48.640,-1.505,urn:ogc:def:crs:EPSG::4326&SRSNAME=EPSG:2154&OUTPUTFORMAT=application/json).

| Paramètre | Valeur |
|---|---|
| Capteur et classification automatique | Leica TerrainMapper 90517, IGN_AUTO_V5 |
| Références spatiales | XY en RGF93 / Lambert-93, EPSG:2154. Altitudes NGF-IGN69 |
| Repère de travail, en mètres | X = E − 367 760, Y = N − 6 846 810, Z = altitude IGN69 |
| Dalle | E de 367 000 à 368 000 m et N de 6 846 000 à 6 847 000 m, bornes hautes exclues |
| Échos décodés sur la dalle entière | 14 791 744, soit 14,79 échos/m² |
| Altitudes extrêmes sur la dalle | 1,39 à 158,46 m |
| SHA-256 du LAZ | `c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b` |

Le catalogue annonce 14 827 102 points. L’en-tête LAZ et la lecture intégrale concordent sur 14 791 744. Les mesures ci-dessous viennent du fichier. Les coordonnées sont enregistrées au centimètre. Ce pas de stockage ne décrit pas l’incertitude de la mesure.

Selon le [descriptif IGN de juillet 2026, § 2.3.1.4](https://data.geopf.fr/annexes/ressources/documentation/DC_LiDAR_HD_1-0.pdf#page=24), les seuils globaux de la racine de l’erreur quadratique moyenne en position absolue sont de 50 cm horizontalement et 10 cm verticalement. Pour les lignes homologues de deux bandes qui se recouvrent, les seuils moyens sont de 25 cm horizontalement et 5 cm verticalement. Des écarts locaux supérieurs sont possibles. Aucune borne d’erreur n’en découle pour chaque mur, ni pour le maillage Blender.

## Échos autour du Mont

Dans le carré de 380 m de côté centré sur l’origine de travail, bornes hautes exclues et toutes classes confondues, la lecture donne **3 096 184 échos** provenant de deux bandes de vol. La moyenne sur l’emprise horizontale, qui inclut la grève, est de **21,44 échos/m²**. Les 2 525 540 premiers retours correspondent à **17,49 premiers retours/m²**. Une impulsion peut produire plusieurs échos.

| Code | Classe IGN | Échos |
|---:|---|---:|
| 1 | Non classé | 133 494 |
| 2 | Sol | 1 485 147 |
| 3 | Végétation basse | 52 191 |
| 4 | Végétation moyenne | 72 916 |
| 5 | Végétation haute | 677 056 |
| 6 | Bâtiment | 347 914 |
| 9 | Eau | 316 701 |
| 67 | Divers bâtis | 10 765 |

Ces densités renseignent surtout sur les surfaces vues du ciel. La classification automatique peut confondre végétation, roche et maçonnerie à forte pente. Dans les ruelles, sous les débords et au pied des remparts, la visibilité reste limitée. Pour contrôler un mur, examiner aussi les points hors classe 6 et vérifier avec des vues obliques ou un relevé terrestre.

