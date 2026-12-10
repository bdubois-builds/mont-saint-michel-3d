# Vues aériennes et de drone

`site/vues-aeriennes` — verdict de couverture : **PARTIEL**

Photos aériennes et images de drone : plan de masse, toits, flancs.

## Contenu par source

| Source | Images | Remarque |
|---|---:|---|
| Wikimedia Commons (CC) | 11 | dossier commons/ |
| Commons : images extraites de vidéos CC | 7 | dossier commons/ ; usage interne, non versionné |
| Panoramax (CC BY-SA) | 0 | dossier panoramax/ ; URL dans le manifest |
| Images de vidéos YouTube | 25 | dossier video/ ; **jamais versionnées**, URL + horodatage dans le manifest |

Photos exploitables (Commons + Panoramax, hors « à confirmer ») : **11** sur 11 ; incertaines : 0.

## 5 meilleures références

1. `commons/depuis-SE/aerien_010.jpg` — tag primaire, tag du manifest, 17.9 Mpx, cap NW, prise de vue depuis le SE (GPS, 553 m)
2. `commons/depuis-E/aerien_001.jpg` — tag primaire, tag du manifest, 29.1 Mpx, prise de vue depuis le E (GPS, 339 m)
3. `commons/depuis-SE/aerien_004.jpg` — tag primaire, tag du manifest, 9.0 Mpx, prise de vue depuis le SE (GPS, 328 m)
4. `commons/secteur-inconnu/aerien_018.jpg` — tag primaire, tag du manifest, 22.4 Mpx
5. `commons/secteur-inconnu/aerien_002.jpg` — tag primaire, tag du manifest, 17.0 Mpx

_Sélection automatique (rôle, confiance du classement, résolution, cap/GPS, netteté) puis vérifiée sur la planche ; à revalider à l'œil avant de s'y fier._

## Directions couvertes / manquantes

Secteur de la caméra par rapport au Mont (GPS Commons/Panoramax, caméra à plus de 60 m du centre ; indicatif, GPS à ±10–50 m) : E:1, SE:2, S:1

Caps EXIF connus : NW:1

Images vidéo (25) : orientation inconnue, déduite à l'œil ; voir la colonne flag du manifest.

**Secteurs sans photo GPS : N, NE, SO, O, NO**

## Problèmes connus du modèle pour cette partie

Plus de vues aériennes nécessaires (18 photos seulement).

## LiDAR / relevé

Source : LiDAR HD IGN, dalle 0367-6847 (mission 25LHDEE, 4 mars 2026, Licence Ouverte 2.0), 14,8 M de points, reprojetée dans le repère Blender (origine L93 367 760 / 6 846 810 ; Z NGF-IGN69). Aérien : 12–40 pts/m² sur les toits, mais seulement ~0,5–2 pts/m² sur les murs verticaux. Vue d'ensemble au sommet maximal (0,5 m) : lidar/lidar_overview_topdown.png. La tuile couvre tout le Mont ; elle s'arrête à y≈190 m au nord et x≈240 m à l'est (repère Blender). Utile pour recaler emprises, tours (Gabriel à (−117 ; −49), Boucle (128 ; 36), Basse (135 ; −33), Liberté (112 ; −93), Roy (42 ; −120), Nord (77 ; 81)) et la silhouette du rocher.

![lidar_overview_topdown.png](lidar/lidar_overview_topdown.png)

<!-- PLANS-BEGIN -->
## Plans, coupes, élévations et autres sources (sources complémentaires)

1 document(s), dont 1 en rôle primaire. Dossier `plans/` (liens physiques vers `_plans_store/`). Échelle : les planches de Corroyer portent une échelle graphique (barre en mètres) imprimée ; rien n est recalé ici, mesure sur la barre avant de t en servir et recoupe avec le LiDAR pour les hauteurs.

| Réf. | Type | Rôle | Source | Titre | Fichier | Licence |
|---|---|---|---|---|---|---|
| Corroyer fig. 14 | plan | primaire | corroyer-1877 | Corroyer 1877, fig. 14 : Plan général (carte) du Mont Saint-Michel, coloré par époques | plans/corroyer1877_fig14_plan-general-carte-du-mont-saint-michel-colore-p.jpg | Domaine public (publié en 1877, auteur mort en 1904) |
<!-- PLANS-END -->

## Fichiers

- `contact_sheet.jpg` : 36 meilleures images, toutes sources (usage local ; contient des images YouTube). `contact_sheet_cc.jpg` : même planche sans YouTube (versionnée). Légende : numéro, C=Commons, Cv=Commons-vidéo, P=Panoramax, V=YouTube, * = rôle secondaire, ? = à confirmer.
- `manifest_partie.csv` : une ligne par image (licence, URL, horodatage).
- Les fichiers de commons/, panoramax/, video/ sont des liens physiques vers les originaux (pas de copie).
