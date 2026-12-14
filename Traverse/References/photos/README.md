# Photos de référence du Mont-Saint-Michel

Ce dossier rassemble **1 560 photos réelles** du Mont-Saint-Michel, étiquetées par lieu, pour vérifier la maquette `Traverse/Traverse.blend` zone par zone. Il contient aussi un premier **benchmark** de la maquette contre ces photos.

## Contenu

| Élément | Rôle |
|---|---|
| `manifest.json`, `manifest.csv` | Une ligne par image : dossier (`location_slug`), zone du modèle (`location`), `sub_location`, type de vue, direction, point de vue, moment, marée, éléments visibles, auteur, licence, source, GPS, coordonnées Blender (`blender_x`, `blender_y`, `blender_cam_hint`). |
| `previews/<dossier>/<fichier>.jpg` | Aperçus de 800 px maximum (JPEG qualité 75) de toutes les images. Le champ `preview` du manifeste pointe ici. |
| Asset de release `msm-references-fullres.zip` | Images en pleine résolution (jusqu'à 2 560 px), plus les manifestes et les attributions. Le champ `release_path` donne le chemin de chaque image dans l'archive, qui contient le dossier `msm-references-fullres/`. Le champ `filename` (`images/...`) est relatif à ce dossier. |
| `contact_sheets/` | Une ou plusieurs planches contact par dossier. Le numéro affiché correspond au suffixe `_NNN`. |
| `COVERAGE.md` | Nombre d'images par dossier et par zone, et manques connus. |
| `BENCHMARK.md` | Méthode pour comparer la maquette aux photos (repère, niveaux, caméras suggérées, grille de vérification). |
| `benchmark/` | Résultats du premier benchmark : `BENCHMARK_RESULTS.md`, `benchmark_results.csv`, 25 paires photo / rendu Workbench (`pairs/`) et rendus bruts (`renders/`). |
| `ATTRIBUTION.md` | Auteur, licence et source de chaque image. |
| `tools/` | Scripts de collecte (API Wikimedia Commons), d'extraction d'images de vidéo, d'étiquetage, de planches et d'aperçus. `tools/benchmark/` contient le rendu Workbench sobre en ressources (`render_workbench.py`, `run_batch.sh`, `watchdog.sh`) et la fabrication des paires (`make_pairs.py`). |

## Sources et licences

- Toutes les images viennent de **Wikimedia Commons** : CC BY-SA 4.0 (646), CC BY-SA 3.0 (380), CC BY 4.0 (110), CC BY 3.0 (110), CC BY 2.0 (77), CC BY-SA 2.0 (65), domaine public ou CC0 (environ 70), et quelques autres. Parmi elles, 89 images ont été extraites de 2 vidéos Commons sous CC BY 3.0.
- **Les licences CC BY et CC BY-SA imposent l'attribution.** Toute réutilisation, y compris un rendu ou une planche qui montre une photo, doit créditer l'auteur et la licence indiqués dans `ATTRIBUTION.md` ou le manifeste. Une œuvre dérivée d'une image CC BY-SA doit être partagée sous la même licence.
- Les images ont été redimensionnées et recompressées. L'original reste disponible via `image_url` / `source_url`.
- Ces photos sont des **références**. Elles ne sont pas couvertes par la licence du dépôt (`LICENSE`).

## Mode d'emploi pour un agent

1. **Ne pas modifier le .blend pour comparer.** Ouvrir `Traverse/Traverse.blend` en lecture seule. Le plus léger est de partir d'une scène vide et de lier les collections utiles, comme le fait `tools/benchmark/render_workbench.py`.
2. **Filtrer le manifeste** sur la zone voulue (`location` = Village, Fondations, Terrasse, Abbatiale, Merveille, Seuils, Montée, ou Extérieur via `exterieur-vue-baie` / `aerien`). Commencer par les aperçus (`preview`) et ne télécharger la release que pour un détail.
3. **Préférer les photos géolocalisées** (`gps` renseigné). `blender_x` / `blender_y` sont fiables à quelques dizaines de mètres pour les vues lointaines, mais ne sont qu'un indice sur le rocher. Certaines photos portent une position par défaut fausse.
4. **Rendre en Workbench**, à 1280×720 maximum, avec `--threads 2` et un seul rendu à la fois (`tools/benchmark/run_batch.sh`). EEVEE et Cycles ont déjà bloqué la machine de travail.
5. **Comparer** avec la grille de `BENCHMARK.md` (proportions, comptes, toitures, matériaux, raccords) et consigner les écarts au format de `benchmark/benchmark_results.csv` (zone, vue, caméra, alignement, élément, écart, gravité, correction suggérée).
6. **Ne pas compter comme une erreur** ce que le dépôt présente comme une interprétation (intérieurs de maisons, auberge, fournil, marches restituées).
7. **Toujours regarder l'image.** `notable_features` est déduit du titre Commons et peut se tromper.

## Premier benchmark

Le résumé et le top 10 des écarts sont dans [`benchmark/BENCHMARK_RESULTS.md`](benchmark/BENCHMARK_RESULTS.md). Les écarts les plus nets sont la pyramide de la tour de croisée trop haute, les colonnettes du cloître trop épaisses, les piles de la nef romane et la végétation trop clairsemée du rocher.

Les photos ont été collectées le 9 décembre 2026. `Traverse/References/index.json` n'a pas été modifié : il ne crédite que les images des caméras de contrôle (identifiants F01…). Les crédits de ce jeu sont dans `ATTRIBUTION.md`.
