# La Merveille : faces extérieures (nord surtout), contreforts, jardins

`abbaye/exterieur/merveille-faces` — verdict de couverture : **BON** (lacune connue du modèle)

Bâtiments de la Merveille (face nord sur la mer, faces est/ouest), contreforts, murs de soutènement, jardins de l'abbaye.

## Contenu par source

| Source | Images | Remarque |
|---|---:|---|
| Wikimedia Commons (CC) | 44 | dossier commons/ |
| Commons : images extraites de vidéos CC | 0 | dossier commons/ ; usage interne, non versionné |
| Panoramax (CC BY-SA) | 0 | dossier panoramax/ ; URL dans le manifest |
| Images de vidéos YouTube | 4 | dossier video/ ; **jamais versionnées**, URL + horodatage dans le manifest |

Photos exploitables (Commons + Panoramax, hors « à confirmer ») : **34** sur 44 ; incertaines : 10.

## 5 meilleures références

1. `commons/abbaye-exterieur-divers_002.jpg` — tag primaire, verifie a l'oeil, 70.6 Mpx
2. `commons/abbaye-exterieur-divers_009.jpg` — tag primaire, verifie a l'oeil, 50.0 Mpx, note : contreforts moussus vus d'en bas
3. `commons/abbaye-exterieur-divers_031.jpg` — tag primaire, verifie a l'oeil, 10.1 Mpx, prise de vue depuis le SO (GPS, 88 m)
4. `commons/abbaye-exterieur-divers_037.jpg` — tag primaire, verifie a l'oeil, 6.1 Mpx, prise de vue depuis le NE (GPS, 63 m)
5. `commons/abbaye-exterieur-divers_059.jpg` — tag primaire, verifie a l'oeil, 24.0 Mpx, prise de vue depuis le N (GPS, 284 m), note : tour jaune ; a confirmer

_Sélection automatique (rôle, confiance du classement, résolution, cap/GPS, netteté) puis vérifiée sur la planche ; à revalider à l'œil avant de s'y fier._

## Directions couvertes / manquantes

Secteur de la caméra par rapport au Mont (GPS Commons/Panoramax, caméra à plus de 60 m du centre ; indicatif, GPS à ±10–50 m) : N:1, NE:1, SE:2, SO:2

Images vidéo (4) : orientation inconnue, déduite à l'œil ; voir la colonne flag du manifest.

**Secteurs sans photo GPS : E, S, O, NO**

## Problèmes connus du modèle pour cette partie

Murs trop plats et lisses en contre-plongée, maçonnerie trop claire (vues basse_sud_rocher, basse_nord_baie) ; bois de l'abbaye absent.

## Comparaisons déjà dans le dépôt

- branche `references/photo-benchmark` : `Traverse/References/photos/benchmark/pairs/21_merveille_ext-nord.jpg` (planche réf. / rendu)
- branche `references/photo-benchmark` : `Traverse/References/photos/benchmark/renders/merveille_ext-nord_model10.jpg` (planche réf. / rendu)
- branche `references/photo-benchmark` : `Traverse/References/photos/benchmark/renders/ext_nord_pleine-mer.jpg` (planche réf. / rendu)

## LiDAR / relevé

Source : LiDAR HD IGN, dalle 0367-6847 (mission 25LHDEE, 4 mars 2026, Licence Ouverte 2.0), 14,8 M de points, reprojetée dans le repère Blender (origine L93 367 760 / 6 846 810 ; Z NGF-IGN69). Aérien : 12–40 pts/m² sur les toits, mais seulement ~0,5–2 pts/m² sur les murs verticaux. Zone la mieux couverte par le LiDAR : ≈40 pts/m² (plusieurs bandes de vol). Vue de dessus : emprise de la Merveille, cour et toits nets, sommet des toits 92,8 m NGF. Mur nord : 5 345 points verticaux pour ≈65×40 m (≈2,1 pts/m²) ; la coupe nord-sud montre le profil en gradins du mur et des contreforts de ≈92 m (toit) jusqu'à ≈50 m (rocher), puis le rocher qui plonge. Trous : la végétation haute (≈95 000 pts) masque le pied du mur et le rocher ; pas de détail de baies. Figure : lidar/lidar_merveille-face-nord.png

![lidar_merveille-face-nord.png](lidar/lidar_merveille-face-nord.png)

## Images à confirmer (14)

- `commons/abbaye-exterieur-divers_001.jpg` : Dortoir (titre) - mur a porte cintree ; face a confirmer
- `commons/abbaye-exterieur-divers_010.jpg` : a confirmer
- `commons/abbaye-exterieur-divers_011.jpg` : passerelle entre contreforts, a confirmer
- `commons/abbaye-exterieur-divers_021.jpg` : rocher + mur ; secteur a confirmer
- `commons/abbaye-exterieur-divers_027.jpg` : mur sur rocher + escalier ; a confirmer
- `commons/abbaye-exterieur-divers_029.jpg` : a confirmer
- `commons/abbaye-exterieur-divers_038.jpg` : a confirmer
- `commons/abbaye-exterieur-divers_041.jpg` : batiment a fenetres romanes ; logis/Aquilon ? a confirmer
- `commons/abbaye-exterieur-divers_059.jpg` : tour jaune ; a confirmer
- `commons/abbaye-exterieur-divers_066.jpg` : a confirmer
- `video/gopro_00584.jpg` : batiments/murs sous l'abbaye ; a confirmer
- `video/gopro_00968.jpg` : cour vue d'en haut ; a confirmer
- `video/ovri_21822.jpg` : contreforts vus d'en bas ; a confirmer
- `video/ovri_21884.jpg` : contreforts vus d'en bas ; a confirmer

## Fichiers

- `contact_sheet.jpg` : 36 meilleures images, toutes sources (usage local ; contient des images YouTube). `contact_sheet_cc.jpg` : même planche sans YouTube (versionnée). Légende : numéro, C=Commons, Cv=Commons-vidéo, P=Panoramax, V=YouTube, * = rôle secondaire, ? = à confirmer.
- `manifest_partie.csv` : une ligne par image (licence, URL, horodatage).
- Les fichiers de commons/, panoramax/, video/ sont des liens physiques vers les originaux (pas de copie).
