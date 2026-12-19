# Le Mont-Saint-Michel · Les éperons du couchant

[Regarder le survol](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/eperons-v54/Films/Archives/V54/Drone-V54.mp4) · [Voir le front sud-ouest](Images/Grand-Eperon.jpg) · [Lire le carnet illustré](Mont-V54.pdf) · [Télécharger l’atelier](Mont-V54-Atelier.zip) · [Ouvrir l’extrait Blender](Terrasse-V54.blend)

[![Le grand éperon et le retour des arcades](Images/Survol.jpg)](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/eperons-v54/Films/Archives/V54/Drone-V54.mp4)

Depuis la baie, les deux contreforts sont maintenant séparés par un mur percé de six ouvertures. Le retour en biais rejoint la petite galerie au-dessus des arcades. Cette version conserve la caméra du Mont, le sol du parvis et les marches de la V53.

## Parcourir le secteur

1. Décompresser [Mont-V54-Atelier.zip](Mont-V54-Atelier.zip) et ouvrir **Comparer.html**. Quatorze paires de vues présentent la V53 et la V54 sous le même éclairage. Déplacer la séparation ou utiliser les boutons Avant et Après.
2. Lancer le [film de six secondes](Drone-V54.mp4) pour examiner la silhouette de l’éperon et descendre le long des croisées. Chaque image est rendue en 3D avec Cycles. Le film complète le décor de l’extrait avec trois objets de la scène entière autour des arcades.
3. Pour examiner les volumes, ouvrir **Terrasse-V54.blend** dans Blender 4.5. Deux caméras animées, « Du belvédère au grand éperon » et « Les six ouvertures », proposent quinze secondes chacune. Le décor autonome s’arrête aux objets voisins sélectionnés. Pour reconstituer les deux fichiers Blender, voir la [notice de l’atelier](Atelier/NOTICE.md).

## Ce qui a changé

Les [ouvrages isolés](Images/Axo-Ouest.jpg) et leur [revers](Images/Axo-Mur.jpg) comprennent les assises, les glacis, les appuis et les embrasures, le bandeau, les trois rejets, les fermetures, les retours du palier et le lierre. Les 19 objets ajoutés réunissent 16 065 pièces fermées, y compris 4 485 feuilles. Les six réserves de faces et les trois corrections de support sont réversibles.

| Vérification | V53 | V54 |
| --- | ---: | ---: |
| Médiane sur 693 points de bâtiment | 5,93 cm | 2,09 cm |
| 90ᵉ centile sur ces mêmes points | 23,69 cm | 8,50 cm |
| Écarts de plus de 50 cm sur le bâtiment | 17 | 0 |
| Écart médian du terrain sur 18 échos de sol | 4,53 cm | 4,53 cm |
| Rayons traversant le mur sur 32 028 | 6 | 0 |
| Rayons atteignant les six fermetures sur 288 | 0 | 288 |
| Rayons atteignant le volet bas sur 48 | 0 | 30 |

La couverture du palier masque le bas du volet dans les 18 autres visées. Le petit contrefort n’a pas d’écho classé bâtiment dans la sélection. Sur les 1 200 points non classés, il reste 11 distances au-delà de 50 cm entre 59 et 60 m d’altitude, au niveau de la végétation. Ces points restent dans les [mesures](Mesures/lidar.csv). La comparaison utilise le nuage qui a servi au réglage, sans garantie de précision absolue. La grille de rayons ne mesure pas les recouvrements internes.

Les petits bois, le matériau de couverture et la distribution du lierre sont interprétés. Le nouveau lot comprend 26 matériaux et 598 104 triangles évalués. La marche d’approche et les maçonneries plus au sud restent à examiner dans le contexte complet.

## Récupération et crédits

Après décompression, `python3 telecharger.py` assemble et contrôle **Terrasse/Scenes/Mont-V54.blend** et sa bibliothèque **Tournage/Traverse-Tournage.blend**. `python3 recuperer_extrait.py` récupère le seul extrait. Les fichiers lourds sont fournis séparément du ZIP. L’empreinte du ZIP figure dans [la somme SHA-256](Mont-V54-Atelier.zip.sha256).

Relevé Drones-Center pour le Centre des monuments nationaux, 2022, CC BY 4.0, recalé et projeté. © IGN, LiDAR HD, mission 25LHDEE, dalle 0367-6847. [Sources et photographies](Droits/Terrasse.md) · [Notices antérieures](Droits) · [Conditions applicables aux contributions originales](DROITS.md).

