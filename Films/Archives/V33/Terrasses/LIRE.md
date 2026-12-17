# Les jardins suspendus du bourg · V.33

Ouvrir **Visite.html** sur le disque pour comparer quatorze points de vue. Le curseur passe de la V.32 à la V.33. Les photographies sont agrandissables et consultables hors ligne. Les liens sous les vignettes indiquent leur origine et leur licence.

- [Le carnet de restitution](Carnet-Terrasses.pdf) présente les comparaisons, les références, quatre vues du vol et les contrôles.
- [Le plan A3](Plan-Terrasses.pdf) situe les reprises et donne six profils développés et une coupe comparative au droit du panneau. Le [DXF](Etudes/Terrasses.dxf) utilise les mètres et les coordonnées locales du film.
- [Les vues de la caméra animée](Rendus/Montee) proviennent du secteur Blender rouvert aux images 70, 105, 132 et 140. Ce sont des essais sans flou de mouvement.

## Ouvrir le secteur ou le Mont

Les scènes intégrées sont archivées par blocs dans [Films/Archives/V33](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/main/Films/Archives/V33). Depuis le dossier qui contient Terrasses, lancer la commande souhaitée avec le script inclus dans le ZIP.

| Commande | Fichiers reconstitués |
| --- | --- |
| python3 Terrasses/telecharger.py terrasses | Terrasses/Scenes/Terrasses.blend, secteur autonome |
| python3 Terrasses/telecharger.py mont | Terrasses/Scenes/Mont-V33.blend et Tournage/Traverse-Tournage.blend |
| python3 Terrasses/telecharger.py tout | Les trois fichiers |

Python 3.9 ou ultérieur. Le script vérifie les empreintes et préserve les fichiers déjà présents. Sur Mac, utiliser un disque APFS pour l’assemblage, puis copier ensemble les dossiers Terrasses et Tournage si le SSD cible utilise exFAT. Ouvrir avec Blender 4.5 LTS. La caméra de la montée est active dans le secteur. Le maître conserve le montage complet. La collection 33 regroupe les quatorze caméras fixes avec leurs valeurs EV. Sélectionner la caméra voulue et reporter son exposition dans la gestion des couleurs, à l’image 39 du secteur en 16:9.

## Revenir à la version précédente

Le module Scenes/Ensemble.blend contient les 44 nouveaux objets et leurs matériaux. Sur une scène V.32, utiliser [l’assemblage fourni](Atelier/REPRODUIRE.md) pour appliquer en même temps les réserves. Un ajout manuel de la seule collection laisserait les anciens murets visibles.

Dans les deux scènes intégrées, masquer la collection « V33 • Terrasses, murs et arrière-cours » au rendu et dans la vue. Désactiver également le modificateur « V33 • Appareils remplacés » sur les objets « Murets, terrasses et garde-corps » et « Moellons • Murets, terrasses et garde-corps ». Les versions antérieures restent intactes.

## Portée de la restitution

Les calages reposent sur le terrain, les baies et les tracés du modèle, sur les captures de la montée et les [28 repères du fonds photographique](Etudes/Reperes.csv). Les niveaux et les longueurs décrivent cette maquette. La hauteur des chaperons, le mobilier, les plantations et les deux cours derrière les façades 031 et 091 restent interprétés. Les plantes suspendues sont soutenues par des corbeaux, des jardinières ou des massifs. Les prises de vue de la Licorne, de l’hôtel Saint-Pierre et du presbytère servent de comparaisons locales.

Les 351 contacts testent les appuis des végétaux et des pots. Les contrôles de trajectoire portent sur les segments parcourus par le centre optique au regard des ajouts V.33. Le rayon de recherche de proximité est de cinq mètres. Voir les rapports JSON et le détail des distances dans Etudes.

[Droits sur les travaux en cours](DROITS.md) · Les photographies conservent leurs conditions d’origine.
