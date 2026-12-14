# Résultats du benchmark photo ↔ maquette (Workbench)

Date : 9 décembre 2026. Maquette : `Traverse/Traverse.blend` de l'archive `Maquette-Blender.zip` (catalogue de `main`, commit 5e6e351), ouverte en lecture seule avec Blender 4.5.17 LTS. Les collections et les caméras ont été liées dans une scène vide. Rien n'a été sauvegardé dans le .blend.

## Méthode

- Rendu **Workbench** (éclairage studio, couleur texture, cavité), 1280×720, `--threads 2`, un seul processus à la fois, simplification des subdivisions à 0. Les collections inutiles pour chaque lot ont été exclues. Scripts : `../tools/benchmark/render_workbench.py`, `run_batch.sh`, `watchdog.sh` (arrêt si la mémoire disponible tombe sous 1,5 Go ou si la charge dépasse 7).
- 25 paires photo | rendu (`pairs/`), soit 4 vues extérieures et 3 vues par zone (une seule pour Seuils). Elles utilisent les caméras déjà présentes dans la maquette : les 10 caméras numérotées 00–19, celles de `Regards • douze caméras`, `Les fondations • caméras`, `Estran • points de vue` et `Observatoire • 11 vues`.
- Pour chaque rendu, j'ai choisi la photo la plus proche sur une planche de candidats (`../tools/benchmark/cand_sheet.py`, planches non versionnées), en préférant les photos géolocalisées.
- **Alignement** : les caméras du modèle ne reproduisent pas exactement le cadrage des photos. La colonne « alignement » vaut *bon* quand la photo et le rendu montrent le même objet sous un angle proche, *approximatif* quand le côté est le même mais la focale ou la distance diffèrent, *faible* quand seul le sujet est comparable. Les remarques de proportion portant sur une vue *faible* sont à confirmer.
- Rendu Workbench : la lumière et le ciel ne sont pas comparables. Seuls comptent la géométrie, les comptes d'éléments et la teinte de base des matériaux.

## Top 10 des écarts

| # | Zone | Écart | Gravité | Paire | Piste |
|---|---|---|---|---|---|
| 1 | Abbatiale | Pyramide d'ardoise de la tour de croisée environ deux fois trop haute, étage du clocher trop court (un registre de baies au lieu de deux) | high | 17 | « Tour centrale • croisée du transept », Construction/unir.py |
| 2 | Merveille | Colonnettes du cloître deux à trois fois trop épaisses, brun foncé, chapiteaux bulbeux | high | 18, 19 | « Le cloître • arcades en quinconce », Construction/galerie.py |
| 3 | Abbatiale | Nef romane : colonnes rondes à chapiteaux corinthiens au lieu de piles composées à demi-colonnes engagées | high | 15 | « Piles et faisceaux de colonnettes » |
| 4 | Abbatiale | Chœur gothique : faisceaux de fûts trop lourds et triforium à balustres au lieu d'un remplage vitré | high | 16 | « Chœur gothique flamboyant », « Grandes arcades, triforium… » |
| 5 | Extérieur | Rocher pâle et nu au nord et à l'est ; la photo montre un bois dense | high | 01, 02, 04 | « Arbres et buissons », « Sous-bois, rivage et jardins » |
| 6 | Extérieur / Merveille | Masses sans texture (aplats blancs) : centre de l'abbaye vu de la baie, façades ouest, grand mur vu du cloître | high | 01, 03, 20 | Affectation des matériaux (Construction/pierre.py, Documentation/Textures.md) |
| 7 | Village | Grande Rue : façades enduites unies au lieu de maisons en granit à pignons et pans de bois ; pavés ronds au lieu de dalles | high | 05 | « Maisons », Construction/bourg.py |
| 8 | Village | Tour Gabriel : couronnement en dôme ou lanterne au lieu d'un parapet crénelé avec tourelle conique ; Fanils absents | high | 07 | « Remparts », Construction/rondes.py |
| 9 | Fondations | Salle des Hôtes : deux hottes pointues au lieu d'une seule large hotte trapézoïdale sur les deux foyers | high | 10 | « Le double vaisseau • salle des Hôtes », Construction/fondations.py |
| 10 | Terrasse | Façade occidentale : trois portes au lieu d'une ; grand escalier de six marches au lieu d'une plateforme basse | high | 12, 13 | Construction/terrasse.py |

