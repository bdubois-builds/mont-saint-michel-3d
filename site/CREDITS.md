# Crédits et licences — L’Aigle du Mont

| Élément | Source | Licence |
|---|---|---|
| Aigle : maillage, plumage (`assets/eagle*.bin`, `plumage.webp`, `down.webp`, `trace_*.webp`) et gréement des ailes (`js/rig.js`) | [CDMX Eagle](https://github.com/nim442/cdmx-eagle), nim442, 2026. Données extraites de `public/art/sculpt.bin.gz` et code `src/native/raptor.js` et dépendances, regroupés sans modification de la logique. | MIT, voir `licenses/cdmx-eagle-MIT.txt` |
| Rendu de l’aigle (`js/eagle.js`) | Portage en three.js du dépliage des sommets, du skinning à deux os et des matières du shader WGSL d’origine | MIT (dérivé de CDMX Eagle) |
| Le Mont (`assets/scan_*`) | *Le Mont Saint Michel*, Drones-Center pour le Centre des monuments nationaux, 2022 ([Sketchfab](https://sketchfab.com/3d-models/1ee28153b0954635999a2c897c0fad59)). Recalé avec `recalage_Drones.json` du projet, simplifié (meshoptimizer), textures réduites de 8K à 4K et 2K. | CC BY 4.0 |
| Relief (`assets/h_*.dem`) | © IGN, RGE ALTI, grilles `zone1` (25 m) et `zone3` (4 m) des sources géographiques du projet | Licence Ouverte 2.0 |
| Emprise et hauteurs de l’îlot (`assets/island_*`) | Dérivées du scan ci-dessus | CC BY 4.0 |
| Orthophotographies (`assets/ortho_*`) | © IGN, BD ORTHO, service WMS de la Géoplateforme, décembre 2026 | Licence Ouverte 2.0 |
| Moteur 3D (`js/vendor/`) | three.js r180, avec le décodeur meshoptimizer | MIT, voir `licenses/three-MIT.txt` |
| Calcul matriciel dans `js/rig.js` | gl-matrix 3.4 | MIT, voir `licenses/gl-matrix-MIT.txt` |
| Ciel, eau, marée, goélands, sons | Créations du projet, générées dans le navigateur | CC BY 4.0 (projet Mont-Saint-Michel 3D, bdubois-builds) |

La marée, la lumière, les nuages et les goélands sont mis en scène. Le niveau d’eau suit le relief mesuré sans modèle hydraulique.
