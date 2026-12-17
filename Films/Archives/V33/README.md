# Les jardins suspendus du bourg

[![Le palier et ses retombées de lierre](Terrasses/Rendus/Apres/Vue-12.png)](Terrasses/Carnet-Terrasses.pdf)

[**Visite comparative hors ligne**](Terrasses/Visite.html) · [Carnet de restitution](Terrasses/Carnet-Terrasses.pdf) · [Plan A3, profils et détail du palier](Terrasses/Plan-Terrasses.pdf) · [Plan DXF](Terrasses/Etudes/Terrasses.dxf) · [Atelier ZIP](Terrasses-V33-Atelier.zip)

Quatorze paires de vues Cycles et vingt-huit repères photographiques accompagnent la reprise des murs et des jardins entre les maisons et la courtine. Télécharger **Visite.html** avec « Download raw file », puis ouvrir le fichier sur le disque. Le curseur compare la V.32 et la V.33 avec le même cadrage et la même exposition.

| Avant | Après |
| --- | --- |
| ![Ancien double mur du lacet](Terrasses/Rendus/Avant/Vue-11.png) | ![Terrasse et retombées de lierre](Terrasses/Rendus/Apres/Vue-11.png) |
| ![Pointes de mur au-dessus des cours](Terrasses/Rendus/Avant/Vue-10.png) | ![Couronnement des deux volées](Terrasses/Rendus/Apres/Vue-10.png) |
| ![Ancienne cour](Terrasses/Rendus/Avant/Vue-06.png) | ![Pavage et potées](Terrasses/Rendus/Apres/Vue-06.png) |
| ![Rives du palier avant la reprise](Terrasses/Rendus/Avant/Vue-13.png) | ![Angle et massif au droit du panneau](Terrasses/Rendus/Apres/Vue-13.png) |

## Scènes Blender 4.5 LTS

Le [ZIP de l’atelier](Terrasses-V33-Atelier.zip) réunit la collection de 44 objets, les matériaux, les images de contrôle, les études et les scripts. Les deux scènes assemblées sont distribuées par blocs pour conserver leurs textures. Enregistrer [telecharger.py](telecharger.py) puis l’exécuter depuis le dossier où installer le projet. Python 3.9 ou plus récent suffit.

| Commande | Résultat |
| --- | --- |
| `python3 telecharger.py terrasses` | Secteur autonome Terrasses.blend, environ 493 Mo |
| `python3 telecharger.py mont` | Mont-V33.blend et sa bibliothèque de tournage, environ 1,05 Go |
| `python3 telecharger.py tout` | Secteur et maître, environ 1,54 Go |

Le script préserve les fichiers existants et vérifie les empreintes SHA-256. Garder les dossiers Terrasses et Tournage côte à côte. La [V.32](../V32) reste disponible. La nouvelle géométrie et ses deux masques sont réversibles.

## Portée du travail

Les murs, les retours et les plantations sont calés sur les niveaux du modèle. Les photographies documentent les formes visibles du bourg. Les deux cours derrière les maisons et les détails des plantations sont des propositions de restitution. Les contrôles du trajet concernent les ajouts de cette version.

[Quatre images de la montée](Terrasses/Rendus/Montee) · [Mode d’emploi](Terrasses/LIRE.md) · [Contrôles du maître](Terrasses/Etudes/Controle-Mont-V33.json) · [Fonds photographique](Terrasses/Etudes/Reperes.csv) · [Droits](Terrasses/DROITS.md)