Autre écart fort, hors top 10 : salle des Gardes (paire 25). Le rendu montre une voûte de pierre à nervures et une baie géminée. La photo montre un berceau lambrissé à entraits et cinq hautes baies cintrées. La caméra « Vue • Gardes » vise peut-être une autre salle du modèle, à vérifier.

## Paires les plus parlantes

- `pairs/19_merveille_cloitre-quinconce.jpg` : épaisseur des colonnettes du cloître
- `pairs/17_abbatiale_clocher-fleche.jpg` : proportions de la tour et de la flèche
- `pairs/15_abbatiale_nef-romane.jpg` : type de piles de la nef
- `pairs/10_fondations_salle-des-hotes-cheminees.jpg` : hotte de la salle des Hôtes

## Détail par zone

### Extérieur

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [01_ext_baie-sud](pairs/01_ext_baie-sud.jpg) | Baie, face sud | 13  Depuis la baie | approximatif (même côté, focale et distance différentes) | Végétation | Flancs nord et est du rocher en pierre claire nue ; la photo montre un bois dense vert sombre. | high | Collections « Arbres et buissons », « Sous-bois, rivage et jardins », « Pépinière • Feuillu • … » : densifier le bois de l'abbaye sur les pentes nord et est. |
| [01_ext_baie-sud](pairs/01_ext_baie-sud.jpg) | Baie, face sud | 13  Depuis la baie | approximatif (même côté, focale et distance différentes) | Matériaux | Une masse centrale de l'abbaye sort sans texture (aplat clair) au lieu du granit gris. | high | Collections « Abbaye » / « Contre-mur nord » : vérifier l'affectation des matériaux (Construction/pierre.py, Documentation/Textures.md). |
| [01_ext_baie-sud](pairs/01_ext_baie-sud.jpg) | Baie, face sud | 13  Depuis la baie | approximatif (même côté, focale et distance différentes) | Proportions | Les bâtiments des Fanils, au pied sud, paraissent trop gros par rapport au Mont. | med | Collection « Maisons » (Construction/bourg.py) : réduire le gabarit des Fanils. |
| [02_ext_aerien-sud-est](pairs/02_ext_aerien-sud-est.jpg) | Aérien sud-est | 00  Le Mont | approximatif | Végétation | Même constat qu'en 01 vu du ciel : rocher pâle, peu d'arbres. | med | Comme 01. |
| [03_ext_ouest](pairs/03_ext_ouest.jpg) | Flanc ouest | Flanc occidental | approximatif | Matériaux | Façades ouest de l'abbaye et de la Merveille presque blanches ; granit sombre et patiné sur la photo. | high | Collection « Abbaye », « Patine • maçonnerie en relief » : assombrir et varier la teinte du granit (Construction/pierre.py). |
| [03_ext_ouest](pairs/03_ext_ouest.jpg) | Flanc ouest | Flanc occidental | approximatif | Éléments | Tour Gabriel et Fanils peu lisibles à cette distance, silhouettes différentes de la photo. | med | Voir 07 (collection « Remparts »). |
| [04_ext_nord-ouest](pairs/04_ext_nord-ouest.jpg) | Nord-ouest, pleine mer | Le nord à pleine mer | faible (photo prise plus loin et plus au nord) | Végétation | Arbres clairsemés et fins côté nord ; la photo montre une forêt continue jusqu'aux remparts. | high | « Arbres et buissons », « Sous-bois, rivage et jardins ». |

