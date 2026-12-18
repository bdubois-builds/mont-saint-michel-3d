# Ruelles, venelles et escaliers

`village/ruelles-escaliers` — verdict de couverture : **PARTIEL** (lacune connue du modèle)

Venelles, Chemin des Remparts, escaliers du bourg, murs de soutènement, ruelle des Cocus (aucune photo nommée).

## Contenu par source

| Source | Images | Remarque |
|---|---:|---|
| Wikimedia Commons (CC) | 4 | dossier commons/ |
| Commons : images extraites de vidéos CC | 12 | dossier commons/ ; usage interne, non versionné |
| Panoramax (CC BY-SA) | 1 | dossier panoramax/ ; URL dans le manifest |
| Images de vidéos YouTube | 62 | dossier video/ ; **jamais versionnées**, URL + horodatage dans le manifest |

Photos exploitables (Commons + Panoramax, hors « à confirmer ») : **5** sur 5 ; incertaines : 0.

## 5 meilleures références

1. `commons/village-grande-rue_057.jpg` — tag primaire, titre/description, 13.8 Mpx, cap NW, prise de vue depuis le SE (GPS, 127 m)
2. `commons/village-grande-rue_094.jpg` — tag primaire, titre/description, 13.8 Mpx, cap NW, prise de vue depuis le SE (GPS, 123 m)
3. `commons/village-grande-rue_027.jpg` — tag primaire, titre/description, 12.0 Mpx, prise de vue depuis le NE (GPS, 106 m)
4. `commons/village-grande-rue_019.jpg` — tag primaire, titre/description, 24.0 Mpx
5. `panoramax/panoramax_t1_b3eeeb10.jpg` — tag primaire, tag du manifest, vue de rue Panoramax CC BY-SA

_Sélection automatique (rôle, confiance du classement, résolution, cap/GPS, netteté) puis vérifiée sur la planche ; à revalider à l'œil avant de s'y fier._

## Directions couvertes / manquantes

Secteur de la caméra par rapport au Mont (GPS Commons/Panoramax, caméra à plus de 60 m du centre ; indicatif, GPS à ±10–50 m) : NE:1, SE:2

Caps EXIF connus : NW:2

Images vidéo (62) : orientation inconnue, déduite à l'œil ; voir la colonne flag du manifest.

**Secteurs sans photo GPS : N, E, S, SO, O, NO**

## Problèmes connus du modèle pour cette partie

Venelles presque sans photos ; reliefs d'encadrements réduits dans la ruelle des Cocus ; mains courantes des venelles : une trop courte non construite.

## Comparaisons déjà dans le dépôt

- branche `rue-fidelite-photos` : `Traverse/Controle/Rue/venelles-avant-apres.jpg`
- branche `rue-fidelite-photos` : `Traverse/Construction/Rue/zones/venelles/RAPPORT.md`

## LiDAR / relevé

Source : LiDAR HD IGN, dalle 0367-6847 (mission 25LHDEE, 4 mars 2026, Licence Ouverte 2.0), 14,8 M de points, reprojetée dans le repère Blender (origine L93 367 760 / 6 846 810 ; Z NGF-IGN69). Aérien : 12–40 pts/m² sur les toits, mais seulement ~0,5–2 pts/m² sur les murs verticaux. Ruelles et escaliers : le sol n'est visible que là où la ruelle est découverte. Part des centres de voies avec au moins un point de sol classé : Escalier de la Poste 89 %, Ruelle des Cocus 80 % (médiane 8 pts de sol à moins de 1,5 m), Escalier du Gué 78 %, Grand Degré 80 %, Truie qui File 94 %, **mais Chemin des Remparts 31 %, Ruelle de l'Église 29 %, Ruelle du Cimetière 40 %, Escalier de la Tour de la Liberté 20 %** (voies sous porches, murs, arbres). Les marches individuelles ne sont pas résolues. Données : tools/lidar/metrics_lanes.json. Figure : lidar/lidar_ruelles-escaliers.png

![lidar_ruelles-escaliers.png](lidar/lidar_ruelles-escaliers.png)

## Images à confirmer (23)

- `commons/village-grande-rue_029.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_030.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_031.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_032.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_033.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_034.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_035.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_036.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_037.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_038.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_039.jpg` : emplacement exact a confirmer
- `commons/village-grande-rue_040.jpg` : emplacement exact a confirmer
- `video/mb10_05800.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_05900.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06000.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06100.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06200.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06312.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06400.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06500.jpg` : zone Saint-Pierre a confirmer
- `video/mb10_06608.jpg` : zone Saint-Pierre a confirmer
- `video/ovri_05408.jpg` : zone Saint-Pierre a confirmer
- `video/ovri_05558.jpg` : zone Saint-Pierre a confirmer

