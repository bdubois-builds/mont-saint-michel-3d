# BENCHMARK - comparer la maquette Blender aux photos de référence

Ce guide s'adresse à un agent (ou à une personne) qui doit comparer `Traverse/Traverse.blend` du dépôt `bdubois-builds/mont-saint-michel-3d` au jeu de photos de ce dossier, zone par zone.

## 1. Le jeu de données

- `images/<dossier>/<dossier>_NNN.jpg` (dans l'asset de release `msm-references-fullres.zip`, aperçus 800 px dans `previews/<dossier>/`) : 1 560 images, avec un dossier par emplacement. Elles proviennent de Wikimedia Commons, et 89 sont des images extraites de 2 vidéos Commons.
- `manifest.csv` / `manifest.json` : une ligne par image. Les champs principaux sont :
  - `location_slug`, `location` (la zone du modèle) et `sub_location` ;
  - `view_type` (interior / exterior / street-level / from-bay / aerial / detail / panorama / plan) ;
  - `camera_direction`, `viewpoint`, `gps`, `blender_x`, `blender_y` et `blender_cam_hint` ;
  - `time_of_day`, `tide_state` et `notable_features` ;
  - `source_url`, `author`, `license`, puis `video_url` et `video_timestamp` pour les images de vidéo.
- `contact_sheets/<dossier>.jpg` : une planche contact par emplacement. Le numéro affiché correspond au suffixe `_NNN` du fichier.
- `COVERAGE.md` : le nombre d'images par emplacement et les manques.

Fiabilité des étiquettes :
- `location_slug` et `sub_location` viennent de la catégorie Commons. Toutes les planches ont été relues visuellement et une centaine d'images ont été reclassées ou retirées.
- Les sous-emplacements marqués « à confirmer » ou « non précisé » restent incertains.
- `notable_features` est déduit des mots-clés du titre et de la description. Il peut contenir une fausse piste : il faut toujours regarder l'image.
- `tide_state` et `camera_direction` ne sont renseignés que lorsqu'une source le permet.

## 2. Le repère de la maquette (d'après le dépôt)

- 1 unité Blender = 1 m. X = Lambert-93 − 367 760, Y = Lambert-93 − 6 846 810, Z = altitude NGF-IGN69. +X pointe vers l'est et +Y vers le nord. La flèche de l'abbatiale est à environ 5 m de l'origine.
- Les champs `blender_x` / `blender_y` du manifeste convertissent le GPS des photos dans ce repère (WGS84 → Lambert-93 → décalage). Au-delà de 350 m, la position est fiable à quelques dizaines de mètres près. Sur le rocher, le GPS des téléphones est souvent faux de 10 à 30 m : ce n'est qu'un indice.
- Niveaux connus dans le dépôt (`Traverse/Sources.md`, `Documentation/*.md`, `Controle/Altitudes.txt`) :

| Repère | Z (m NGF) |
|---|---:|
| Parvis / terrasse de l'Ouest | 80,02 |
| Devant le portail occidental, sol de la nef, Saut-Gaultier | 80,08 |
| Galeries du cloître, réfectoire | 78,36 |
| Jardin du cloître | 78,81 |
| Crypte des Gros Piliers | 71,80 |
| Salle des Hôtes | 69,36 |
| Châtelet | 53,69 |

- Emprises utiles :
  - parvis : X −44 à −36, Y −7 à 6 ;
  - jardin du cloître : X −21 à −6, Y 26 à 33 ;
  - portail : X −39 à −36, Y −2 à 0,3.

## 3. Méthode pour chaque comparaison

1. **Choisir l'emplacement** et filtrer le manifeste, par exemple `location_slug == "merveille-cloitre"`. Privilégier les lignes `view_type` = interior/exterior, avec `gps` renseigné si possible. Pour vérifier la géométrie, éviter les vues `detail` et les vues très grand-angle.
2. **Choisir 3 à 6 vues de référence** qui couvrent des angles différents (axe, diagonale, contre-champ). Les planches contact aident à choisir vite.
3. **Placer la caméra Blender** :
   - Si `blender_cam_hint` donne une position lointaine, placer la caméra à ce X/Y, au sol + 1,6 m (ou plus haut pour un drone), et viser `(0, 0, 90)` ou l'élément visé.
   - Sinon, placer la caméra au point de vue décrit (voir le tableau ci-dessous), à hauteur d'œil (sol + 1,6 m).
   - Focale de départ : 24 à 28 mm en équivalent plein format pour les photos de téléphone, 16 à 20 mm pour les intérieurs très larges. Ajuster jusqu'à ce que 2 ou 3 arêtes verticales et une horizontale se superposent.
   - Dans Blender, charger la photo en image de fond de caméra (Camera > Background Images), à 50 % d'opacité.
4. **Rendre en Workbench** (mode solide, 1280×720 maximum, 2 threads, un rendu à la fois : tools/benchmark/run_batch.sh), au même rapport largeur/hauteur que la photo. Éviter EEVEE et Cycles, qui ont bloqué la machine de travail.
5. **Comparer** selon la grille de la section 5 et noter les écarts.
6. **Consigner** les résultats au format de `benchmark/benchmark_results.csv` (déjà rempli par un premier passage, voir `benchmark/BENCHMARK_RESULTS.md`). Ancien format proposé, avec les colonnes `reference_file, location_slug, blender_camera (x,y,z,rot,focale), check, verdict (ok / écart mineur / écart majeur / non comparable), ecart_estime, commentaire`.

## 4. Par emplacement

| Dossier | Zone du modèle | Vues à reproduire en priorité | Caméra Blender suggérée | Points à vérifier |
|---|---|---|---|---|
| `exterieur-vue-baie` | Extérieur (scan) | Vues lointaines géolocalisées depuis la passerelle (sud) et les herbus. Couchers de soleil à l'ouest. | Prendre le `blender_cam_hint`. Pour la passerelle : environ (0, −1500…−600, 8), en visant (0,0,90), focale 50 à 135 mm pour les vues au téléobjectif. | Silhouette générale et hauteur relative abbaye/rocher. Position de la flèche par rapport à la Merveille. Rythme des remparts au pied. Végétation du versant nord-ouest. |
| `aerien` | Extérieur (scan) | Vues obliques de drone (images vidéo de *Tellement Drone*, t = 40-138 s), vue zénithale. | Orbite de 300 à 500 m de rayon, à 120-200 m d'altitude (comme `drone-01` dans `Films/Atelier/Cameras-des-deux-films.blend`). | Emprise des toits du bourg, plan des terrasses, jardins, forme de l'abbaye vue d'en haut. Recalage contre l'orthophoto IGN. |
| `nuit` | Extérieur | Vues nocturnes depuis la passerelle. | Comme ci-dessus, avec un éclairage nocturne. | Seulement pour l'ambiance : position des projecteurs, des fenêtres éclairées et des lumières du bourg. La géométrie n'est pas jugée sur ces vues. |
| `passerelle-barrage` | Hors modèle | Vues prises sur la passerelle, en regardant vers le nord. | Sur l'axe de la passerelle, Y −200 à −900, Z ≈ 8. | Raccord entre le gué et la porte de l'Avancée. Niveaux de la grève. |
| `village-portes-entree` | Village | Porte de l'Avancée (Avancée/Boulevard/Roy), michelettes, corps de garde. | Depuis le gué, au sud-est, en regardant vers le nord-ouest, puis dans chaque cour entre deux portes, à hauteur d'œil. | Ordre et emplacement des 3 portes. Herse et pont-levis de la Porte du Roy. Mâchicoulis. Hauteur des courtines. Pavage. |
| `village-grande-rue` | Village | Grande Rue en montée, façades à pans de bois, escaliers, venelles. | Parcours `lent-02` / `drone-03` : caméra à 1,6 m dans l'axe de la rue, en regardant vers le haut (ouest puis nord). | Largeur de rue. Hauteur des façades (nombre d'étages). Encorbellements. Enseignes. Pente et marches (le dépôt a modifié la dernière marche, passée de 28 à 18 cm). Matériaux : granit, enduit, ardoise. |
| `village-saint-pierre-cimetiere` | Village | Façade et clocher de Saint-Pierre, statue de Jeanne d'Arc, cimetière en terrasse, intérieur. | Parvis de Saint-Pierre, en regardant vers l'ouest ou le nord-ouest. Cimetière vu d'en haut, depuis le chemin. | Hauteur et forme du clocher. Le passage sous l'église. Les niveaux du cimetière. |
| `remparts-tours` | Village | Chemin de ronde est, tours du Nord, Boucle, Liberté, de la Reine, Gabriel. | Sur le chemin de ronde, en regardant le long du mur. Depuis la grève, au pied de chaque tour (par exemple la tour Gabriel à l'ouest). | Diamètre des tours. Créneaux et mâchicoulis. Toits coniques (tour Gabriel). Hauteur des courtines par rapport à la grève. |
| `jardins` | Village | Jardins en terrasse et jardin de l'abbaye au nord-ouest. | Depuis les remparts ou la rampe du poulain, en vue plongeante. | Emprise et niveaux des terrasses. Murs de soutènement. Arbres (le dépôt place les arbres à leur position de départ). |
| `chapelle-saint-aubert` | Village (hors parcours) | Chapelle sur son rocher, au nord-ouest. | Depuis la grève au nord-ouest, à hauteur d'œil. | Volume de la chapelle, rocher, toiture. |
| `montee-chatelet-grand-degre` | Montée | Châtelet (2 tourelles), Grand Degré à ciel ouvert, pont de pierre, galerie de bois, intérieur de Belle-Chaise / salle des Gardes. | Le pied du Châtelet est à environ 53,7 m. Remonter le parcours (`lent-03`) à 1,6 m du sol, en regardant vers le haut. Prendre les vues contre-plongée du Châtelet depuis le bas des marches. | Forme des 2 tourelles et du passage voûté. Pente et paliers du Grand Degré (156 marches dans la restitution, à confirmer). Position et hauteur des ponts. Charpente lambrissée et fenêtres de la salle des Gardes. |
| `terrasse-ouest-facade` | Terrasse + Seuils | Façade occidentale classique (portail, fronton), terrasse et dallage, vues vers la baie. | Sur le parvis : de (−55, 0, 81,6) à (−44, 0, 81,6), en regardant vers l'est (+X), focale 20 à 28 mm. | Proportions de la façade (largeur et hauteur du fronton). Position du portail sur l'axe Y ≈ −1. Niveau 80,02/80,08. Dalles et inscriptions au sol. Garde-corps. |
| `abbatiale-exterieur-fleche` | Abbatiale | Flèche néogothique, statue de saint Michel, chevet gothique flamboyant, arcs-boutants. | Contre-plongée depuis le Grand Degré ou le jardin, au sud-est. Gros plans au drone pour la statue (images vidéo t = 50, 94 s). | Hauteur et section de la flèche. Nombre d'étages du clocher. Rythme des arcs-boutants. Pinacles du chevet (« escalier de dentelle »). |
| `abbatiale-interieur` | Abbatiale | Nef romane (vers l'est), chœur gothique (vers les verrières), transept. | Dans la nef : de (−34, 0, 81,7) vers l'est. Pour le chœur, reprendre les caméras `lent-05` / `drone-06` / `drone-07`. | Nombre de travées de la nef. Élévation à 3 niveaux (grandes arcades, tribunes, fenêtres hautes). Voûte (lambris en berceau dans la nef, ogives dans le chœur). Lancettes du chœur. Couleur de la pierre. |
| `merveille-exterieur` | Merveille | Face nord de la Merveille : contreforts, 3 niveaux. | Depuis la grève ou les remparts au nord, en regardant vers le sud. | Nombre et rythme des contreforts. Fenêtres des 3 niveaux (cellier/aumônerie, salle des Chevaliers/Hôtes, cloître/réfectoire). Hauteur totale. |
| `merveille-cloitre` | Merveille | Galeries (perspective sur une galerie), jardin, écoinçons sculptés, vue vers la baie à l'ouest. | Galerie : Z ≈ 79,96 (78,36 + 1,6), dans l'axe de chaque galerie. Le jardin couvre X −21 à −6, Y 26 à 33. | Nombre de colonnettes par galerie et leur disposition en quinconce. Hauteur des arcs. Toiture. Haies du jardin. Niveau du jardin (78,81) par rapport aux galeries. |
| `merveille-refectoire` | Merveille | Perspective longitudinale (vers l'est ou l'ouest), fenêtres latérales étroites. | Au centre, côté entrée, à 79,96 m, focale 16 à 20 mm. | Rythme et nombre des fenêtres étroites. Voûte lambrissée en berceau. Rapport longueur/hauteur. Chaire du lecteur. |
| `merveille-salle-des-chevaliers` | Merveille | 4 vaisseaux à colonnes, cheminées. | En diagonale depuis un coin, à hauteur d'œil. | Nombre de rangées de colonnes. Chapiteaux. Hauteur des voûtes. Cheminées. |
| `fondations-salle-des-hotes` | Fondations | Perspective sur les 6 colonnes, les 2 hottes, la voûte blanche. | Z = 69,36 + 1,6. En regardant vers l'est (ou l'ouest pour voir les foyers). | 6 colonnes et 2 nefs. Clés à environ 8,15 m dans le modèle. 7 travées de 4,78 m (le dépôt signale déjà un écart avec le plan publié). Hottes. Verre vert côté sud. |
| `fondations-crypte-gros-piliers` | Fondations | Piliers ronds massifs, chapelles rayonnantes, 2 colonnes centrales plus étroites. | Z = 71,80 + 1,6. Reprendre la caméra `lent-06`. | Diamètre et nombre des piliers. Assises du granit. Clés à environ 6,15 m. Oculus nord-ouest. |
| `abbaye-autres-salles` | Hors parcours du modèle | Notre-Dame-sous-Terre, crypte Saint-Martin, promenoir, grande roue, aumônerie, chapelle Saint-Étienne. | Seulement si ces salles sont modélisées un jour. | Vaut surtout comme référence de matériaux : granit, voûtes en berceau romanes. |
| `abbaye-exterieur-divers` | À reclasser | Vues extérieures de l'abbaye sans emplacement précis. | Identifier d'abord l'emplacement visuellement. | Mêmes points que pour l'abbatiale et la Merveille. |

## 5. Grille de vérification générique

- **Proportions** : rapport largeur/hauteur des façades et des salles, hauteur sous voûte, comparés aux repères Z du `2. Mesurer sur la photo calée (lignes de fuite) et dans Blender (outil Mesure).
- **Comptes** : travées, fenêtres, lancettes, colonnes ou colonnettes, contreforts, créneaux, marches visibles, étages des maisons.
- **Toitures** : pente (estimée sur les vues de face), matériau (ardoise ou pierre), lucarnes et cheminées.
- **Matériaux** : granit gris-ocre, enduit, pans de bois et ardoise du bourg. Le dépôt utilise des textures Poly Haven approximatives (`Documentation/Textures.md`). Comparer la couleur moyenne, la taille des moellons et la patine.
- **Raccords** : seuils, niveaux de sol entre deux zones, portes. Le dépôt signale déjà ses restitutions : les 10 marches de l'église, la cage d'escalier des Fondations, les intérieurs des maisons. Ne pas compter comme une erreur ce que le dépôt présente explicitement comme une interprétation.
- **Ne pas juger** la lumière, la marée ou la brume : ce sont des choix de mise en scène selon le dépôt.

## 6. Correspondance avec les 13 plans des films

| Plan | Sujet | Dossiers de référence |
|---|---|---|
| lent-01 | Le Mont depuis la baie | exterieur-vue-baie (vues du sud), passerelle-barrage |
| lent-02 / drone-03 | Grande Rue | village-grande-rue, village-portes-entree |
| lent-03 | Grand Degré | montee-chatelet-grand-degre |
| lent-04 / drone-06 | Portail de l'abbatiale, nef | terrasse-ouest-facade, abbatiale-interieur (Nef) |
| lent-05 / drone-07 | Chœur, voûtes | abbatiale-interieur (Chœur) |
| lent-06 | Crypte des Gros Piliers | fondations-crypte-gros-piliers |
| drone-01 / drone-02 | Orbite et zoom | aerien, exterieur-vue-baie, nuit |
| drone-04 / drone-05 | Auberge, fournil | (interprétations, pas de référence réelle) |

## 7. Filtrer le manifeste (exemple)

```python
import json
R = json.load(open("manifest.json"))
refs = [r for r in R if r["location_slug"] == "abbatiale-interieur" and "Nef" in r["sub_location"]]
geo = [r for r in R if r["blender_x"] != "" and r["location_slug"] == "exterieur-vue-baie"]
for r in geo[:5]:
    print(r["filename"], r["blender_cam_hint"])
```

## 8. Licences

- **Photos Wikimedia Commons** : licences libres (CC BY, CC BY-SA, CC0, domaine public). L'auteur et la licence de chaque image sont dans le manifeste. Pour publier une image, la créditer et respecter le partage à l'identique (SA) si la licence l'exige.
- **Images de vidéos** : elles viennent de 2 vidéos Commons sous CC BY 3.0. Elles sont extraites **pour référence interne uniquement**. Pour les publier, il faut créditer l'auteur et vérifier la vidéo source.
- Les images ont été redimensionnées à 2 560 px maximum sur le grand côté, et la plupart sont des vignettes Commons en 1 920 px de large. L'original en pleine résolution est disponible via `image_url`.