### Village

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [05_village_grande-rue](pairs/05_village_grande-rue.jpg) | Grande Rue | 03  Grande Rue | bon | Façades | Murs enduits unis ; la photo montre des maisons en granit couleur miel, pignons et pans de bois. | high | Collection « Maisons » (Construction/bourg.py, Documentation/Bourg.md) : textures de façades et pignons sur rue. |
| [05_village_grande-rue](pairs/05_village_grande-rue.jpg) | Grande Rue | 03  Grande Rue | bon | Sol | Pavés ronds au lieu de dalles de granit plates. | med | « Pavage • pierres des ruelles », « Voirie ». |
| [05_village_grande-rue](pairs/05_village_grande-rue.jpg) | Grande Rue | 03  Grande Rue | bon | Géométrie | Scintillement (z-fighting) entre faces superposées des façades. | low | Collections « Maisons » / « Voirie » : supprimer les faces coplanaires en double. |
| [06_village_porte-du-roy](pairs/06_village_porte-du-roy.jpg) | Porte du Roy | 02  Porte du Roy | approximatif | Éléments | Pas de panneau armorié ni de mâchicoulis au-dessus de la Porte du Roy. | med | Collections « Remparts », « Portes » (Construction/rondes.py). |
| [06_village_porte-du-roy](pairs/06_village_porte-du-roy.jpg) | Porte du Roy | 02  Porte du Roy | approximatif | Éléments | Pont-levis, chaînes et fossé plus présents que sur la photo. | low | « Portes » : vérifier l'état actuel du pont-levis. |
| [07_village_tour-gabriel](pairs/07_village_tour-gabriel.jpg) | Tour Gabriel | La tour Gabriel | approximatif | Couronnement | Tour Gabriel coiffée d'une tourelle en dôme / lanterne ; la photo montre un parapet crénelé et une petite tourelle à toit conique. | high | Collection « Remparts » (Construction/rondes.py, Documentation/Bourg.md). |
| [07_village_tour-gabriel](pairs/07_village_tour-gabriel.jpg) | Tour Gabriel | La tour Gabriel | approximatif | Proportions | Base de la tour mal formée : la photo montre un empattement taluté posé sur le rocher. | med | « Remparts ». |
| [07_village_tour-gabriel](pairs/07_village_tour-gabriel.jpg) | Tour Gabriel | La tour Gabriel | approximatif | Éléments | Bâtiments des Fanils absents au pied de la tour ; les canonnières ne correspondent pas. | med | « Maisons », « Remparts ». |
| [08_village_saint-pierre](pairs/08_village_saint-pierre.jpg) | Église Saint-Pierre | 04  Saint-Pierre | bon | Matériaux | Moellons sombres et rugueux ; la photo montre un appareil plus clair et plus régulier. Toit, clocher et horloge corrects. | med | Collection « Saint-Pierre » : matériau des murs. |

### Fondations

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [09_fondations_gros-piliers](pairs/09_fondations_gros-piliers.jpg) | Crypte des Gros Piliers | F05 • Les Gros Piliers | bon | Matériaux | Piliers gris uniformes ; granit rosé et orangé sur la photo. Forme et nervures correctes. | med | « La forêt de pierre • crypte des Gros Piliers » (Construction/fondations.py, Documentation/Textures.md). |
| [09_fondations_gros-piliers](pairs/09_fondations_gros-piliers.jpg) | Crypte des Gros Piliers | F05 • Les Gros Piliers | bon | Sol | Le dallage visible sur la photo n'est pas reproduit. | low | « Sols • granit et terre vernissée ». |
| [10_fondations_salle-des-hotes-cheminees](pairs/10_fondations_salle-des-hotes-cheminees.jpg) | Salle des Hôtes, cheminées | F02 • Les deux cheminées | bon | Cheminées | Deux hottes pointues séparées ; la photo montre une seule large hotte trapézoïdale qui couvre les deux foyers. | high | « Le double vaisseau • salle des Hôtes » (Construction/fondations.py). |
| [10_fondations_salle-des-hotes-cheminees](pairs/10_fondations_salle-des-hotes-cheminees.jpg) | Salle des Hôtes, cheminées | F02 • Les deux cheminées | bon | Détails | Chapiteaux et teinte de la pierre différents. | low | Même collection. |
| [11_fondations_salle-des-hotes-nefs](pairs/11_fondations_salle-des-hotes-nefs.jpg) | Salle des Hôtes, double nef | F01 • Sous les crochets | bon | Fenêtres | Les baies géminées en lancette du mur ne correspondent pas à la photo. Plan et file de colonnes corrects. | med | « Le double vaisseau • salle des Hôtes ». |
| [11_fondations_salle-des-hotes-nefs](pairs/11_fondations_salle-des-hotes-nefs.jpg) | Salle des Hôtes, double nef | F01 • Sous les crochets | bon | Éléments | Un banc isolé au milieu de la salle n'apparaît pas sur la photo. | low | Mobilier de la salle des Hôtes. |

