# Relevé des maisons, deuxième vague — agent `maisons` (8 décembre 2026)

**Méthode.** (1) Coordonnées des 56 entrées de la liste Wikipédia des MH converties en Lambert-93 puis dans le repère du projet, et projetées sur `axe_grande_rue.json` (abscisse s, côté). Précision : une dizaine de mètres. (2) Photos Wikimedia Commons de chaque maison, regardées en vignette (consultation seule, aucun pixel reporté). (3) Rendus de la maquette (première vague appliquée) aux mêmes endroits et sondes par rayons (`mesure.py`). Mesuré : passage sous l'Artichaut, murs touchés. Observé : matériaux et teintes sur photo. Interprété : hauteur des étages en bois, trame.

| Maison | Objet | Place | Type observé | Ét. bois | Confiance | Construit |
|---|---|---|---|---|---|---|
| **Artichaut** (PA00110489) | galerie sur rue (existe déjà) | s = 38-41,5, au-dessus de la rue | essentage, lucarne à flèche | 1-2 | forte | volume déjà là ; 2 épis ajoutés |
| Chapeau Blanc (PA00110490) | 060 | ruelle des Pieds Rouges | pan de bois orangé, hourdis blanc, sur pierre, porte verte | 2 | moyenne | oui |
| Les Terrasses (PA00110504), face est | 084 | chemin de ronde est | étage à pans de bois brun, bande de fenêtres | 1 | moyenne | oui |
| Hôtel de la Licorne (PA00110469) | non identifié | s ≈ 38, droite | pierre (granit, pignon) | 0 | forte | non (pierre) |
| Logis Tiphaine (PA00110497) | — | au nord de Saint-Pierre | logis-tour de pierre | 0 | forte | non |
| Truie qui File (PA00110506) | 023 | rue de la Truie-qui-File | granit à arcades | 0 | forte | non |
| Piquerel (PA00110500) | 009 « Les Lutins » | s ≈ 53, droite | pan de bois vert | 2 | forte | déjà (vague 1) |
| Lacorne (PA00110494) = La Vieille Auberge | 037 | s ≈ 139, droite | pierre | 0 | forte | non |
| Pans de bois blancs après la porte du Roy | aucun volume | s ≈ 5-12, droite | pan de bois clair (t087, t088) | 1 ? | faible | non |
| Archéoscope | 012 | s ≈ 127-130 | pierre, étage peut-être en bois | ? | faible | non |
| Étages s = 73-150 | 080-083, 043, 061-068, 092-094, 017 | Grande Rue | inconnu | ? | faible | non |

**Ce qui change par rapport à la première vague.**
- L'Artichaut n'est pas absent de la maquette : l'objet « Maison de l’Artichaut · galerie sur rue » enjambe la rue de s = 38,0 à 41,5. Hauteur libre mesurée sous son plancher : 3,34 à 3,78 m ; largeur de rue sous le passage 3,9 à 4,1 m. Rendu et photo t091 concordent (passage voûté, mur de pierre à droite). Sa face ouest essentée, sa lucarne à flèche et sa toiture concordent avec la photo Commons. Rien n'est reconstruit.
- Son nom vient de ses épis de faîtage en forme d'artichaut (Wikipédia, d'après Legros 2005) : deux épis de plomb (Tripo 3D) sont posés aux bouts du faîtage retrouvé par rayons. Forme et place exacte interprétées.
- Licorne, Tiphaine et Truie qui File sont en pierre : pas de façade à pans de bois à poser.
- La maison 009 « Les Lutins » est la maison Piquerel ; la « maison Lacorne » de la liste MH est La Vieille Auberge (photo Commons de ce nom), ce qui lève la contradiction OSM / Wikipédia notée en première vague.

**Adresses consultées.**
- https://fr.wikipedia.org/wiki/Liste_des_monuments_historiques_du_Mont-Saint-Michel (coordonnées, références PA, vignettes)
- https://fr.wikipedia.org/wiki/Maison_de_l%27Artichaut ; https://fr.wikipedia.org/wiki/H%C3%B4tel_de_la_Licorne ; https://fr.wikipedia.org/wiki/Maison_du_Chapeau_Blanc ; https://fr.wikipedia.org/wiki/Logis_Tiphaine ; https://fr.wikipedia.org/wiki/Maison_de_la_Truie_qui_file_(Mont-Saint-Michel)
- Commons, fichiers vus en vignette : `Façade_ouest_de_la_maison_de_l'Artichaut_(Le_Mont-Saint-Michel,_Manche,_France).jpg`, `FranceNormandieLeMontSaintMichelHotelLicorne.jpg`, `Façade_de_la_maison_du_chapeau_blanc_(Le_Mont-Saint-Michel,_Manche,_France).jpg`, `Face_est_du_logis_Tiphaine_Raguenel_(Le_Mont-Saint-Michel,_Manche,_France).jpg`, `Maison_de_la_truie_qui_file.JPG`, `Façade_ouest_de_la_maison_Piquerel_(Le_Mont-Saint-Michel,_Manche,_France).jpg`, `FranceNormandieLeMontSaintMichelMaisonLacorne.jpg`, `Façade_est_de_la_maison_dite_Les_Terrasses_(Le_Mont-Saint-Michel,_Manche,_France).jpg`, `Terrasse_de_l'hôtel_Saint-Pierre_(…).jpg`, `Porte_de_l'ancienne_maison_de_l'éperon_(…).jpg` (préfixe https://commons.wikimedia.org/wiki/File:).
- Non obtenues (limite de débit 429) : Escu de Bretaigne, Salle Jeanne d'Arc, maison sur la Grande Rue et les remparts. Notices POP citées d'après Wikipédia, non ouvertes.
- Panoramax (CC BY-SA 4.0) : t087, t088, t090, t091 (thosam) ; 375755db, 3fe69ba1, 7f6bfa43, 2612072f, 55b7918c, 0aac726a, 74cd5c3f, 0e5f2197, 09a72a26, a136eae5, dfc6d701, 8ca13072, 5853b905, 3cf7bcbe.