<!-- PLANS-BEGIN -->
## Plans, coupes, élévations et autres sources (sources complémentaires)

6 document(s), dont 3 en rôle primaire. Dossier `plans/` (liens physiques vers `_plans_store/`). Échelle : les planches de Corroyer portent une échelle graphique (barre en mètres) imprimée ; rien n est recalé ici, mesure sur la barre avant de t en servir et recoupe avec le LiDAR pour les hauteurs.

| Réf. | Type | Rôle | Source | Titre | Fichier | Licence |
|---|---|---|---|---|---|---|
| Commons : Plan-relief du Mont-Saint-Michel (avant 1691), dét | photo-maquette | primaire | commons-plans | Plan-relief du Mont-Saint-Michel (avant 1691), détail du bourg et des ruelles | plans/wc_010_plan-relief-du-mont-saint-michel-avant-1691.jpg | CC BY-SA 4.0 |
| Corroyer fig. 106 | vue | primaire | corroyer-1877 | Corroyer 1877, fig. 106 : Rue de la Ville (gravure) | plans/corroyer1877_fig106_rue-de-la-ville-gravure.jpg | Domaine public (publié en 1877, auteur mort en 1904) |
| Gout t.2 fig. 435 | photo | primaire | gout-1910 | La rue dite du Château en 1880 | plans/gout1910_v02_p329_la-rue-dite-du-chateau-en-1880.jpg | Domaine public (publié en 1910, auteur mort en 1923) |
| Commons : Plan-relief du Mont-Saint-Michel (avant 1691), dét | photo-maquette | secondaire | commons-plans | Plan-relief du Mont-Saint-Michel (avant 1691), détail des toits du bourg | plans/wc_009_plan-relief-du-mont-saint-michel-avant-1691.jpg | CC BY-SA 4.0 |
| Gout t.2 fig. 385 | vue | secondaire | gout-1910 | La rue en 1842, d'après une lithographie de Séchan | plans/gout1910_v02_p246_la-rue-en-1842-d-apres-une-lithographie-de-sec.jpg | Domaine public (publié en 1910, auteur mort en 1923) |
| Gout t.2 fig. 386 | photo | secondaire | gout-1910 | La rue en 1909 | plans/gout1910_v02_p247_la-rue-en-1909.jpg | Domaine public (publié en 1910, auteur mort en 1923) |
<!-- PLANS-END -->

## Fichiers

- `contact_sheet.jpg` : 36 meilleures images, toutes sources (usage local ; contient des images YouTube). `contact_sheet_cc.jpg` : même planche sans YouTube (versionnée). Légende : numéro, C=Commons, Cv=Commons-vidéo, P=Panoramax, V=YouTube, * = rôle secondaire, ? = à confirmer.
- `manifest_partie.csv` : une ligne par image (licence, URL, horodatage).
- Les fichiers de commons/, panoramax/, video/ sont des liens physiques vers les originaux (pas de copie).

<!-- AJOUT-20261216-PONT3-BEGIN -->
## Ajout du 16 décembre 2026 : gravures, dessins et photos anciennes de histoirepontorson.eu

4 image(s) ajoutée(s) à cette partie, indexée(s) dans manifest.csv et manifest_partie.csv :

| Rôle | Source | Titre | Fichier | Taille |
|---|---|---|---|---|
| primaire | pontorson-ad50 | Album photos familiaux Adrien Javary, Saint-Malo et le Mont-Saint-Michel [06] : tour et maisons du village (1875-1900) [1 Num 2009 / 69 à 127] | plans/ad50_1-num-2009-69-127_javary-saint-malo-06-tour-et-maisons.jpg | 2036×2863 |
| primaire | pontorson-ad50 | Album photos familiaux Adrien Javary, Saint-Malo et le Mont-Saint-Michel [07] : escalier sous voûte (1875-1900) [1 Num 2009 / 69 à 127] | plans/ad50_1-num-2009-69-127_javary-saint-malo-07-escalier-voute.jpg | 2000×3029 |
| primaire | pontorson-bnf | Mont-Saint-Michel – La fille devant une pompe à eau, photographie de presse, agence Rol (22/09/1922) [EI-13 (944)] | plans/bnf_ei-13-944_rol-1922-fille-pompe-a-eau.jpg | 5757×8180 |
| primaire | pontorson-ad50 | Une rue du Mont Saint-Michel (1872-1888) [28 Fi 181] | plans/ad50_28-fi-181_une-rue-du-mont.jpg | 2416×3250 |

