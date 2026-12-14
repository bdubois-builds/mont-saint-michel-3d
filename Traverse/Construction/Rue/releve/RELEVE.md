# Relevé des façades du bourg — rôle `releve` (8 décembre 2026)

**Méthode.** (1) Textes : liste Wikipédia des MH (https://fr.wikipedia.org/wiki/Liste_des_monuments_historiques_du_Mont-Saint-Michel), articles Wikipédia des maisons (Artichaut, Sirène, Licorne, auberge Saint-Pierre, Mouton Blanc, Chapeau Blanc, Truie-qui-File, logis Tiphaine, Vieux Logis, Pot de Cuivre, Maison verte, hôtel Saint-Pierre) et notices POP/Mérimée (ex. https://pop.culture.gouv.fr/notice/merimee/PA00110475). Les notices MH ne donnent que l'étendue de la protection, jamais le matériau. Les API Wikimedia ont répondu 429 (limite de débit) : Commons n'a pas pu être parcouru. (2) Photos : marche GoPro `vues_thosam.json` projetée sur `axe_grande_rue.json` (s, côté), regardée en planches et recadrages. (3) Appariement : la sonde (`inv/sonde.json`) donne l'objet touché à 3,6 m de chaque côté à l'abscisse de la photo ; les baies « Maison.0NN » sont rattachées à leur coque par le parent dans `inventaire.json`.
Mesuré : positions s des coques (sonde). Observé : type, couleurs, étages (photos, couleurs à ±10 %). Source écrite : uniquement Sirène, Artichaut, et la présence de pans de bois chez le Chapeau Blanc.

| Façade | Objet | s, côté | Type | Bois / hourdis | Ét. | Confiance |
|---|---|---|---|---|---|---|
| Sirène | 041 | 60 g | pan de bois | #3a2e26 / #ece8de | 2 | forte (texte + photo) |
| Artichaut (enjambe la rue) | galerie, pas de NNN | 36-40 | essentage | gris #7d7a72 | 1 | forte (texte + photo) |
| « Les Lutins », coude | 009 | 55 d | pan de bois | #3f7a72 / #eee2bc | 2 | forte |
| Maison rouge, clés croisées | 039 | 60 d | pan de bois | #6e2a2a / #e6dcc6 | 2 | forte |
| Face à la placette | 042 | 54 g | pan de bois | #6b5a4a / #e9e6dc | 2 | forte |
| « BAR / PIZZAS » | 039 (nord) | 66 d | pan de bois | #7f938a / #ebe8df | 2 | moyenne |
| Coude bas | 077 | 47 d | pan de bois | #4a504c / #e9dba6 | 1 | moyenne |
| Mouton Blanc, partie basse | 011 | 106 d | essentage | #86847d | 1 | moyenne |
| Mouton Blanc, « HOTEL » | 011 | 111 d | pan de bois | #6d6d68 / #ebe8df | 1 | moyenne |
| Après Saint-Pierre | 088 | 169 d | essentage | #5b5049 | 2 | moyenne |
| Haut de la rue | 031 | 198 d | pan de bois | #5d5d58 / #eeeeea | 1+pignon | moyenne |
| « Stella Maris / Logis St-Symphorien » (OSM) | 013 | 206 d | pan de bois | #4a3f36 / #ecebe6 | 1 | moyenne |
| Lettres « Auberge Saint-Pierre » | 010 | 71 d | pierre | — | — | moyenne |
| La Vieille Auberge | 037 | 136 d | pierre | — | — | moyenne |

**Ce que l'établi devient.** 041 = Sirène : confirmé par le texte (côté ouest, deux étages en encorbellement). 042 et 039 : confirmés par les photos.
**Contradictions.**
- 077 : le hourdis jaune pâle est confirmé, mais le bois paraît gris ardoise foncé et non vert d'eau. Le vert canard appartient à 009 (« Les Lutins »), la maison vue de face au coude, qui n'a pas de pan de bois dans la config actuelle.
- La coque 039 semble réunir deux façades réelles : la maison rouge (s≈57-63) et une maison gris-vert (s≈63-67).
- L'objet 010, nommé d'après OSM « Restaurant L'Auberge Saint-Pierre », montre une façade de pierre (lettres de l'hôtel). L'enseigne aux clés de saint Pierre pend à la maison rouge (039). Le bâtiment classé « ancienne auberge Saint-Pierre » n'est donc pas identifié avec certitude.
- OSM attribue PA00110494 à La Vieille Auberge ; la liste Wikipédia donne PA00110494 = « maison Lacorne ».
- Authenticité : un article de presse (extrait de recherche seulement, https://www.calameo.com/books/0043926199fe8f881303b) dit que la plupart des pans de bois et encorbellements « ne sont absolument pas d'époque » et que seule la Sirène a gardé sa façade en bois du XVIe s. Wikipédia (https://fr.wikipedia.org/wiki/Le_Mont-Saint-Michel, d'après Leloup 2004) note que la mise en couleur des façades ne permet pas toujours de distinguer pan de bois et pierre. Pour la maquette, c'est l'aspect actuel qui compte.

**Inconnu / non retenu.**
- Hôtel de la Licorne : angle de la Grande Rue et de la première venelle, inscrit MH ; matériau de façade non trouvé.
- Maison du Chapeau Blanc : une partie à pans de bois est classée, dans les venelles au sud-ouest du cimetière, mais sans emprise OSM nommée : non localisée dans la maquette.
- Truie-qui-File, logis Tiphaine, Vieux Logis, Pot de Cuivre, Escu de Bretaigne, Dauphin, Pigeon Blanc, Trois Étoiles : aucun texte sur le matériau, et les photos de la marche n'en montrent pas les étages.
- Une maison à pans de bois blancs en encorbellement apparaît à droite juste après la porte du Roy (t088, s≈8-13). La sonde n'y touche aucune maison : elle n'a pas été identifiée.
- De s=73 à 150, les photos ne montrent que des rez-de-chaussée de pierre : les étages de 080-083, 043, 061-068, 092-094 et 017 restent inconnus.
- Les photos Wikimedia Commons et Panoramax d'autres auteurs (vues de face) restent à consulter quand l'API répondra.
