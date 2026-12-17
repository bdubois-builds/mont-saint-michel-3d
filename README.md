# Mont-Saint-Michel sur la table — site Cloudflare

Site statique : une visionneuse 3D de la maquette et, sur iPhone ou iPad, un bouton qui la pose en réalité augmentée sur une table.

En ligne : https://mont-saint-michel-ar.baba025.workers.dev

## Contenu

| Fichier | Rôle |
|---|---|
| `wrangler.jsonc` | Configuration Cloudflare : sert le dossier `site/` tel quel, sans étape de construction |
| `site/index.html` | La page (visionneuse, vues prédéfinies, bouton de réalité augmentée) |
| `site/mont.glb` | La maquette pour l’affichage à l’écran et pour Android, compressée en Draco (13 Mo) |
| `site/mont.usdz` | La même maquette pour la réalité augmentée d’iOS, AR Quick Look (24,6 Mio) |
| `site/poster.webp` | Image affichée pendant le chargement |
| `site/draco/` | Décodeur Draco (Google, licence Apache 2.0), servi par le site |
| `site/_headers` | Types MIME des fichiers 3D |

Cloudflare refuse tout fichier de plus de 25 Mio : les deux maquettes ont été construites pour rester dessous.

## Mise en ligne

- Avec Git (en place) : le Worker `mont-saint-michel-ar` est relié à la branche `web-cloudflare` de ce dépôt. Commande de déploiement : `npx wrangler deploy`. Chaque poussée sur la branche republie le site ; les autres branches ne déclenchent rien.
- À la main : `npx wrangler deploy` depuis ce dossier, sur une machine où Wrangler est connecté au compte.

## Utilisation sur iPhone

1. Ouvrir l’adresse du site dans Safari.
2. Toucher « Poser sur ma table », viser la table et déplacer doucement le téléphone jusqu’à ce que la maquette apparaisse.
3. Tourner autour, s’approcher, pincer pour agrandir, faire pivoter avec deux doigts.

La maquette arrive à l’échelle 1:666, soit un socle de 60 cm de diamètre.

## La maquette

Dérivée du master Blender `Mont-Saint-Michel-Master.blend` (scène « 00 • Le Mont • master ») : enveloppe extérieure de 600 000 triangles, textures cuites depuis les matériaux du master, occlusion ambiante incluse. Les intérieurs ne sont pas embarqués.

## Crédits et licences

Maquette : projet Mont-Saint-Michel 3D, bdubois-builds, CC BY 4.0.
Sources : *Le Mont Saint Michel*, Drones-Center pour le Centre des monuments nationaux, 2022, CC BY 4.0 ; © IGN, LiDAR HD, Licence Ouverte 2.0 ; © les contributeurs d’OpenStreetMap, ODbL ; textures Poly Haven, CC0.
Visionneuse `<model-viewer>` 4.0.0 (Google, licence Apache 2.0), chargée depuis le CDN jsDelivr.
