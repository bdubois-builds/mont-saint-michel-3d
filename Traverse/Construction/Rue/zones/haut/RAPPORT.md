# Zone `haut` — Grande Rue de s=100 à s=249

**Écarts constatés** (20 vues fisheye AVANT face aux photos t105 à t135, 5 vues de contrôle rectilignes) :
1. Aucun bois en façade côté est, alors que les photos montrent quatre pans de bois et deux maisons bardées d'essentes.
2. Pas de guirlandes de fanions de s≈115 à s≈165 (t107 à t116), peu de lanternes, ni jardinières ni pots au pied des murs. Enseignes et devantures existent déjà de s=105 à 175 : quatre enseignes ajoutées seulement.
3. Volées du haut : marches, murs de jardin et arbres existent déjà. Manquaient la main courante de la première volée (t122), les plantes au pied de 031 (t124, t125), les fleurs qui dépassent du mur de jardin (t128, t129), l'auvent de 013 (t127).

**Construit** (collection « Grande Rue haute • habillage d’après photos », 7 380 triangles en bpy, objets Tripo instanciés) :
- Pans de bois : **011** partie haute, s 107–110 (3,15 m), bois `#86867f`, hourdis `#e9e9e3` ; **089**, s 177–183 (6,9 m), `#4a4441` / `#efeee9` ; **031**, s 197–202 (5,7 m), `#7d7873` / `#f0f0ec` ; **013** corps sur rue, s 206–211 (5,55 m), `#4a3f36` / `#ecebe6`, surplomb 0,40 m.
- Essentages (`type: essentage` du rue.py mis à jour) : **011** partie basse, s 103–107, `#86847d` ; **088** sur rue (8,25 m) et pignon sud (5,4 m), `#5b5049`.
- Module `haut.py` : auvent d'ardoise sous 013 (3,3 m) ; pointe du pignon de 088, profil lu sur le mur en 21 colonnes ; main courante en fer de la première volée (4 potelets, 3,0 m) ; 4 touffes de roses trémières sur la terrasse derrière le mur de jardin (s 214 à 222).
- 25 objets : 4 enseignes, 6 lanternes, 5 porte-menus, 2 jardinières de mur, 5 pots, 1 banc de granit, 2 roses trémières. 9 guirlandes de fanions (blancs, un peu de bleu et de rouge).
- Tripo 3D, 4 générations : `enseigne-poisson`, `jardiniere-mur`, `banc-granit`, `roses-tremieres` (11 500 à 21 800 triangles ; tâches dans `kit/tripo_taches.json`, aperçus dans `kit/apercu/`).

**Relevé documentaire** (`zones/releve/maisons.json`) : retenues 011 (essentage puis pan de bois), 088 (essentage), 031 et 013 (pans de bois) ; 037 laissée en pierre. Il concorde avec ma lecture des photos sur ces cinq façades. Teinte du relevé reprise pour 013 et pour les deux essentages. Pour 011 et 031 j'ai gardé mes teintes lues sur t107 et t124, plus claires que les siennes (`#6d6d68`, `#5d5d58`, consignées dans la configuration). 089 n'est pas dans le relevé : elle repose sur ma seule lecture de t120.

**Vérifié, et comment** :
- Mesuré : les 48 lignes de `rue-haut.journal.json` (passe finale) donnent support, longueur et sol de chaque ouvrage ; aucun « mur introuvable », aucun « objet écarté ».
- Observé : maisons identifiées par la suite des façades (retrait au muret après 011, pignon de pierre en saillie entre 031 et 013, volées de marches), puis rendus APRÈS relus vue par vue (`rendus/haut-avant-apres.jpg`, `rendus/haut-controles.jpg`).
- Corrigé en quatre passes : pan de bois de 031 qui coupait les fenêtres du rez-de-chaussée, main courante qui barrait une porte, roses posées sur un appui de fenêtre, porte-menu sur un vitrage, essentage rectangulaire qui dépassait du toit de 088.

**Douteux** :
- 089, confiance moyenne et hors relevé. Étendue de 013 dans sa coque (5,5 m après le pignon de pierre). 011 hôtel réduit à 3,15 m par la longueur de la coque.
- La maquette est plus haute que les maisons réelles : 011 et 089 portent trois niveaux de bois, 013 deux, quand les photos montrent un étage sous le toit.
- 088 : le bas de l'essentage est 2 m plus bas sur le pignon que sur la rue (sols différents), ressaut à l'angle ; l'enseigne « Au Pèlerin » de la maquette y reste accrochée, son attache noyée dans le bardage.
- Sous l'auvent de 013 il reste 2,3 à 2,85 m de passage, dans une rue de 2 m de large ; la grille de marche n'a pas été testée.

- **Interprété** : dessin des colombages, des ferronneries et de l'auvent ; motifs des enseignes (aucune enseigne réelle reproduite) ; roses trémières à la place des hortensias du jardin ; baies neuves des étages, sans rapport avec celles de la maquette qu'elles masquent.
- **Non traité** : 012 Archéoscope, dont l'étage paraît à pans de bois sur m081 (une seule vue nette) ; grille en fer de s≈232 (t132) ; garde-corps devant 031 (t124) ; panneaux et grille du sommet (t133 à t137) ; rien au-delà de s=223. Aucun .blend enregistré : l'habillage se reconstruit avec `rue.py` et `rue-haut.json`.
- **Coût** : pod `ghe46yohrqt0n5` (RTX PRO 4500 Blackwell, 0,72 $/h), du 9 décembre 2026 00:28:17 à 01:07:25 UTC, soit 39 min et environ 0,47 $ ; terminé, `get-pod` répond 404. Tripo : 4 générations sur 8 autorisées, crédits non relevés.
