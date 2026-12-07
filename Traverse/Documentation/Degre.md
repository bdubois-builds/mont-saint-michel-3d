# Du Châtelet au parvis

Au sortir de la salle des Gardes, l’escalier s’ouvre à ciel ouvert entre les logis et l’église. On monte sous un pont de pierre, puis sous une galerie de bois. Au sommet, face au portail à deux passages, deux itinéraires sont possibles.

- Tournez à gauche et traversez la salle des maquettes pour sortir sur la terrasse ouest.
- Passez de l’un ou l’autre côté du pilier central pour entrer directement dans le bas-côté sud de la nef.

Sur ce trajet, le modèle s’élève de 53,69 m au Châtelet à 80,08 m sur la terrasse du Saut-Gaultier. La différence est de 26,39 m. Les 156 marches sont celles de la restitution. Leur nombre et leur position exacts dans le monument restent à confirmer. Le trajet tracé du Châtelet au seuil sud de l’église mesure 105 m en plan.

## Ce que montre le relevé aérien

Les retours laser entre les deux façades permettent de suivre la pente de l’escalier extérieur et de repérer les paliers. Ils placent la terrasse du Saut-Gaultier au niveau du seuil occidental et du sol de la nef dans cette version. Ils ne renseignent pas les pièces couvertes.

| Surface du modèle | Points comparés | Écart vertical absolu médian | 90ᵉ centile |
|---|---:|---:|---:|
| Volées et paliers du Grand Degré à ciel ouvert | 2 513 | 7 cm | 21,8 cm |
| Terrasse du Saut-Gaultier | 1 126 | 3 cm | 9 cm |

Pour lire le profil du sol, nous avons retenu les échos compris entre 63,1 et 80,6 m, à distance des parois et au plus à 1 m du sol modélisé. Ce dernier filtre a écarté 394 des 2 907 points du Grand Degré et aucun point sur la terrasse. Le calcul compare les hauteurs aux données ayant guidé la construction. Il ne donne pas la précision absolue de chaque marche.

[© IGN, LiDAR HD, dalle 0367-6847](https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz), mission 25LHDEE, acquisition du 4 mars 2026, édition du 20 novembre 2026. [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). Altitudes NGF-IGN69.

## Les portes et les salles

Le [plan du Centre des monuments nationaux](https://www.abbaye-mont-saint-michel.fr/decouvrir/s-orienter-dans-le-monument) donne le parcours sur les différents étages. La [page 5 du dossier pédagogique du monument](https://www.abbaye-mont-saint-michel.fr/enseignants/mediatheque-espace-enseignant/dossier-echanges-linguistiques#page=5) montre le trumeau et le tympan du portail sud. Elle précise que le passage vers le parvis traverse la salle des maquettes. Le dessin du portail et le choix d’ouvrir les deux parcours s’appuient sur ces indications.

Les [dessins d’Édouard Corroyer](https://upload.wikimedia.org/wikipedia/commons/6/65/Description_de_l%27abbaye_du_Mont_Saint-Michel_et_de_ses_abords_-_pr%C3%A9c%C3%A9d%C3%A9e_d%27une_notice_historique_%28IA_descriptiondelab00corr%29.pdf) donnent les trois plans d’étage (fig. 15 à 17), le pont (fig. 73 bis), la coupe de Belle-Chaise (fig. 75) et les accès (fig. 78 et 79). La cheminée, les ogives et la baie orientale de la salle des Gardes en sont une interprétation. Les altitudes intermédiaires, l’éclairage et le mobilier sont proposés pour la promenade. Les installations de billetterie et de contrôle d’accès ont été omises.

Les vues du [pont de pierre](https://commons.wikimedia.org/wiki/File:Escalier_du_Grand_Degr%C3%A9_-_abbaye_du_Mont-Saint-Michel.jpg), de la [galerie en bois](https://commons.wikimedia.org/wiki/File:Escalier_du_Grand_Degr%C3%A9_%28Abbey_of_Mont_Saint-Michel%29_02.jpg), de la [porte vers la cour](https://commons.wikimedia.org/wiki/File:Le_Mont-Saint-Michel_Abbaye_de_Mont-Saint-Michel_Treppenaufgang_2.jpg) et du [granit au pied du transept](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Grand_Degree_-_rocher_cupule_%2801%29.jpg) ont servi à restituer les reliefs des façades. Les petits Monts sous verre sont des créations inspirées de la [disposition des vitrines](https://travelwithbender.com/files/8417/2420/5678/mont-saint-michel-4219.jpg). Ils évoquent plusieurs états du monument sans prétendre reproduire les maquettes historiques. Aucune de ces photographies n’est appliquée aux surfaces.

Le [modèle photogrammétrique extérieur de Drones-Center](https://sketchfab.com/3d-models/1ee28153b0954635999a2c897c0fad59), 2022 pour le Centre des monuments nationaux, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), a été évidé autour des passages remis en volume.

## Contrôles avant l’assemblage

Dans Blender 4.5.17, l’essai de ce module sur la scène du village a trouvé un sol à chacune des 77 491 positions testées à partir du trajet et d’une grille de 8 cm. Aux points contrôlés, aucun obstacle n’a été détecté par les sondes verticales ni par les sondes de proximité à 38 cm et 1,54 m de hauteur. Le dernier raccord de 13 cm avec le sol de la nef appartient à l’église. Il se vérifie dans la scène assemblée.

Les scripts `degre.py`, `degre_nav.py` et `compo_degre.py` définissent les objets, les sols et les cadrages. `sonder_degre.py` effectue le contrôle Blender et `controle_degre.py` compare les altitudes à la dalle IGN d’origine avec laspy, lazrs et NumPy.
