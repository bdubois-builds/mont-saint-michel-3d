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
