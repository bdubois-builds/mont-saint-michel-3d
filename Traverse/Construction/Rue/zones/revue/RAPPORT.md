# Zone `revue` — relecture des pans de bois de la première vague

**Passage** : rien de neuf en travers de la rue sous 2,6 m. La façade ajoutée à 009 avance de 0,35 m à partir de 2,70 m du sol, au coude (s ≈ 50).

**Écarts constatés** (43 vues rendues deux fois, planches regardées une à une ; détail par maison dans `REVUE.md`) :
1. Étages en bois : 8 façades sur 12 montaient un à deux étages de trop, jusqu'à l'égout de la maquette (042 : 4 pour 3 ; 039 rouge et gris-vert : 3 pour 2 ; 077 et 009 : 2 pour 1 ; 011 essentage et hôtel : 3 pour 1 ; 089 : 3 pour 1 visible).
2. 009 : seul le petit côté (3,6 m) était habillé et son rectangle dépassait des rampants du pignon. La grande façade verte de t093 restait en pierre.
3. Vitrages clairs lus comme des panneaux, sur toutes les façades. Essentages de 011 et 088 lus comme un enduit taché.
4. Trames : croix et écharpes là où les photos montrent une grille (042), des potelets serrés (009, 039 gris-vert, 013) ou de grands panneaux (077).

**Corrigé** (`corrections/rue.json`, `corrections/rue-haut.json`, à poser à la place des originaux ; seules les façades changent) :
- Étages bornés sur 10 façades, dont une ajoutée, « 009 • façade sur le coude » (7,5 m). Haut fini en ardoise (6) ou par le mur d'origine (4).
- Vitres sombres, appuis, trames par maison, lambrequin et rangs de bardage sur 011, rangs sur 088, bois de 042 éclairci.
- Verdicts : 10 corrigées (dont 4 avec une réserve), 088 pignon à reprendre, 088 sur rue corrigée en partie, auvent de 013 et maison 041 conformes.

**`rue.py`** (`zones/revue/rue.py`) : 14 clés optionnelles par façade (`etages`, `h_etage`, `haut`, `nu_haut`, `toit`, `lucarnes`, `eviter_baies`, `potelets`, `croix`, `echarpes`, `appuis`, `vitre`, `lambrequin`, `rangs`) et `cle_scene()` pour les noms de collection de plus de 63 octets.

**Vérifié, et comment** :
- Rétrocompatibilité : essai à blanc des sept configurations d'origine avec l'ancien puis le nouveau `rue.py`. 197 lignes `RUE` des deux côtés, aucun `Traceback`, 33 collections aux mêmes comptes (208 objets et 18 293 faces pour les sept habillages, 388 278 faces de gabarits) et à la même empreinte de géométrie, journaux identiques (`pod/retour/comparaison-A-B.txt`).
- Le fichier livré ne diffère du fichier essayé sur le pod (`b6b65aa2…`) que par son en-tête : arbres syntaxiques égaux hors documentation. Avec les corrections : 198 lignes `RUE`, aucun `Traceback`, 31 collections sur 33 inchangées, journaux dans `corrections/*.journal.json`.
- Banc hors maquette (`essais/banc.py`) : géométrie identique sur trois façades sans clé nouvelle, plantage de l'ancien `rue.py` reproduit sur un nom long, corrigé. Rejoué sous Blender 4.5.17.

**Douteux ou non traité** :
- Observé sur photo, jamais mesuré : tous les nombres d'étages ; 042 (2 ou 3), 089 et 013 restent incertains. Interprété : hauts bardés d'ardoise et lucarnes, dessin des trames, mur d'origine laissé au-dessus de 011 et de 089.
- 088 : pointe du pignon et angle à reprendre dans `haut.py`, teinte trop sombre. Rez-de-chaussée de 009 et de 077. Enseigne de 031 devant un appui. Huit objets muraux sur menuiseries non vus. Hauteur d'égout de `relever_facade` sensible à `rdc`. Pignon à pans de bois non fait.
- Les vues fisheye du haut de la rue cadrent mal les étages : 011, 089, 031 et 013 sont jugées sur les vues rapprochées.

**Hors de mon dossier** : j'ai installé puis retiré le module `bpy` 5.1.0 par `pip` pour le banc local. `pip` avait ramené `numpy` à 1.26.4 ; je l'ai remis en 2.5.5 (version d'avant inconnue). `cython` et `zstandard`, venus avec `bpy`, restent installés.

**Coût** : pod `s60j0xl81uh2ag` (RTX PRO 4500 Blackwell, 0,72 $/h), du 9 décembre 2026 02:05:43 à 02:43:25 UTC, soit 37,7 min sur 75 et environ 0,45 $ (calculé ; l'API de facturation ne publiait encore rien). Terminé, `get-pod` répond 404. Tripo : aucune génération.
