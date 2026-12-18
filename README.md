# L’Aigle du Mont

Un aigle royal à piloter autour du Mont-Saint-Michel, au-dessus de la baie, de ses grèves et de la marée. Le jeu tourne dans le navigateur (three.js, WebGL 2), sur ordinateur comme sur iPhone.

## Ce qu’il y a dedans

| Élément | Origine |
|---|---|
| L’aigle : maillage plume par plume (650 000 triangles), plumage, gréement des ailes | [CDMX Eagle](https://github.com/nim442/cdmx-eagle) de nim442, licence MIT. Le maillage est extrait du pack d’origine, `raptor.js` est repris tel quel ; l’affichage est réécrit pour three.js. |
| Le Mont | Scan photogrammétrique Drones-Center pour le CMN (CC BY 4.0), recalé sur le repère du projet avec `recalage_Drones.json`, simplifié à 1,4 M (haute) et 0,6 M (légère) triangles, textures 4K et 2K, ombré à nouveau à partir de ses normales. |
| La baie | Grilles RGE ALTI du projet (30 km à 25 m, 4 km à 4 m) et orthophotos IGN BD ORTHO en trois niveaux emboîtés (2 km, 8 km, 30 km). |
| La lumière | Ciel calculé, nuages à 1 800 m dont l’ombre court sur les grèves, ombre portée du Mont (carte de profondeur calculée une fois par lumière), reflets du Mont dans l’eau, rayons vers le soleil, étalonnage. Quatre lumières : matin brumeux, jour, soir, nuit avec le Mont illuminé. |
| L’eau | Plan de marée réglable de −2 à +8,2 m NGF ; la profondeur se lit sur le relief : chenaux à mi-marée, le Mont redevient une île vers +7 m. Sable mouillé en miroir, écume au rivage. |
| La vie | Goélands en vol, sons de vent, de battements d’ailes et de ressac synthétisés. |

## Commandes

Clavier : A / D virer, W / S piquer ou remonter (ZQSD sur AZERTY), Espace battre des ailes, Maj plonger ailes repliées, E freiner, C caméra libre, T marée, H masquer l’affichage, R repartir, Échap pause, M son.
Téléphone : pouce gauche pour virer et piquer, boutons BATTRE et PIQUÉ. Manette : stick gauche, A, gâchettes.

La qualité se choisit dans le menu ; `#legere` ou `#haute` à la fin de l’adresse la force.

## Fichiers

- `site/` : la page, à servir telle quelle (aucune étape de construction). three.js r180 vient de jsDelivr.
- `site/assets/*.png` : les données binaires (maillages, relief, emprise de l’îlot) voyagent dans des PNG sans perte, lus par `js/packed.js`, pour que n’importe quel hébergeur statique les serve comme des images.
- `tools/` : reconstruction des assets. `rig/build.mjs` regroupe le gréement de CDMX Eagle ; `extract-eagle.mjs` extrait l’aigle de `public/art/sculpt.bin.gz` ; `build-scan.mjs` produit les niveaux de détail du scan depuis `Sources-geographiques.zip` (release v1.0.0) ; `prepare_bay.py` fabrique relief, orthophotos et grilles de l’îlot ; `pack_png.py` emballe les binaires ; `test-game.mjs` rend des images de contrôle sans écran.

## Mise en ligne

Rien n’est déployé depuis cette branche. Pour la publier sur Cloudflare : `npx wrangler deploy` depuis la racine (Worker `aigle-du-mont`), ou ajouter `site/` sous un chemin de la branche `web-cloudflare`.

## Crédits

Voir [site/CREDITS.md](site/CREDITS.md) et `site/licenses/`.
