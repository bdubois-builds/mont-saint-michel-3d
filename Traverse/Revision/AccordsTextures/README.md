# Mont-Saint-Michel · Cohérence des matériaux de l’abbaye

La révision est dans `Traverse/Revision/AccordsTextures`. Le dépôt contient les scripts et les mesures, la livraison complète y ajoute la scène, les images, les publications et la visite. Les commandes ci-dessous s’exécutent dans une copie du dossier décompressé.

## Origine et contenu

Le fichier de départ est le résultat de la révision locale `e7bd7ae` des arches extérieures sur `revision/fidelite-mont`. Cette révision inclut les reprises du bourg, les relevés du Mont et les travaux précédents sur l’abbaye, les arches et les verrières. L’assembleur vérifie le SHA-256 de la scène de départ. Les identifiants des onze branches distantes et des quatre demandes de fusion consultées sont consignés sous mesures/branches*.txt. Aucun lancement de machine distante.

| Partie du modèle | Détail du travail | Vues |
|---|---|---|
| Saut-Gaultier | [Déroulé des blocs et raccord avec le relevé](atelier/sud.md) | 01–03, 24 |
| Terrasse ouest | [Jonction avec les vestiges et le pied du mur](atelier/terrasse.md) | 04–06 |
| Logis | [Échelle dans les embrasures et les six intrados](atelier/logis.md) | 07–09 |
| Grand Degré | [Grain des pierres et piquetage du tympan](atelier/portail.md) | 10–12 |
| Cloître ouest | [Retours d’angle et joint entre appareils](atelier/ouest.md) | 13–15 |
| Transept nord | [Étirement des motifs et patine du remplage](atelier/nord.md) | 16–18 |
| Beffroi | [Assises et nuances du granite](atelier/beffroi.md) | 19–21 |
| Merveille, préau et chevet | [Lichens, ardoises, bardeaux et murs](atelier/facades.md) | 25–32 |

Les vues 22, 23, 31, 33 et 34 permettent de juger le résultat à distance. Les poses 01 à 24 reprennent celles de la livraison des arches. Les dix suivantes reprennent des cadrages de la revue Drone sur la scène actualisée.

## Reconstruire la scène

Tester avec Python 3.11, bpy 4.5.17 et NumPy. Le contrôle de circulation requiert aussi un compilateur C++17. La production a utilisé quatre cœurs CPU et 16 Gio de mémoire. Lancer les opérations lourdes l’une après l’autre. L’assembleur refuse de remplacer un fichier existant.

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
base=/chemin/Traverse-Exterieurs.blend
mkdir -p essai/mesures
cp mesures/inventaire-avant.json mesures/transmissions-avant.json essai/mesures/
python atelier/assembler.py "$base" essai/Traverse-Textures.blend
python atelier/verifier.py essai/Traverse-Textures.blend
python atelier/geotest.py . essai/Traverse-Textures.blend
```

La vérification du modèle déjà construit s’effectue avec `python atelier/verifier.py Traverse-Textures.blend`. Le programme relit les empreintes enregistrées au montage et vérifie la copie sur disque. Les mesures de forme couvrent les sommets, les arêtes, les indices de sommet des coins et les débuts de face. Les matériaux, les affectations et les UV peuvent varier. La prise de vue, la chronologie, les réglages du film, les marqueurs, le nombre d’animations et les caractéristiques des lumières sont contrôlés séparément.

## Refaire les épreuves

Les paramètres sont dans [prises.json](atelier/prises.json). Le calcul se fait à l’image 398 en sRVB avec AgX, limite des images de texture à 2 048 pixels dans le calcul de contrôle, graine fixe et débruitage Open Image Denoise. Le programme de rendu fige l’animation en mémoire et ne sauvegarde jamais le fichier Blender. La scène livrée conserve la sortie du film de 2 560 × 1 440.

Les 24 témoins et les quatre contre-épreuves de la livraison des arches ont été vérifiés par empreinte sur la base de [provenance.json](mesures/provenance.json). Les dix autres témoins, les 38 images de la version corrigée et les trois détails ont été rendus pour cette revue. Les quatre contre-épreuves ne changent que la direction du soleil. Pour refaire les témoins et les vues corrigées dans une copie du dossier, exécuter les commandes suivantes.

```sh
unset REPRISE
python atelier/cadres.py "$base" avant
python atelier/cadres.py "$base" temoin-nord 13-Triplet 16-Pignon 19-Beffroi 21-Arcature
python atelier/serie.py Traverse-Textures.blend
python atelier/metrique.py "$base" Traverse-Textures.blend
python atelier/visibilite.py "$base"
python atelier/visibilite.py Traverse-Textures.blend
python atelier/sondes.py Traverse-Textures.blend
```

La publication demande Python 3.11 ou supérieur, NumPy, Pillow, ReportLab, PyMuPDF et les polices Liberation de Linux. Sur une autre machine, le débruitage peut produire des pixels différents. Utiliser `python atelier/album.py --recalcul` uniquement si les PNG témoins viennent d’être recalculés et ne correspondent donc plus aux empreintes de la livraison précédente. Les contrôles de caméra, de lumière, de taille et de contenu des fichiers restent actifs.

```sh
python atelier/mesurer.py
python atelier/album.py
python atelier/livret.py
python atelier/planche.py
```

## Interprétation des mesures

- [Opérations](mesures/operations.json) rassemble les huit interventions, la géométrie et les réglages du film. La liste zones recense uniquement les objets dont les noms de matériaux affectés changent.
- [Avant](mesures/inventaire-avant.json) et [après](mesures/inventaire-apres.json) recensent les sources d’images, la présence de matériaux et les dépliages. L’alerte UV vise les faces de plus de 0,1 mm² dont l’aire UV absolue est inférieure à 10⁻¹¹, sur les maillages à images UV reconnues. Le contrôle ne détecte pas toute superposition de cartes. Les 3 109 cas qui restent concernent le bourg.
- [Échelles](mesures/metrique.json) contrôle les demi-arcs des logis et les huit extrémités des quatre retours de contrefort. Les projections des profils du beffroi [avant](mesures/visibilite-avant.json) et [après](mesures/visibilite.json) ont été calculées sur les mêmes objets isolés. Le premier contrôle s’exécute avec le nom du fichier de référence inchangé.
- [Surfaces](mesures/surfaces.json) recense les matériaux après application des modificateurs à l’image 398, dans les collections de l’abbaye et sur les objets réaffectés. Les nœuds de transmission peuvent être intentionnels. [Sondes](mesures/sondes.json) identifie les premières surfaces rencontrées sur des plages du réfectoire, de la Merveille et du chevet. Le premier essai figure dans [sondes intermédiaires](mesures/sondes-intermediaires.json). Les [transmissions de la révision précédente](mesures/transmissions-avant.json) servent de témoin à la réouverture. Un rayon géométrique ne mesure pas l’intensité transmise à travers le verre.
- [Rendus](mesures/rendus.json) et [détails](mesures/details.json) consignent les empreintes et les statistiques des PNG. [Plages](mesures/plages.json) mesure les niveaux de sortie après conversion sRVB. Les coefficients des matériaux et la réflectance réelle des pierres ne sont pas déduits des photographies.
- [Lumière](mesures/soleil.json) décrit le soleil de contrôle, [passages](mesures/passages.txt) les essais sur les trajets de la visite. Les durées d’affichage et le comportement du lanceur sur d’autres systèmes n’ont pas été mesurés.