Fichiers originaux sans suffixe, téléchargés depuis histoirepontorson.eu (reproductions de documents des Archives départementales de la Manche, de la BnF, des bibliothèques municipales de Grenoble, Rouen et du Havre, de l’IGN, des Archives nationales et d’une collection privée). Les conditions de réutilisation de ces reproductions n’ont pas été vérifiées. Trois images sont la même image qu’une image POP déjà présente, en plus haute définition : 1 Fi 5-523 (Bouet, extérieur de l’abside) pour AP07R06572 (508×750), 1 Fi 5-533 (côté Est) pour AP07R06365 (750×506) et 28 Fi 89 (terrasse de l’ouest) pour AP66N00024 (674×512). Sur la planche de Bouet 1 Fi 5-525, le dessin de droite est le même que AP07R06570 (541×750) ; le dessin de gauche (porte d’entrée de l’abbaye) est nouveau. Non ajoutés : 1 Fi 5-1215 (3820×2863), copie plus petite et coloriée de la gravure de Jollain 1 Fi 5-426 (7231×5540) ajoutée ici ; 1 Fi 6-544, image de confrérie de saint Michel terrassant le dragon, qui ne montre pas le monument ; 5 Fi 88, lithographie des « Vues pittoresques de la Manche » qui montre Pontorson et non le Mont.
<!-- AJOUT-20261216-PONT3-END -->

<!-- VILLAGE-20261217-START -->
## Ajout du 17 déc. 2026 (passe village)

57 photos ajoutées (20 Wikimedia Commons, 37 Panoramax), rangées par sous-zone : `chemin-des-remparts/` (15), `chemin-des-remparts-interieur/` (5), `escalier-tour-de-la-liberte/` (2), `escaliers-truie-qui-file/` (5), `impasse-tour-basse/` (4), `impasse-tour-boucle/` (3), `ruelle/` (6), `ruelle-des-cocus/` (2), `ruelles-non-nommees/` (9), `venelle-de-mal-clos/` (1), `venelle-du-tripot/` (5). Photos Commons + Panoramax : 5 → 62. Lignes marquées « ajout village 17/12/2026 » dans le manifest. Voir la section village de `INDEX.md`.
<!-- VILLAGE-20261217-END -->

<!-- PASSE2-20261217-START -->
## Complément du 17 déc. 2026 (2e passe)


Images de vidéos YouTube rangées dans `video/` (hors dépôt, jamais versionnées) : 9 (cleared=yes : 0, cleared=no : 9). URL, horodatage, chaîne et statut dans `documents/video-refs/frames.csv`.
<!-- PASSE2-20261217-END -->

<!-- PASSE3-20261217-START -->
## Complément du 17 déc. 2026 (3e passe) : vues vers le bas (type B)

1 photo Wikimedia Commons ajoutée dans `commons/vues-vers-le-bas/` : vue prise en hauteur, regardant vers le bas le long du chemin au pied du rempart. Aucune vue libre prise depuis un palier et regardant vers le bas des marches n'a été confirmée sur Commons, Panoramax ou POP lors de cette passe (les escaliers y sont photographiés en montée). Ligne marquée « ajout 3e passe 17/12/2026 (type B) » dans les manifests.

- `village/ruelles-escaliers/commons/vues-vers-le-bas/cc3_4278ce2836.jpg` : vue prise en hauteur, regardant vers le bas le long du chemin au pied du rempart : mur haut, végétation, promeneurs en contrebas (Wikimedia Commons, Kamel15, CC BY-SA 3.0)
<!-- PASSE3-20261217-END -->

<!-- PASSE5-20261218-BEGIN -->
## Complément du 18 déc. 2026 (5e passe)

**Ruelles nommées** : recherches sur Wikimedia Commons (recherches et géolocalisation), Panoramax (séquences du bourg) et POP Mémoire. Aucune photo libre nouvelle n'a pu être rattachée avec certitude à la ruelle des Cocus, à la venelle de Mal Clos, à la ruelle des Pieds Rouges ou à l'escalier de la Poste. Les vues Panoramax non encore utilisées sont surtout des devantures de boutiques de la Grande Rue.

**Vues vers le bas (type B)** : 1 photo Wikimedia Commons ajoutée dans `commons/vues-vers-le-bas/`.

- `village/ruelles-escaliers/commons/vues-vers-le-bas/cc5_2a9c88ff4f.jpg` : vue plongeante sur le Grand Degré le long de la muraille de l'abbaye, prise en hauteur depuis le chemin de ronde ou la terrasse : longue volée de marches, parapets, passage latéral et porche en haut des marches (Wikimedia Commons, « Le Mont-Saint-Michel entlang der Stadtmauer 08.jpg », Zairon, CC BY-SA 4.0, 1920×1340). Ce n'est pas une vue prise depuis un palier d'escalier.

Les autres clichés d'escaliers examinés (Grand Degré, escalier du chemin de ronde, escaliers de l'abbaye) sont pris en montée ou de côté. Aucune vue libre prise depuis un palier et regardant vers le bas des marches n'a été confirmée.
<!-- PASSE5-20261218-END -->
