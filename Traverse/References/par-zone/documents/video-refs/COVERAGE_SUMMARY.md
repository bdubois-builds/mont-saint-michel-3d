# Mont-Saint-Michel — couverture des références et déblocage par vidéo (9 déc. 2026)

The frames are third-party YouTube material (copyright of their authors). They are in this repository because Baptiste reported that each channel agreed to the use of its video for this project. Credit each frame to its channel, with the video URL and timestamp in frames.csv.

Files: `frames.csv` (every kept frame: video, URL, timestamp, sharpness), `sheet_<zone>.jpg` (one contact sheet per zone, label = video key + mm:ss), one folder per zone with full-size 1080p frames (369 frames, 13 zones). Original downloads (≤1080p) are in `_dl/`, candidate frames in `work/`.

## 1. Existing references (what we had)
- 1 560 Commons photos in `/workspace/msm-references` (manifest.csv; 611 geolocated, only 143 with a camera heading; 89 frames from 2 old Commons videos).
- 91 Panoramax views (of 344 found; 203 from thosam's GoPro walk of 14 Jul 2024, bay → Grand Degré) used in branch `rue-fidelite-photos` (Traverse/Construction/Rue). They stop at the Grand Degré: no abbey, no rampart walk, almost nothing in the lanes or on the west slope.
- 19-view 360° orbit comparisons + 8 fix triptychs in `Traverse/References/photos/benchmark` (PR #1/#2/#3).
- Model zones (zones.py): Village, Fondations, Terrasse, Abbatiale, Merveille, Seuils, Montée (+ the Rue branch add-ons: entrée, haut de la rue, remparts, venelles, versant ouest, silhouette, maisons, avancée, fanils, abbaye, poulain, intérieurs).

## 2. Coverage table (photos before video)
Legend: WELL = ≥25 usable photos and several angles; PARTIAL = some photos but angles/parts missing; NONE = 0–2 photos.

| Zone | Photos | Verdict | Comment |
|---|---:|---|---|
| Abbey N face / Merveille exterior | 22 (95 % ≥3000 px, 0 GPS, 0 heading) | PARTIAL | Only distant/straight-on shots of the wall; no oblique views, no base. |
| North gable (pignon nord, rose), north nave flank | ~2 | NONE | Only seen small in far bay photos. |
| South face of nave + south transept | ~15 in "fleche/chevet" + far bay shots | PARTIAL | Silhouette OK, details (tower base, stair turret, nave flank) missing. |
| East end: chevet, flying buttresses | 33 (+~36 tagged chevet) | WELL | |
| Spire / Archangel | ~56 | WELL | Height verified vs Dupont survey. |
| **Stair turret (tourelle d'escalier, SW tower corner)** | **0** | **NONE** | Not named in any of the 1 560 photos. |
| Transept (arms, gables) | ~8 | PARTIAL | |
| West façade + west terrace | 67 | WELL | |
| Abbey roofs / aerial views | 18 (only 33 % ≥3000 px) | PARTIAL | |
| Interiors: nave/choir (93), cloister (90), refectory (39), Salle des Chevaliers (35), Salle des Hôtes (35), Gros Piliers (33) | 325 | WELL | |
| Other crypts / rooms (N.-D.-sous-Terre, St-Martin, promenoir, grande roue, aumônerie…) | 92 | PARTIAL | Out of the model's walk path. |
| Dortoir, Salle des maquettes, church thresholds (seuils) | 1 / 0 / 2 | NONE | |
| Ramparts: Tour Boucle 18, Gabriel 18, Reine 10, Nord 10 | 56 | WELL / PARTIAL | |
| Ramparts: Liberté 3, Basse 2, Roy 2, Arcade 4, Denis 0 | 11 | NONE–weak | |
| Chemin de ronde / ramparts walk | 60 (+6 views to the bay) | PARTIAL | Stairs and upper path continuity unseen. |
| Grande Rue + houses | 152 (49 % GPS) | WELL (street level) | Upper floors s=73–150 m invisible from street (RELEVE.md). Ruelle des Cocus: 0. |
| Side lanes / stairs (Chemin des Monts, Chemin des Remparts) | ~12 "à confirmer" + 5 | NONE–PARTIAL | Not named in photos. |
| Gates (Avancée, Boulevard, Roy) | 51 (Boulevard 2) | WELL / PARTIAL | |
| Châtelet, Grand Degré | 64 | WELL | |
| Parish church Saint-Pierre + cemetery | 86 | WELL | |
| Gardens | 38 | PARTIAL | |
| North wood / rock faces | 0 tagged | NONE | Nothing north of the abbey except distant bay views (9 from N/W). |
| Base, strand, causeway/footbridge | 203 + 53 + 14 | WELL (south) / PARTIAL (N/W) | Most are from the south. |

## 3. Videos used (YouTube, downloaded ≤1080p)
| Key | Title | URL | Used for |
|---|---|---|---|
| gopro | GoPro Awards: Medieval Castle FPV through Mont Saint-Michel (2:11) | https://www.youtube.com/watch?v=wk9quCrd-bw | chevet, stair turret, flying buttresses, rooftops, lanes, rampart stairs (fisheye) |
| dsnap | Le Mont Saint Michel – Drone Autel Evo Lite+ 6K (Drone Snap, 4:50) | https://www.youtube.com/watch?v=WWkf0dmyxYg | abbey church from S/W/E at close range, roofs, village from above |
| wanaii | Mont Saint Michel from a drone (Wanaii films, 2:42) | https://www.youtube.com/watch?v=-rhtVj0gJMU | chevet/tower close passes, ramparts and houses on the sea side |
| mti | Mont Saint Michel 4K Drone Footage (MTI Aerials, 6:30) | https://www.youtube.com/watch?v=_Y_Ybz7c_ew | village + ramparts oblique, abbey from above (mostly fog) |
| hobby | Mont-Saint-Michel Abbey Drone 4k (The Hobby Traveler, 1:47) | https://www.youtube.com/watch?v=49wPpEXLHDw | causeway approach, south rampart foot |
| mb10 | Mont Saint-Michel Summer Walk – Grande Rue 4K 60fps (A walk around the world, 11:05) | https://www.youtube.com/watch?v=mB10pZdzfh0 | stairs, ramparts path, upper lanes |
| qfp2 | Exploring Mont Saint-Michel – Abbey tour, village & ramparts (4K) (Travel Diary of a Fighting Couple, 10:04; burned-in captions) | https://www.youtube.com/watch?v=Qfp2_KpBRwA | ramparts, Grande Rue, church, cloister, crypts, west terrace |
| h6zp | Mont Saint-Michel 4K Walking Tour with History (Unseenstreets4k, 49:26) | https://www.youtube.com/watch?v=h6ZPxD05FQA | causeway, Grande Rue, stairs/ramparts, Grand Degré, church, cloister, refectory, crypts |
| ovri | LE MONT-SAINT-MICHEL ET SON ABBAYE Balade Immersive en 4K (esitnah, 45:15, GoPro-style wide) | https://www.youtube.com/watch?v=OvRIb9HaPqo | gates, Grande Rue, Grand Degré, terrace, church, cloister, crypts, outer path at the foot of the Merveille |

## 4. Unlocked zones (contact sheets)
| # | Zone | Frames | Sheet | Unlocks |
|---|---|---:|---|---|
| 01 | Church exterior: chevet, transept, tower base, **stair turret**, buttresses | 22 | sheet_01_abbatiale-chevet-tourelle-transept.jpg | the stair turret from 3 sides (gopro 0:58–1:04, dsnap 1:36–1:50), tower registers, transept roofs |
| 02 | Abbey roofs, top-down + high oblique | 12 | sheet_02_abbaye-toitures-vue-haute.jpg | nave/transept roof layout, Merveille courtyard from above (gopro 1:37) |
| 03 | Village aerials + outer ramparts | 27 | sheet_03_village-aerien-remparts-exterieurs.jpg | roofs/upper floors of the village, rampart walls from outside, east/north-east bastions |
| 04 | Ramparts walk, stairs, upper path | 48 | sheet_04_remparts-chemin-de-ronde-escaliers.jpg | chemin de ronde, stairs, towers from the walk |
| 05 | Grande Rue | 44 | sheet_05_grande-rue.jpg | facades along the whole street (floors 1–2) |
| 06 | Grand Degré, Châtelet, gates | 26 | sheet_06_grand-degre-chatelet-portes.jpg | access sequence to the abbey |
| 07 | Saint-Pierre, upper lanes, rock walls | 22 | sheet_07_saint-pierre-ruelles-hautes-rocher.jpg | lanes behind the Grande Rue, retaining walls |
| 08 | West terrace + west façade | 20 | sheet_08_terrasse-ouest-facade.jpg | façade at eye level (more angles) |
| 09 | Church interior | 35 | sheet_09_interieur-abbatiale.jpg | nave, choir, transept (video, no tripod) |
| 10 | Cloister, refectory, rooms of the Merveille | 33 | sheet_10_interieur-merveille-cloitre-refectoire-salles.jpg | |
| 11 | Crypts, low rooms, great wheel | 30 | sheet_11_cryptes-salles-basses-grande-roue.jpg | |
| 12 | Causeway approach and south base | 23 | sheet_12_chaussee-approche-base.jpg | |
| 13 | Outer path / foot of the Merveille (direction to be confirmed) | 27 | sheet_13_nord-merveille-pied-sentier-exterieur.jpg | outer wall + gardens + base of the Merveille buttresses |

## 5. Limits
- Video frames are reference only; fisheye (GoPro/esitnah) distorts edges, not usable for photogrammetry or exact measurements. Drone Snap is strongly colour-graded (orange/teal): use for geometry, not colour. Wanaii/MTI are fog/low contrast in places.
- Several drone clips show scaffolding on part of the choir (restoration works), and a temporary white-horse art installation on the west terrace; do not model them.
- Exact orientation/location of frames is by eye only (no GPS). Zone 13 and some drone views (north vs east) need checking against the model with camera matching before use.
- Interiors: video frames are dim/noisy, people in frame; they help for proportions, not for stone textures. Photos stay better.
- Still missing: the north gable and north nave flank at close range, the north wood/rock faces, Tour Denis / Liberté / Basse / Roy close-ups, Ruelle des Cocus by name, thresholds (seuils), Salle des maquettes, dortoir; the Merveille north face remains seen only obliquely.

## 6. Complément du 17 déc. 2026 : nouvelles vidéos pour les zones lacunaires

16 images nouvelles (27 lignes, une image pouvant servir à plusieurs parties), tirées de 6 vidéos YouTube. Les images sont rangées dans le dossier `video/` de chaque partie de `par-zone`, sur le disque seulement : **elles ne sont pas versionnées**. `frames.csv` reçoit trois colonnes, `channel`, `channel_url` et `cleared` (yes/no) ; les 369 lignes d'origine gardent leur contenu, avec `cleared = yes`. Les manifestes de chaque partie et le manifeste global reçoivent une ligne par image, avec l'URL et l'horodatage.

### Vidéos utilisées
| Vidéo | Chaîne | URL | Cleared | Images gardées |
|---|---|---|---|---|
| Mont Saint Michel Drone | Wanaii films | https://www.youtube.com/watch?v=iunx7YrYKek | yes (chaîne déjà approuvée) | 2 |
| Mont Saint Michel "confinement" Lockdown 2020 from the drone. | Wanaii films | https://www.youtube.com/watch?v=dyyvHz1UdOM | yes (chaîne déjà approuvée) | 2 |
| Mont Saint Michel Walk - World Heritage Sites (4K 60fps) | A walk around the world | https://www.youtube.com/watch?v=rkecNF7mSlM | yes (chaîne déjà approuvée) | 4 |
| Entreprise drone France - Mont St Michel Drone | Michael GISSELERE | https://www.youtube.com/watch?v=mkwLrcguh-I | **no : new channel, not yet cleared** | 6 |
| Inside Mont Saint-Michel's Abbey — Medieval Monastery with Hidden Rooms (4K) | Haswell Travelled | https://www.youtube.com/watch?v=je5H4lAjGsI | **no : new channel, not yet cleared** | 2 |

Autres vidéos téléchargées et examinées, sans image retenue (doublons, plans trop lointains, logos, étalonnage fort ou intérieurs déjà bien couverts) : Wanaii films `J914HZgZJR4` ; A walk around the world `s3aqcPtH8yk` ; TRIBESMEN.STUDIOS `p1dhjrectJA` ; LET'S FLY ! `Z9C-CQcOOhY` ; GOTHICA `eEnNaOOyPOM` ; Mathieu Rivrin `fAs3KZ__Tg4` ; Jim-Prod `hd1-lKKtDco`. `NTK86SCh-NE` (Villages et van) n'a pas été téléchargée en entier.

### Images vidéo par partie, avant / après
| Partie | Vidéo avant | Ajoutées | Vidéo après | Ce que montrent les nouvelles images |
|---|---:|---:|---:|---|
| abbaye/exterieur/pignon-nord | 2 | 5 | 7 | pignon à rose vu de près en drone (iunx 0:28, 0:33) ; pignon et flanc nord (mkw 0:44, 0:48) ; pignon au fond derrière la Merveille (mkw 0:52) |
| abbaye/exterieur/nef-flancs | 12 | 2 | 14 | flanc nord de la nef et arcs-boutants depuis le nord-est (mkw 0:44, 0:48), rôle secondaire |
| abbaye/exterieur/merveille-faces | 4 | 4 | 8 | contreforts de la Merveille côté nord, vue rapprochée (mkw 0:50, 0:52) ; Merveille et bâtiments nord en oblique (dyyv 2:36, 2:44) |
| site/bois-nord-rochers | 9 | 3 | 12 | bois du nord et rochers vus de la grève (mkw 0:58, 1:00) ; sentier du bois au pied des contreforts (je5 6:08) |
| remparts/tour-du-roi | 0 | 4 | 4 | tour du Roy depuis la grève (rk 5:18, 5:50) ; partielle à 5:06 et 5:09 |
| remparts/tour-de-l-arcade | 0 | 4 | 4 | tour de l'Arcade, toit conique et cheminées (rk 5:06, 5:09, 5:18, 5:50) |
| remparts/tour-de-la-liberte | 0 | 2 | 2 | tour ronde à mâchicoulis au bout de la courtine (rk 5:06, 5:09) ; identification par position, à confirmer |
| remparts/tour-denis | 0 | 2 | 2 | courtine entre l'Arcade et la Liberté, emplacement de la tour démolie en 1732 (rk 5:06, 5:09) ; la tour elle-même n'existe plus |
| remparts/tour-basse | 0 | 0 | 0 | aucune vue sûre trouvée |
| abbaye/interieur/grande-roue-poulain | 8 | 1 | 9 | grande roue (je5 4:32) |

### État des lacunes
- **Pignon nord / flanc nord** : mieux couvert (2 → 7 images vidéo, dont 2 vues rapprochées du pignon à rose). Le côté exact (nord ou sud) des vues iunx reste à confirmer.
- **Faces de la Merveille côté nord** : mieux couvert (4 → 8). Les vues rapprochées mkw montrent les contreforts, mais de biais et d'en haut ; une vue de face, de front et depuis le pied manque toujours.
- **Bois du nord et rochers** : un peu mieux (9 → 12), mais les vues de la grève sont douces et lointaines.
- **Tour du Roy** et **tour de l'Arcade** : premières images vidéo, vues depuis la grève (0 → 4 chacune).
- **Tour de la Liberté** : 0 → 2, petite dans l'image et identification à confirmer. Encore mince.
- **Tour Denis** : démolie en 1732 ; seules la courtine et l'emplacement peuvent être montrés. Pas de vue de la tour possible.
- **Tour Basse** : toujours rien de sûr (0 image vidéo). Lacune restante.
- **Intérieurs peu documentés** (transept/croisée, cryptes, cachots, etc.) : pas de nouvelle image utile ; les intérieurs filmés étaient sombres ou déjà bien couverts.

<!-- VILLAGE-20261217-START -->
## 7. Complément du 17 déc. 2026 : passe « village et ruelles » (photos)

404 photos de rue et de façades ajoutées au village et à ses abords, depuis Wikimedia Commons (288) et Panoramax (116), rangées par sous-zone (sous-dossiers de `commons/` et `panoramax/`). Détail par partie dans `INDEX.md`, section « passe village et ruelles ».

| Partie | Photos avant | Ajoutées | Photos après |
|---|---:|---:|---:|
| village/grande-rue | 180 | 132 | 312 |
| village/ruelles-escaliers | 5 | 57 | 62 |
| village/saint-pierre-cimetiere | 86 | 36 | 122 |
| village/maisons-remarquables | 43 | 83 | 126 |
| village/toits-du-bourg | 12 | 63 | 75 |
| village/jardins | 41 | 3 | 44 |
| village/chapelle-saint-aubert | 25 | 0 | 25 |
| portes-chatelet-grand-degre/avancee-boulevard | 49 | 3 | 52 |
| portes-chatelet-grand-degre/porte-du-roy | 17 | 15 | 32 |
| remparts/chemin-de-ronde | 81 | 12 | 93 |

Vidéos : `s3aqcPtH8yk` et `5EMjtOt5qd8` (A walk around the world, chaîne approuvée) et `P5NASyRh_O4` (Haswell Travelled, **cleared=no**) ont été téléchargées et découpées (1 image / 2 s) hors du dépôt, mais pas encore triées : aucune image vidéo du village ajoutée, `frames.csv` inchangé.

Encore mince : ruelle des Cocus (2), venelle de Mal Clos (1), ruelle des Pieds Rouges (0), escalier de la Poste (0 vue de l’escalier lui-même), escalier de la tour de la Liberté (2), Logis Tiphaine extérieur (1), Maison de l’Artichaut (1), jardins (+3).
<!-- VILLAGE-20261217-END -->

<!-- PASSE2-20261217-START -->
## Village : tri des images de vidéos (17 déc. 2026, 2e passe)

| Vidéo | Chaîne | Cleared | Images gardées |
|---|---|---|---|
| https://www.youtube.com/watch?v=P5NASyRh_O4 | Haswell Travelled | **no** | 43 |
| https://www.youtube.com/watch?v=5EMjtOt5qd8 | A walk around the world | yes | 2 |
| https://www.youtube.com/watch?v=s3aqcPtH8yk | A walk around the world | yes | 3 |

| Zone | cleared=yes | cleared=no |
|---|---:|---:|
| remparts/chemin-de-ronde | 0 | 4 |
| remparts/enceinte-fanils | 3 | 3 |
| remparts/tour-de-l-arcade | 0 | 1 |
| site/bois-nord-rochers | 2 | 0 |
| village/grande-rue | 0 | 3 |
| village/jardins | 0 | 8 |
| village/maisons-remarquables | 0 | 1 |
| village/ruelles-escaliers | 0 | 9 |
| village/saint-pierre-cimetiere | 0 | 5 |
| village/toits-du-bourg | 0 | 9 |

Les images restent dans les dossiers `video/` sur le disque, hors du dépôt. `frames.csv` ne donne pour elles que l’URL, l’horodatage, la zone, la description, la chaîne, `channel_url` et `cleared`. Horodatage à ±1 s (découpe 1 image / 2 s).
<!-- PASSE2-20261217-END -->
