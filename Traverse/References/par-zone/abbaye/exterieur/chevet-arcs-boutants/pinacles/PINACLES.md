# Les pinacles du chevet flamboyant — Mont-Saint-Michel

Synthèse établie le 14 déc. 2026 (heure de New York) pour la modélisation 3D. **Règle de lecture** : chaque chiffre porte sa source ; `mesuré` = mesuré par nous sur le LiDAR HD IGN ; `estimé` = déduction expliquée ; `inconnu` = aucune source trouvée. Les citations et pages sont dans [textes/EXTRAITS_SOURCES.md](textes/EXTRAITS_SOURCES.md).

## 1. L'essentiel (ce qui est solide)

| Fait | Valeur | Source / statut |
|---|---|---|
| Chantier du chœur gothique | 1446 (cardinal Guillaume d'Estouteville) → 1521 (couverture achevée par Jean de Lamps) | Corroyer 1877 p. 100 (« de 1450 à 1521 ») ; Gout 1910 t. II p. 586-587 ; guides CMN : « 1523 » (écart à noter) |
| Pinacles et « garde-fous » extérieurs au-dessus des chapelles | achevés sous Guillaume de Lamps (abbé 1499-1510) | Dom Le Roy cité par Gout t. II p. 585 : « parachever tous les pilliers et gardefoux qu'on voit audessus des chappelles susdites en dehors » |
| Matériau | granit (« tout en granit fort dur ») ; granit des îles Chausey pour le gros œuvre | Corroyer p. 100 ; Besnard 1911 (Chausey, non vérifié par analyse) |
| Pinacles principaux en tête de culées visibles au LiDAR | **10 sur le rang externe** (9 « A » + la tourelle d'escalier « C01 ») et **9 à 10 sur le rang interne** (9 « B » + 1 candidat) | **mesuré**, tuile IGN 0367-6847, voir §3 |
| Altitude des pointes, rang externe | 106,93 à 107,55 m NGF, moyenne 107,26 m | **mesuré** (9 pointes) |
| Altitude des pointes, rang interne | 105,86 à 106,17 m NGF, moyenne 106,02 m | **mesuré** (9 pointes) |
| Clocheton de la tourelle d'escalier (côté sud-est) | 112,42 m NGF | **mesuré** (1 pointe) ; Corroyer p. 106 : « escalier […] couronné par un élégant clocheton » |
| Rayon de l'anneau externe | 13,3 m autour du centre (E 367774,75 ; N 6846813,76, L93) | **mesuré** (ajustement de cercle, écart quadratique 0,37 m) |
| Pinacles = couronnement de contrefort, ornés de crochets | oui (« crochets de pierre stylisant un décor floral ») | Guyon (guide), Viollet-le-Duc art. « Pinacle » (typologie XV<sup>e</sup>) |
| Restauration des clochetons | refaits 1899-1902 sous Paul Gout, « sans la moindre place à l'hypothèse » | Gout t. II p. 697 |
| Mise en chantier du chevet | prévue dès 2027 (CMN, schéma directeur ~50 M€ sur 10 ans) | CMN dossier de presse 2026 ; franceinfo 16/01/2026 |

## 2. Typologie et rôle (pour comprendre ce qu'on modélise)

- Viollet-le-Duc (art. « Pinacle ») : couronnement d'un contrefort ou d'un point d'appui vertical, « se terminant en cône ou en pyramide ». Fonction : **charger par son poids la culée** pour stabiliser l'arc-boutant, tenir la bascule des gargouilles, servir d'attache aux balustrades. Au XV<sup>e</sup> siècle, ce sont des « **faisceaux de prismes qui se terminent en pyramides, se pénètrent et s'élancent les uns au-dessus des autres** » (pas de ligne horizontale).
- Au Mont : les contreforts du chœur sont « ajourés » (Besnard), les arcs-boutants « robustes quoique légers » portent la poussée des voûtes hautes ; **deux arcs-boutants** se superposent (le « supérieur » porte l'escalier de dentelle, Corroyer p. 106) et l'ensemble forme une « forêt d'arcs-boutants et de contreforts » (Gout p. 697).
- Les eaux de la toiture descendent par des conduits de cuivre posés par Gout **dans les cavités des arcs-boutants** puis le long des contreforts (Gout p. 696) ; les gargouilles des terrasses rejettent l'eau des terrasses hautes « au pied des arcs-boutants » (dossier CMN « Monstres et décors »). Cohérent avec Viollet-le-Duc (gargouille à la base du pinacle).

## 3. Nombre, placement, altitudes : résultats LiDAR (mesuré)

Données : IGN LiDAR HD, tuile 0367-6847, nuage reprojeté en repère local (x = E − 367760 m, y = N − 6846810 m, Lambert-93 ; altitudes NGF). Densité sur les toitures ≈ 25-30 pts/m² ; murs peu denses. Méthode, scripts et limites : [lidar/](lidar/). Tableau complet : [lidar/lidar_pinacles_chevet.csv](lidar/lidar_pinacles_chevet.csv). Plan annoté : [lidar/lidar_pinacles_chevet_plan.png](lidar/lidar_pinacles_chevet_plan.png). Coupes : [lidar/lidar_profils_pinacles.png](lidar/lidar_profils_pinacles.png). Vues 3D : lidar_3d_vue_SE.png, lidar_3d_vue_NE.png.

### 3.1 Rang externe « A » (têtes de culées extérieures) — 9 pointes + tourelle C01

| id | x (m) | y (m) | E L93 | N L93 | z pointe (NGF) | azimut* | rayon* |
|---|---:|---:|---:|---:|---:|---:|---:|
| A01 | 14,12 | −9,88 | 367774,12 | 6846800,12 | 107,36 | −92,6° | 13,65 |
| A02 | 17,88 | −8,88 | 367777,88 | 6846801,12 | 107,30 | −76,1° | 13,02 |
| C01 (tourelle d'escalier) | 21,88 | −6,88 | 367781,88 | 6846803,12 | **112,42** | −56,2° | 12,80 |
| A03 | 26,62 | −1,62 | 367786,62 | 6846808,38 | 107,55 | −24,4° | 13,04 |
| A04 | 28,12 | 4,88 | 367788,12 | 6846814,88 | 106,98 | 4,8° | 13,42 |
| A05 | 26,12 | 10,88 | 367786,12 | 6846820,88 | 106,93 | 32,0° | 13,41 |
| A06 | 21,38 | 15,88 | 367781,38 | 6846825,88 | 107,13 | 61,3° | 13,80 |
| A07 | 14,62 | 16,62 | 367774,62 | 6846826,62 | 107,21 | 90,6° | 12,86 |
| A08 | 10,62 | 15,88 | 367770,62 | 6846825,88 | 107,43 | 108,8° | 12,80 |
| A09 | 6,62 | 14,88 | 367766,62 | 6846824,88 | 107,49 | 126,2° | 13,77 |

\* azimut mesuré depuis le centre ajusté (x = 14,75 ; y = 3,76), 0° = est, sens trigonométrique ; rayon en mètres.

- **Espacement (mesuré)** : pas angulaire ≈ 27-32° au milieu de l'hémicycle (cordes 6,3 à 7,1 m entre C01-A03-A04-A05-A06-A07) ; 16-20° aux extrémités (cordes 3,9 à 4,5 m : A01-A02-C01 au sud, A07-A08-A09 au nord).
- **Dispersion des hauteurs** : écart-type 0,21 m ; le rang externe est donc à une altitude de pointe quasi constante (≈ 107,3 m), sauf la tourelle.
- **Largeur du fût** (estimation grossière, nuage clairsemé, fenêtre ±2 m) : 0,4-0,6 m dans le dernier mètre (flèche/fleuron), 0,8-1,4 m à 2 m sous la pointe, 1,1-1,9 m à 3 m sous la pointe (médianes 0,48 / 1,05 / 1,46 m).

### 3.2 Rang interne « B » (piliers du déambulatoire/du chœur, en retrait des culées) — 9 pointes + 1 candidat

| id | x (m) | y (m) | z pointe (NGF) | azimut | rayon |
|---|---:|---:|---:|---:|---:|
| B01 | 12,62 | −6,12 | 105,86 | −102,2° | 10,11 |
| B02 | 16,38 | −4,88 | 105,87 | −79,4° | 8,79 |
| B10? (candidat) | 21,1 | −3,1 | 106,72 | ≈ −50° | ≈ 9,9 |
| B03 | 23,38 | −0,12 | 106,09 | −24,3° | 9,46 |
| B04 | 24,88 | 4,88 | 105,91 | 6,3° | 10,18 |
| B05 | 23,12 | 9,62 | 106,03 | 35,0° | 10,22 |
| B06 | 19,88 | 12,62 | 105,95 | 60,0° | 10,24 |
| B07 | 14,88 | 13,88 | 106,14 | 89,3° | 10,17 |
| B08 | 11,38 | 12,88 | 106,17 | 110,3° | 9,72 |
| B09 | 7,88 | 12,12 | 106,17 | 129,4° | 10,83 |

(B01 à B09 suivent l'ordre azimutal, comme dans le CSV ; B10? est un point haut isolé sur la rampe de l'escalier de dentelle, **non confirmé**.) Rayon moyen 9,96 m ; altitude moyenne 106,02 m (écart-type 0,12 m). L'écart radial entre rangs A et B est d'≈ 3,3 m.

### 3.3 Ce que ça permet de dire — et ne pas dire

- **Compte** : 10 positions sur l'anneau externe, 9 + 1 probable sur l'anneau interne, soit ≈ 19-20 pointes principales visibles entre le transept nord et le transept sud. Cela **recoupe** le « dix piliers autour du grand autel » de Dom Huynes (Corroyer p. 28-29), mais **cette équivalence est une hypothèse**, pas un fait : il faut la vérifier sur le plan de Corroyer (fig. 27-28) ou le relevé AGP.
- Les petits pinacles/clochetons secondaires (flanquant les gâbles, balustrades, fleurons de moins de ~0,5 m de large) ne sont **pas résolus** par un nuage à 25-30 pts/m² : aucun comptage possible par ce biais. **Nombre total de pinacles/clochetons : inconnu.**
- Altitudes : la pointe d'une flèche très fine est sous-échantillonnée ; la vraie hauteur peut dépasser la valeur mesurée de quelques décimètres (**estimé** : 0,1 à 0,3 m ; non vérifié). Précision verticale IGN non revérifiée ici ; le pilote « tourelle » avait donné un écart de 6 cm entre LiDAR et modèle (103,62 vs 103,58 m).
- Dans les coupes ([profils](lidar/lidar_profils_pinacles.png)), on voit un palier dense vers **101,0-101,2 m** à la base des fûts : nature **non identifiée** (extrados d'un arc-boutant bas ? corniche ?). Les pointes dépassent ce palier de ≈ 6,2 m (rang A) et ≈ 4,9 m (rang B) : à ne pas confondre avec la hauteur totale du pinacle.
- Les terrasses des chapelles rayonnantes sont mesurées vers **96,0-96,2 m** (points isolés à 96,04-96,14 m sur les chapelles est) ; la tête de culée externe dépasse donc ces terrasses d'environ **11 m** (**estimé** : 107,3 − 96,1) et la tourelle d'environ 16 m.
- Le centre ajusté (E 367774,75 ; N 6846813,76) est le centre de l'**anneau des pointes**, pas le centre géométrique du chœur ; il ne faut pas le prendre comme origine du plan de l'abside sans le recaler sur Corroyer fig. 27.

## 4. Ornement (ce que disent les sources)

| Élément | Ce qui est établi | Source |
|---|---|---|
| Crochets | présents sur les pinacles, « crochets de pierre stylisant un décor floral » | Guyon (guide) |
| Fleurons | terminent les pinacles ; certains étaient tombés en 1877 et ont été reposés ensuite | Corroyer p. 104 |
| Clochetons | couronnent les contreforts, dont celui de la tourelle d'escalier ; refaits 1899-1902 | Corroyer p. 106 ; Gout p. 697 |
| Gâbles, niches, statues | **non documentés** pour le chevet dans les textes lus (Viollet-le-Duc cite des niches à statues pour les pinacles du XIII<sup>e</sup> siècle à Rouen/Paris : **pas** une preuve pour le Mont) | — |
| Gargouilles | rejettent l'eau des terrasses hautes au pied des arcs-boutants ; à l'échelle de l'abbaye « aucune gargouille n'est identique » (lion, chien, dragon) | dossier CMN « Monstres et décors » ; nombre et position **inconnus** |
| Garde-corps | balustrade ajourée flamboyante au-dessus du triforium : attentes seulement, **non restituée** par Gout ; garde-corps rampant de l'escalier de dentelle : conservé | Gout p. 697-698, 589-590 |
| Plan/silhouette | faisceaux de prismes se terminant en pyramides (typologie XV<sup>e</sup>) | Viollet-le-Duc |

Photos de détail dans [commons/](commons/) : pinacles (Bazard 1948), arcs-boutants (Bazard 1948 ; Enlart), abside ancienne (Cornell), escalier de dentelle (Cornell). **Aucune de ces photos n'est calée géométriquement** ; elles servent à l'ornement, pas à la cotation.

## 5. Histoire et restaurations (chronologie)

| Date | Événement | Source |
|---|---|---|
| 1421 | effondrement du chœur roman | Corroyer p. 99-100 ; Gout t. II |
| 1446-1452 | gros œuvre jusqu'à la hauteur des chapelles rayonnantes (5 chapelles) | Gout t. II (env. p. 500-504) |
| 1452-1500 | arrêt des travaux (48 ans) | Gout p. 585 |
| 1500-1510 | Guillaume de Lamps : triforium, fenêtres hautes, « pilliers et gardefoux » extérieurs | Gout p. 585-586 (Le Roy) |
| ~1513-1521 | Jean de Lamps : couverture ; « tout terminé en 1521 » | Gout p. 586-587 |
| 1640 | ouragan : « quantité de pinacles » renversés sur les voûtes des chapelles | Gout t. II (env. p. 628) ; t. I p. 265-266 (date 7 ou 17 avril selon le tome) |
| 1875-1877 | état avant restauration : quelques fleurons de pinacles et morceaux de balustrade tombés ; photos de Delmaet & Durandelle (1876) | Corroyer p. 104 ; wc_042/043 |
| 1898-1902 | Paul Gout : toiture neuve, gouttières de cuivre, réfection des clochetons des contreforts et du couronnement de l'escalier de dentelle ; terrasses en ciment | Gout p. 696-698 ; Besnard 1911 |
| 2016 | archange de la flèche redoré (hors chevet) | franceinfo 2026 |
| 2026 | mousse et algues sur pinacles, gargouilles, arcs-boutants ; échafaudages héliportés | franceinfo, 16/01/2026 |
| 2027 → | restauration du chevet (façades et couvertures) puis clocher | CMN, dossier de presse 2026 ; Ouest-France |

**Conséquence pour le modèle** : pour les clochetons, la forme visible aujourd'hui est en grande partie celle de **la restitution de Gout (1899-1902)**, que lui-même qualifie de sans hypothèse (restitution à partir des éléments conservés). L'état avant restauration (photos 1876) est donc la meilleure preuve de ce qui était réellement ancien.

## 6. Relevés et plans existants

| Document | Contenu utile | Accès |
|---|---|---|
| Corroyer 1877 fig. 27 | plan au niveau du triforium, échelle graphique 0-20 m, culées, arcs-boutants, repère B = escalier de dentelle | dans `../plans/` (domaine public) |
| Corroyer fig. 28, 29, 30 | plan au niveau de l'église, coupe longitudinale, travée | idem |
| Gout 1910 fig. 398-402 | plan du triforium, vues intérieure/extérieure, contreforts et escalier après restauration, abside restaurée | IA `lemontsaintmiche02gout` ; p. 272-273 dans `../plans/` |
| Photo Camille Enlart (1862-1927, non datée), notice Mémoire APMH00034834 | « Arcs-boutants de l'abside » | Commons (copie 738 px), original à la Médiathèque |
| INRAP, rapport de surveillance de travaux, église abbatiale, 2022 (dolia.inrap.fr/flora/ark:/64298/0174522) | **avertissement** : « les plans dressés par P. Gout font encore référence alors qu'ils présentent des amalgames entre les levés de terrain et les hypothèses ou les extrapolations » (cas cité : le chevet roman) ; demande de plans actualisés à tous niveaux ; sauf les édifices relevés par Art Graphique et Patrimoine (AGP), les plans datent des XIX<sup>e</sup>-début XX<sup>e</sup> s. | page publique ; rapport complet à demander à l'Inrap |
| Iconem, numérisation 3D du Mont (2018, pour Microsoft) | photogrammétrie aérienne + terrestre, extérieur et intérieur de l'abbatiale ; données non publiques | https://3dvf.com/actualite-24973-iconem-numerise-mont-saint-michel-en-3d-html/ |
| AGP, relevé du chevet (CMN) | ~700 positions de scan, 30 milliards de points, photogrammétrie héliportée, orthos | **non public** : à demander au CMN |
| CMN, collection Sketchfab « Abbaye du Mont-Saint-Michel » | modèles 3D publics | https://sketchfab.com/leCMN/collections/abbaye-du-mont-saint-michel-b55efdae70bf485b9bab1faf02680ca0 (la page ne se charge pas sans navigateur) |

## 7. Ce qui reste inconnu

1. **Hauteur totale de chaque pinacle** au-dessus de son embase et cotes des étages (soubassement, corps, flèche) : aucun relevé coté trouvé.
2. **Nombre exact** de petits pinacles/clochetons et de gargouilles du chevet.
3. **Section horizontale** (octogonale ? carrée ? faisceau de prismes) des fûts : visible sur photos, non cotée.
4. Identité exacte du **palier à ≈ 101 m** et correspondance exacte entre les rangs A/B et les piles/culées du plan de Corroyer.
5. **Dessins des restaurations de 1899-1902** (Gout) et **relevés de Petitgrand** : seule la flèche de 1895 est référencée (Art Resource ART575154, MPP 04r02950) ; rien trouvé sur le chevet.
6. **Schéma directeur CMN** (appel d'offres ouvert BOAMP n° 26-35607, 180 k€ estimés, clos le 22 avr. 2026, durée 1 an 2 mois) et **étude préalable du chevet** (CMN ; architecte « en charge » : Richard Duplat selon la page de la Compagnie des ACMH, © 2016, donc à revérifier) : non publique.

Voir [A_DEMANDER_pinacles.md](A_DEMANDER_pinacles.md) pour les demandes à faire.

## 8. Plan de travail suggéré pour le 3D

1. Caler Corroyer fig. 27 (échelle 0-20 m) sur le centre LiDAR, puis vérifier que les pointes A/B tombent sur les culées dessinées.
2. Modéliser un pinacle type (fût à section polygonale, pyramide, crochets, fleuron) à partir des photos Bazard/Enlart, avec les **pointes LiDAR comme cote finale** (A ≈ 107,3 m ; B ≈ 106,0 m ; C01 112,4 m).
3. Dupliquer en suivant le tableau (positions x, y mesurées).
4. Demander au CMN un extrait du nuage AGP sur le chevet pour passer de ±décimètre à ±centimètre.

## 9. Sources (résumé)

Corroyer 1877 ; Gout 1910 (t. I et II) ; Besnard 1911 ; Viollet-le-Duc, Dictionnaire raisonné (« Pinacle ») ; Bulletin monumental 2005 (Persée) ; Guyon, guide (le-mont-saint-michel.org) ; CMN (abbaye-mont-saint-michel.fr, dossier de presse 2026, dossier « Monstres et décors ») ; franceinfo 16/01/2026 ; Ouest-France (schéma directeur) ; AGP (artgp.fr) ; Wikimedia Commons (auteurs et licences dans les manifestes) ; IGN LiDAR HD (Licence Ouverte 2.0).
