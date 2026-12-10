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