### Terrasse

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [12_terrasse_facade-ouest](pairs/12_terrasse_facade-ouest.jpg) | Façade occidentale | 07  Terrasse de l’Ouest | approximatif (rendu plus large) | Portes | Trois portes dans la façade ouest ; une seule porte centrale sur la photo. | high | « Nef et transept • abbatiale », « Portes » (Construction/terrasse.py). |
| [12_terrasse_facade-ouest](pairs/12_terrasse_facade-ouest.jpg) | Façade occidentale | 07  Terrasse de l’Ouest | approximatif (rendu plus large) | Matériaux | Pierre beige uniforme ; granit ocre couvert de lichens sur la photo. | low | « Patine • maçonnerie en relief ». |
| [13_terrasse_parvis-escalier](pairs/13_terrasse_parvis-escalier.jpg) | Parvis et emmarchement | La terrasse de l’Ouest | approximatif | Emmarchement | Grand escalier de six marches devant la façade et parvis en creux ; la photo montre une plateforme basse. | high | Construction/terrasse.py, « Pavage • galeries, parvis et seuils ». |
| [14_terrasse_vers-la-baie](pairs/14_terrasse_vers-la-baie.jpg) | Terrasse vers la baie | Le parvis de l’abbaye | approximatif | Terrasse | Calepinage du dallage, hauteur du parapet et piles ne correspondent pas. | med | Construction/terrasse.py, « Pavage • vues de contrôle ». |

### Abbatiale

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [15_abbatiale_nef-romane](pairs/15_abbatiale_nef-romane.jpg) | Nef romane | 02 • La nef romane | bon | Piles | Colonnes rondes à chapiteaux corinthiens ; la photo montre des piles composées à demi-colonnes engagées et chapiteaux simples. | high | « Piles et faisceaux de colonnettes », « Nef • nef centrale et collatéraux ». |
| [15_abbatiale_nef-romane](pairs/15_abbatiale_nef-romane.jpg) | Nef romane | 02 • La nef romane | bon | Proportions | Le nombre de travées et la longueur de la nef paraissent différents. | med | « Nef • nef centrale et collatéraux ». |
| [16_abbatiale_choeur-gothique](pairs/16_abbatiale_choeur-gothique.jpg) | Chœur gothique | 01 • Le chœur gothique | bon | Piles | Gros faisceaux de fûts ronds ; colonnettes fines sur la photo. | high | « Chœur gothique flamboyant », « Piles et faisceaux de colonnettes ». |
| [16_abbatiale_choeur-gothique](pairs/16_abbatiale_choeur-gothique.jpg) | Chœur gothique | 01 • Le chœur gothique | bon | Triforium | Balustres verticaux ; la photo montre un triforium vitré à remplage ajouré. | med | « Grandes arcades, triforium et fenêtres hautes ». |
| [17_abbatiale_clocher-fleche](pairs/17_abbatiale_clocher-fleche.jpg) | Tour de croisée et flèche | 19  Le chevet | approximatif (photo depuis le sud-ouest, rendu depuis le chevet) | Toiture | Étage du clocher trop court et pyramide d'ardoise environ deux fois trop haute ; la flèche commence trop haut. | high | « Tour centrale • croisée du transept » (Construction/unir.py). |
| [17_abbatiale_clocher-fleche](pairs/17_abbatiale_clocher-fleche.jpg) | Tour de croisée et flèche | 19  Le chevet | approximatif (photo depuis le sud-ouest, rendu depuis le chevet) | Baies | La photo montre deux registres de trois baies cintrées par face et une balustrade ; le rendu n'a qu'un registre bas. | med | Même collection. |
| [17_abbatiale_clocher-fleche](pairs/17_abbatiale_clocher-fleche.jpg) | Tour de croisée et flèche | 19  Le chevet | approximatif (photo depuis le sud-ouest, rendu depuis le chevet) | Statue | Le saint Michel doré au sommet est à peine visible ; vérifier son échelle. | low | Même collection. |

