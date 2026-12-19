# Mont-Saint-Michel · Galeries et façades hautes · V48

Les deux grandes arcades occidentales, la voie du Poulain et le front du jardin des logis ont été repris dans le fichier maître de la V47. La visite garde sa caméra, ses courbes et sa bibliothèque de tournage. Cette version d’étude ne modifie pas la branche principale.

## Examiner le modèle

- [Carnet de restitution, 13 pages](Mont-V48.pdf). Les sept paires de vues sont suivies du bilan LiDAR, de la coupe du pied du Saut-Gaultier, de l’atlas, de la carte des toitures et des sources.
- [Atelier autonome](Mont-V48-Atelier.zip). Extraire le ZIP sur le SSD, puis ouvrir `V48/Comparer.html` pour faire glisser la séparation entre les images. Le comparateur fonctionne hors connexion. Dans Élévation, Saut-Gaultier et Logis, le menu « Repères dans Blender » situe douze points sur les images et indique les objets aux deux dates. Les liens sous la vue ouvrent les deux images entières. L’atlas propose neuf directions.
- [Scène autonome Blender](Facades-V48.blend). Les 17 nouveaux objets et dix objets de contexte sont fournis avec les matières, 14 images intégrées et sept caméras. Les éléments sont conservés à leur position dans le repère du Mont. La galerie est le cadrage initial. Le voisinage complet se trouve dans le fichier maître.
- [Contrôles techniques](Mesures/bilan.json) et [notice de reconstruction](Atelier/NOTICE.md). Le manifeste `SHA256SUMS` permet de contrôler les fichiers extraits avant de les modifier. L’empreinte du ZIP est publiée à côté de l’archive, sur GitHub.

## Récupérer le Mont entier

La scène complète et la bibliothèque sont découpées en blocs pour GitHub. Depuis le dossier V48 extrait, dans un emplacement de travail disposant de 2 Go libres et d’une connexion à GitHub, lancer avec Python 3.9 ou ultérieur.

```sh
python3 telecharger.py
python3 telecharger.py --verifier
```

Ouvrir `Facades/Scenes/Mont-V48.blend` avec Blender 4.5 en gardant `Tournage/Traverse-Tournage.blend` à côté de `Facades` dans le même dossier parent. Le script vérifie les sommes SHA-256. Il préserve les fichiers existants qui portent une autre empreinte.

## Ce qui a été repris

| Zone | Géométrie et matière | Appui disponible |
| --- | --- | --- |
| Terrasse occidentale | Deux berceaux, retours derrière les claveaux, pavement, baie de service, gonds et fermetures | B059, B086 et B196. Les fonds de galerie sont moins documentés que le front. |
| Saut-Gaultier et Poulain | Mur sous trois arcs existants, petites ouvertures, pied en talus, seuil, rails, traverses et traîneau | D027, D064 et D070. La caisse, le câble et les ferrures sont proposés d’après la silhouette. |
| Logis sur jardin | Mur percé autour des neuf embrasures V35, contrefort à deux jours, retour du palier, deux versants, ardoises individuelles, faîtage et cheminée | D040 et D060. La pente est réglée sur les retours laser, le dessin des ardoises et de la mitre reste interprété. |

Les quatre masques et les deux clés de forme V48 sont réversibles. Les 37 352 nouvelles faces disposent de coordonnées UV et de matériaux. Les coupes du relevé sous-jacent restent disponibles dans la scène.

## Résultats et limites

Les mêmes 1 119 retours appariés donnent un écart absolu médian de **28,5 cm en V47 et 4,2 cm en V48**. Le 90e centile passe de 40,9 cm à 13,4 cm. Les 742 retours du versant des logis pèsent fortement dans ce total. Ces données ont aussi servi à reconstruire la géométrie. Les mesures concernent les profils échantillonnés, avec les limites de positionnement du levé aérien.

L’écart médian du front des logis passe de 11,6 à 2,6 cm. La galerie est stable, de 2,9 à 3,0 cm sur 21 points. Son apport principal est la profondeur des voûtes. Au pied du Saut-Gaultier, le feuillage intercepte 25 des 87 rayons. En retirant seulement la végétation de la V47 du calcul, la médiane passe de 8,5 à 2,3 cm. Le 90e centile passe de 41 à 6,3 cm. Les deux lectures sont conservées.

Les 5 922 contrôles de l’escalier du jardin retrouvent les marches de la V47. Les 330 paires de rayons entre sol et voûtes ne montrent pas de trou aux positions contrôlées. Les 27 rayons des fenêtres atteignent les embrasures V35. Les quatre arêtes de la voie coïncident à moins de 0,01 mm dans le fichier. La recherche de triangles identiques entre les nouveaux objets ne détecte aucun doublon. Elle ne certifie pas l’absence de toute intersection dans l’ensemble du Mont.

## Suite du relevé

Dans les neuf projections, les pixels sur cinq anciennes matières photographiques passent de 155 005 à 148 970. La valeur signale les surfaces visibles à revoir. Elle ne mesure pas l’avancement du chantier. La priorité pour les parements est la jonction orientale entre l’abbatiale et les logis autour de X 30 à 35 m, Y 5 à 10 m, Z 80 à 90 m. Le registre supérieur de la terrasse ouest et le retour de la Merveille restent aussi à examiner. Voir [le classement par secteurs](Mesures/zones-apres.csv).

Pour les altitudes, [la carte des toitures](Mont-V48.pdf#page=12) retient [415 secteurs](Mesures/toits-apres.csv) visibles du dessus avec des retours des deux bandes de vol. Trois zones méritent une coupe locale. Le modèle dépasse le relief observé de 1,17 à 1,29 m au petit pignon du cloître et d’environ 0,62 m sur plusieurs parties du réfectoire. Un secteur de Saint-Pierre est plus bas de 0,93 m. Ces signaux sont déjà présents en V47. Vérifier la position des rives et des faîtages avant toute correction.

[Photographies et attribution](Droits/Facades.md) · [Conditions d’utilisation](DROITS.md) · [Relevé IGN et méthode](Droits/IGN.md)

© IGN, LiDAR HD, dalle 0367-6847. Acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0.
