# Mont-Saint-Michel · Baies de la Merveille et arcades de la terrasse ouest

La scène prête à ouvrir porte le nom `Traverse-Facades.blend`. La livraison complète comprend un guide de lecture `LIRE.md`, les comparateurs, les rendus, les références, les licences et la promenade. Le dossier Git `Traverse/Revision/FacadesAbbaye` conserve le code des modifications, les poses, les mesures et les empreintes. Les fichiers Blender, les photographies, les publications et les dépendances de la promenade sont dans la livraison séparée.

## Provenance

Le point de départ est la scène de la revue des textures `Traverse-Textures.blend` associée à la révision locale `011049b0d992e9535dab0e4f978b842573e9e19c` sur `revision/fidelite-mont`. Elle inclut les modifications antérieures des arches, des verrières, de la tour, du cloître et du bourg. Les inventaires des onze branches et quatre demandes de fusion distantes sont conservés sous `mesures/branches-*.txt`. Aucune référence n’a changé entre les contrôles. Les calculs utilisent Cycles sur le processeur de la machine de travail.

Le fichier [operations.json](mesures/operations.json) identifie les deux scènes par SHA-256, les réglages du film, les objets repris, la géométrie et les matériaux des sondes. L’assembleur contrôle l’empreinte de la source et refuse d’écraser une sortie. Les douze témoins ont été recalculés à partir de la scène de départ. Les images de la version révisée ont été produites après vérification de son empreinte. Les anciens panoramas et les montages de travail sont exclus de la comparaison.