### Merveille

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [18_merveille_cloitre-galerie](pairs/18_merveille_cloitre-galerie.jpg) | Cloître, galerie | 14  Cloître de la Merveille | bon | Colonnettes | Colonnettes trop épaisses et brun foncé ; fines et gris-vert / rosé sur la photo. | high | « Le cloître • arcades en quinconce », « Merveille • cloître détaillé » (Construction/galerie.py). |
| [18_merveille_cloitre-galerie](pairs/18_merveille_cloitre-galerie.jpg) | Cloître, galerie | 14  Cloître de la Merveille | bon | Jardin | Pelouse plate ; la photo montre des haies de buis et des massifs. | med | « Jardins », « Préau • allée et herbe rase ». |
| [18_merveille_cloitre-galerie](pairs/18_merveille_cloitre-galerie.jpg) | Cloître, galerie | 14  Cloître de la Merveille | bon | Sculpture | Feuillages des écoinçons peu saillants. | low | « Frise et écoinçons • motifs végétaux ». |
| [19_merveille_cloitre-quinconce](pairs/19_merveille_cloitre-quinconce.jpg) | Cloître, colonnes en quinconce | 02 • En quinconce | bon | Colonnettes | Diamètre deux à trois fois trop grand et chapiteaux bulbeux. C'est l'écart le plus visible du cloître. | high | Comme 18. |
| [20_merveille_cloitre-pignon-transept](pairs/20_merveille_cloitre-pignon-transept.jpg) | Cloître vers le pignon du transept nord | 04 • Le réfectoire | approximatif | Matériaux | Grand mur blanc sans texture à droite du cadre. | high | « L'abbaye vue du cloître • façades », « Réfectoire • pierre et mobilier ». |
| [20_merveille_cloitre-pignon-transept](pairs/20_merveille_cloitre-pignon-transept.jpg) | Cloître vers le pignon du transept nord | 04 • Le réfectoire | approximatif | Pignon | Deux cheminées encadrent le pignon ; la photo montre une cheminée à gauche et des tourelles à flèche aux angles. | med | « Bras nord et sud • verrière, oculi et chapelle », « Transept ». |
| [20_merveille_cloitre-pignon-transept](pairs/20_merveille_cloitre-pignon-transept.jpg) | Cloître vers le pignon du transept nord | 04 • Le réfectoire | approximatif | Jardin | Rosiers et haies absents. | low | « Jardins ». |
| [21_merveille_ext-nord](pairs/21_merveille_ext-nord.jpg) | Merveille et sommet, vue aérienne | 10  La Merveille | faible (la photo vient d'un autre côté du Mont) | Silhouette | Sommet de l'abbaye trapu et flèche courte par rapport à la photo (confiance faible : pas le même côté). | med | Voir 17. |

### Seuils

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [22_seuils_portail-ouest](pairs/22_seuils_portail-ouest.jpg) | Portail occidental | Vue • Portail | approximatif | Porte | La baie de la porte sort comme un panneau blanc uni (vantaux ou matériau manquants). | med | « Portes », « Portails et passage du cloître ». |
| [22_seuils_portail-ouest](pairs/22_seuils_portail-ouest.jpg) | Portail occidental | Vue • Portail | approximatif | Colonnes | Colonnes engagées très saillantes ; plus plates sur la photo. | med | « Nef et transept • abbatiale ». |
| [22_seuils_portail-ouest](pairs/22_seuils_portail-ouest.jpg) | Portail occidental | Vue • Portail | approximatif | Matériaux | Appareil propre et régulier ; lichens et patine sur la photo. | low | « Patine • maçonnerie en relief ». |

### Montée

| Paire | Vue | Caméra | Alignement | Élément | Écart | Gravité | Correction suggérée |
|---|---|---|---|---|---|---|---|
| [23_montee_chatelet](pairs/23_montee_chatelet.jpg) | Châtelet | 06  Grand Degré | approximatif | Arc d'entrée | Arc brisé étroit ; arc large en plein cintre / surbaissé sur la photo. | med | « L'ascension • Châtelet et Grand Degré » (Construction/degre.py). |
| [23_montee_chatelet](pairs/23_montee_chatelet.jpg) | Châtelet | 06  Grand Degré | approximatif | Escalier | Volée étroite sans main courante ; large volée évasée avec rampe sur la photo. | med | Construction/degre.py. |
| [23_montee_chatelet](pairs/23_montee_chatelet.jpg) | Châtelet | 06  Grand Degré | approximatif | Couronnement | Le parapet à mâchicoulis continu des tourelles manque. | med | Construction/degre.py, achever.py. |
| [24_montee_grand-degre-marches](pairs/24_montee_grand-degre-marches.jpg) | Grand Degré, marches | Les marches du Châtelet | faible (point de vue différent) | Textures | Textures étirées en stries sur les contremarches (UV). | med | Construction/degre.py, « Pavage ». |
| [24_montee_grand-degre-marches](pairs/24_montee_grand-degre-marches.jpg) | Grand Degré, marches | Les marches du Châtelet | faible (point de vue différent) | Proportions | Marches très larges et uniformes, sans palier ni murs hauts (en partie dû au cadrage). | low | Construction/degre.py. |
| [25_montee_salle-des-gardes](pairs/25_montee_salle-des-gardes.jpg) | Salle des Gardes | Vue • Gardes | approximatif (cadrage différent ; la photo concorde avec la « charpente lambrissée » notée dans BENCHMARK.md) | Couverture | Voûte de pierre à nervures et une baie géminée ; la photo montre un berceau en bois à entraits et cinq hautes baies cintrées. Le .blend contient pourtant une collection « Berceau en bois • entraits et lambris » : vérifier qu'elle est bien affectée à cette salle. | high | Construction/degre.py, « Berceau en bois • entraits et lambris ». |

## Limites et vues non retenues

- **Seuils** : la caméra « Vue • Franchir » rend une image vide, même avec un `clip_start` réduit. Elle dépend probablement d'un rig qui n'est pas lié. « Vue • Sud » est rendue (`renders/seuils_sud.jpg`) mais n'a pas de photo équivalente. Cette zone ne compte donc qu'une seule paire.
- Une vue nord-ouest placée d'après le GPS d'une photo (`ext_nord-ouest_gps108`) a été rejetée : le cadrage était moins bon que celui de la caméra du modèle « Le nord à pleine mer ».
- Les 13 caméras de `Films/Atelier/Cameras-des-deux-films.blend` n'ont pas été rendues séparément, pour rester sous la limite d'environ 25 rendus. Les caméras numérotées de la maquette couvrent les mêmes lieux (baie, Grande Rue, Grand Degré, portail, chœur, Gros Piliers).
- Le benchmark porte sur la maquette de `main`. La branche distante `rue-fidelite-photos` contient déjà des compléments d'après photos (Grande Rue, six zones) qui corrigent peut-être une partie des écarts du Village.
- Le GPS de nombreuses photos de Commons est approximatif. Plusieurs photos ont une position par défaut identique, et les coordonnées Blender du manifeste ne sont qu'un indice.

Fichiers : `benchmark_results.csv` (une ligne par écart, 50 lignes), `renders/` (rendus bruts et `renders.jsonl` avec pose, focale et durée), `pairs/` (25 paires), `../tools/benchmark/`.
