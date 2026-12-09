# Zone « avancée » — cour de l'Avancée, porte du Boulevard, début de la Grande Rue (deuxième vague)

**Passage (films)** : rien de neuf en travers du passage à moins de 2,6 m. Les Michelettes avancent de 2,2 m depuis le mur sud de la cour (le flux reste au milieu) ; drone-03 n'est pas concerné.
**Sources** (consultées, aucun pixel reporté) : Panoramax CC BY-SA 4.0, thosam 14/07/2024 (t076 à t092), amcrepin 29/09/2024 (f5a64516, b1f8cdcc) ; POP Palissy PM50000715 ; https://www.wikimanche.fr/Michelettes_du_Mont-Saint-Michel ; https://linnamuuseum.ee/JaanMarss/juhendid/Tulirelvad/andmebaas/Renaud%20Beffeyte/mus-pea2.html (longueurs 2,17 et 3,64 m, calibres 41 et 51 cm) ; https://www.lamanchelibre.fr/actualite-1142574-le-mont-saint-michel-les-michelettes-vont-retrouver-leur-mont (retour annoncé le 9/12/2024) ; https://commons.wikimedia.org/wiki/File:Cannons_abandonded_by_Thomas_Scalles_at_Mont_Saint-Michel.jpg (2009).

## Écarts constatés (rendus avant, première vague appliquée)
1. **Coursive nord de la cour** : la maquette la porte déjà au bon endroit (platelage à 1,5 m, escalier à l'ouest), mais en barreaux de 3 cm, lisses et pieds de 9 cm très sombres, lus comme du métal noir. Photos : charpente grise, planchettes serrées, poteaux forts. **Traité.**
2. **Deux bannières bleues** sur la face ouest de la porte du Boulevard : absentes de t077, t078, t079 et des deux photos amcrepin. **Confirmé, masquées.**
3. **Michelettes** : absentes de toutes les photos, et pour cause : enlevées pour restauration de 2017 à décembre 2024 (toutes les photos du secteur datent de 2024). Sources : « première cour », « porte de l'Avancée ». **Posées**, emplacement interprété.
4. Grande Rue s = 0 à 45 : guirlandes de fanions (t088, t089, t091) et bornes de propreté doubles dans une niche du rempart (t089, t090). **Traité.** Lanternes, porte-menus, pots : déjà dans la maquette ou non attestés ici ; rien ajouté.

## Construit (`avancee.py`, collection « Cour de l’Avancée • compléments d’après photos ») — 7 objets, 2 612 triangles propres + 2 instances d'un tube Tripo de 15 964 triangles
- **Coursive** (2 292 tri) : sur la ligne des anciens barreaux, mesurée (2,5 ; −108,95 ; 8,82) → (12,15 ; −105,75 ; 8,54) : 59 planches, rive, sablière, 8 poteaux porteurs à contrefiche, garde-corps de 1 m à 86 planchettes ; garde-corps de l'escalier sur sa ligne mesurée. Bois « chêne grisé » dérivé de « Village • Bois ancien ». 134 îlots masqués (1 608 tri), portes du mur conservées.
- **Michelettes** (248 tri + 2 instances) : tube de fer cerclé (Tripo, `kit/tube-bombarde.glb`, 3,55 m, Ø 0,67 m), deux cales trapézoïdales de granit par pièce, deux boulets de pierre (r 0,20–0,22 m), disposition de la photo de 2009. Le gabarit `bombarde` du kit commun est écarté : tube posé sur un lit de bois avec boulets soudés, contraire à la photo.
- **Bannières** : 20 îlots masqués (toiles, hampes, fleurs de lis ; 280 tri). **Fanions** : 2 guirlandes (s 23,5 et 42,5). **Bornes de propreté** (72 tri) à s 29,5, côté rempart.
- Collection : rue.py écrit la clé de scène « Habillage • <collection> », limitée à 63 octets ; la configuration porte un nom court (« Avancée • compléments ») et le module renomme la collection (journalisé). À corriger par le rôle `revue` dans rue.py.

## Vérifié, et comment
- Deux sondes par rayons et îlots (`sonde_avancee.py`, `sonde2.py`) : sols de la cour (7,0 à 7,9 m NGF), murs nord et sud, géométrie de la coursive et des bannières.
- Quatre passages APRÈS (1re vague + `rue-avancee.json`, 14 vues puis 9) : journal `RUE` sans échec au dernier passage. Corrigés en route : bois trop sombre, puis trop clair ; `calc_normal` ; clé de 63 octets ; fanion avancé de 3 m. Planche `rendus/avancee-avant-apres.jpg` (t077, a-f5a6, c-michelettes, t090), rendus dans `rendus/avant/`, `rendus/apres/`.
- **Mesuré** : lignes et niveaux de la coursive, murs, sols. **Observé** : bois de la coursive, absence des bannières, fanions, bornes. **Interprété** : sections et rythme des bois, place des Michelettes (le long du mur sud, x ≈ 7 à 11), hauteur des cales, nombre de boulets.

## Non traité ou douteux
- Emplacement actuel des Michelettes non sourcé (aucune photo postérieure à décembre 2024 trouvée) ; position à confirmer sur place.
- Deux écus de pierre restent seuls sur le mur à la place des bannières : objet introuvable par la sonde, non masqués.
- Marches de l'escalier en pierre (bois sur les photos) ; rampe sombre du second escalier près du corps de garde ; corps de garde des Bourgeois, vantaux et herses non repris (les vantaux de bois ouverts du Boulevard existent déjà).
- Vues amcrepin recalées à l'œil (GPS du téléphone faux de plusieurs mètres) ; les bornes sont dans la niche la plus proche de t090.

## Coût
Pod `r8v07w5stz9vly` (MSM-avancee, RTX PRO 4500 Blackwell, 0,72 $/h) : créé 01:56:23 UTC, terminé 02:24:58 UTC, 28,6 min ≈ 0,34 $ ; `get-pod` → 404 vérifié. Tripo 3D : **1 génération** (tâche `01a25886-3eb5-70b3-9b7d-233a0a2d7cbb`).