Les quinze photographies de cette étude ont été choisies pour leur vue des deux salles et des vestiges. Huit servent directement aux douze comparaisons. Les sept autres montrent notamment la géométrie des ouvertures depuis l’intérieur. Ce dossier prolonge la campagne de 150 photos. Les images de cette campagne n’ont pas fait l’objet d’un nouveau tirage. Les références et leurs licences figurent dans `Sources.md` et [photos.json](mesures/photos.json). Le dessin de Corroyer de 1877 aide à lire la disposition des étages. Les dimensions viennent du relevé Drones-Center de 2022 pour le Centre des monuments nationaux, recalé dans le repère du projet. [Source du relevé](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Interventions sur les objets

| Emplacement | Reprise | Vues |
|---|---|---|
| [Salle des Chevaliers et retour du pignon](atelier/mer.md) | Deux oculi, cinq baies à fond droit, quatre pans coupés, six contreforts resserrés en hauteur, deux galeries de dix petits jours, fentes, arc du retour et trèfles | 27, 35 à 38 |
| [Salle des Hôtes](atelier/mer.md) | Sept paires de lancettes, arcs de décharge, tympans appareillés, meneaux, châssis bordeaux et plombs en losange. Rétablissement de la baie au-dessus des dalles inclinées de la cinquième travée | 39 à 41 |
| [Vestiges de la terrasse occidentale](atelier/vestiges.md) | 278 blocs pour les petits arcs, seuils, retours, couvertines et dalles | 04 à 06 |
| Ensemble de l’abbaye | Toits du réfectoire et du cloître, silhouette sur seize positions de caméra autour de l’abbaye | 31 et tour |

Les 18 objets ajoutés contiennent 3 348 volumes fermés et 27 904 faces. Deux maillages existants sont également modifiés. Le retrait des anciens encadrements et panneaux enlève 6 442 faces. Le nouveau fond des Hôtes ajoute quatre retours. Les sept nouvelles caméras de détail complètent les prises précédentes. La caméra du film, ses marqueurs, la plage de 1 721 images à 20 images par seconde et l’éclairage de la scène restent en place.

La scène rouverte compte 5 887 objets, 13 322 285 faces, 470 caméras, 875 matériaux et 337 images incorporées. Les empreintes des images concordent avec la scène de départ. Les scripts vérifient les matériaux manquants, les images externes, les UV, la fermeture des nouvelles pièces et l’orientation des enveloppes. Les 3 109 faces à aire UV nulle déjà signalées sur des imprimés, enseignes et accessoires sont identiques dans les deux inventaires. Elles restent hors de cette intervention.

## Distinguer les mesures

Les profondeurs comparent la première surface touchée dans les deux pans concernés et dans le modèle de drone. Chaque mesure utilise une médiane sur 3 × 9 positions d’une grille de 2,5 cm. Les coupes suivent l’axe de la baie à chaque niveau. Les hauteurs sont espacées de 12,5 cm. Les deux séries portent sur les quatorze travées entre 68 et 78,25 m.

| Série | Nombre | Écart médian absolu | 90ᵉ centile | Écarts > 50 cm |
|---|---:|---:|---:|---:|
| [Axe et deux coupes à 40 cm](mesures/ecarts.json) | 3 486 | 25,4 → 3,2 cm | 83,6 → 21,1 cm | 1 029 → 67 |
| [Six coupes et hauteurs décalées](mesures/ecarts-decales.json) | 6 888 | 21,0 → 5,3 cm | 84,8 → 23,8 cm | 1 867 → 126 |

La deuxième série utilise des écarts latéraux de 22,5, 65 et 85 cm de chaque côté et un décalage vertical de 5 cm. Elle a aidé à repérer l’empiètement d’un contrefort sur le bord d’une fenêtre et à guider la dernière reprise. Les deux séries utilisent le même relevé. Elles décrivent l’ajustement au modèle mesuré. Elles ne fournissent ni une validation indépendante ni une précision absolue du monument.

Sur les points décalés, 4 217 écarts diminuent, 1 990 sont inchangés et 681 augmentent. L’écart maximal passe de 1,88 à 2,11 m à proximité d’un petit jour. Les travées 4 et 6 des Chevaliers regroupent 61 des 126 écarts dépassant 50 cm. Sur une galerie très ajourée, un faible déplacement peut intervertir la pierre d’un montant et le fond de l’ouverture. Les cotes ne permettent pas d’évaluer la teinte, le flou ou le rendu intérieur.

Pour les six contreforts, [1 206 sections du relevé](mesures/contreforts.csv) entre 68 et 78 m complètent les [coupes des deux premières paires de baies](mesures/jumelles.csv). Une section qui se confond avec les galeries porte la mention « non isolé ». La grille locale de 5 mm est interpolée. Pour la comparaison, on mesure la largeur du relief dépassant de 50 cm le nu du mur, de 74,50 m à 78,00 m. Sur les [426 coupes communes](mesures/largeurs.json), l’écart absolu médian passe de 35,5 à 1,9 cm et le maximum de 47,1 à 8,4 cm.

Le [contrôle des UV](mesures/uv-contreforts.json) mesure quatre arêtes et quatre diagonales orientées par quadrilatère, diagonales comptées dans les deux sens. Sur 120 faces, les 960 rapports entre longueur UV convertie en mètres et longueur dans le modèle restent à moins de 0,002 % de 1. Cette mesure est locale aux contreforts.

## Éclairage et circulation

- Les [70 sondes](mesures/sondes.json) contrôlent le premier matériau, la position à moins de 1 mm de la position prévue dans le modèle et la normale de surface. Les [12 matériaux de transmission ou de transparence existants](mesures/transmissions-avant.json) conservent leurs usages dans les collections examinées. Le film garde un fond opaque. Les vitrages bas réfléchissent la lumière sur un fond opaque. Les grisailles hautes du réfectoire et les vitraux de l’abbatiale gardent leur comportement antérieur.
- Les images de contrôle sont produites à l’image 398 dans Cycles, avec AgX, graine fixe et débruitage OpenImageDenoise. Les prises avant et après partagent focale, position, orientation, exposition, nombre d’échantillons et taille. Les photographies sont des repères visuels pris depuis des positions différentes. Leur balance des blancs et les conditions atmosphériques varient.
- Les détails utilisent 6 ou 8 échantillons et 800 ou 980 pixels sur le grand côté. Le tour comprend seize images de 660 × 660 pixels avec 4 échantillons, au rayon de 155 m et à la cote 126 m. Les quatre essais au nord-est utilisent 640 pixels et 5 échantillons. Seule la direction du soleil est modifiée parmi les sources de lumière. Le couplage de la caméra et de l’éclairage de la visite est conservé dans le fichier enregistré. Ces épreuves réduites sont destinées à la revue.
- Pour les vues 35, 37, 40 et 41, [reflets.py](atelier/reflets.py) projette les deux pans et leurs baies dans le cadre de chaque rendu. Les pixels dont le premier matériau est du verre sont retenus après exclusion d’une bordure d’un pixel. Le calcul utilise les valeurs RVB du PNG après affichage AgX. Le seuil de blanc est 248 sur chacun des trois canaux sur 255. Les statistiques décrivent les pixels visibles à ces angles. Les fers modélisés sont exclus du verre, les plombs procéduraux restent inclus. La projection ne comprend que les objets des deux pans.
- Les 18 255 rayons de contrôle traversent les parties centrales de huit ouvertures des vestiges sans rencontrer les nouveaux blocs. La validation de la promenade relit la scène et réutilise le trajet et le moteur de collision du projet. Voir [passages.txt](mesures/passages.txt).

## Reproduire les calculs

Exécuter les commandes dans une copie de la livraison décompressée. Le projet source se trouve dans le dossier voisin `Accords`. Les scripts Blender sont exécutés avec Python 3.11, le module `bpy` 4.5.17, NumPy et Pillow. Le contrôle de circulation utilise un compilateur C++17. Pour les documents, utiliser Python 3.12 avec NumPy, Pillow, ReportLab, PyMuPDF et les polices Liberation sous `/usr/share/fonts/truetype/liberation`. Les scripts de calcul et les comparateurs utilisent les chemins relatifs à la livraison. Les opérations lourdes se lancent successivement sur 4 cœurs et 16 Gio de RAM.

Pour reconstruire le fichier, réserver une nouvelle copie de travail où le nom de sortie est libre. Pour examiner seulement la scène fournie, commencer par la commande de vérification. Les rapports de référence à conserver sont dans `mesures`. Le GLB d’origine sert à régénérer les projections et les séries supplémentaires. Son empreinte figure dans [empreintes-releve.txt](mesures/empreintes-releve.txt).

```bash
source_blender=../Accords/Traverse-Textures.blend
scene=Traverse-Facades.blend
glb=/chemin/vers/Drones-Center.glb

python3.11 atelier/assembler.py "$source_blender" "$scene"
python3.11 atelier/verifier.py "$scene"
python3.11 atelier/geotest.py . "$scene"

python3.12 atelier/releve.py "$glb" --recalage mesures/recalage_Drones.json --sortie mesures
python3.12 atelier/contreforts.py "$glb" --recalage mesures/recalage_Drones.json --sortie mesures
python3.11 atelier/profils.py "$source_blender" "$scene" "$glb"
python3.11 atelier/largeurs.py "$source_blender" "$scene"

python3.11 atelier/cadres.py "$source_blender" avant
python3.11 atelier/complements.py "$scene"
python3.11 atelier/reflets.py "$source_blender" "$scene"
python3.12 atelier/album.py
python3.12 atelier/tour.py
python3.12 atelier/planche.py
python3.12 atelier/livret.py
```

Si les coupes sont déjà présentes, les contrôles de largeur et la première série de profils se relancent sans le GLB. Pour cette première série, omettre le troisième argument de `profils.py`. Le calcul des coupes décalées requiert le GLB. L’empreinte d’un nouveau fichier Blender peut différer selon la session d’enregistrement. Régénérer alors les témoins et les vues révisées dans cette même copie.
