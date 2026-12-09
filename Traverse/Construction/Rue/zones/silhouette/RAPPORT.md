# Zone « silhouette » — le Mont vu de la grève et du gué

**Vues** : 10 positions (`vues-silhouette.json`), 9 images GoPro de thosam (14 juillet 2024, grève nord-est → sud) et la photo de téléphone m075 (msm50170, 2023, face sud depuis le gué, `fov` 70 recadré au carré). Les 27 images amcrepin de la passerelle (y < −120) regardent vers le sud, dos au Mont : inutilisables pour la silhouette.
**Calage, à connaître** : `fish` 17.7 ne cadre pas ces images de grève. Sur t067 le soleil (azimut calculé ≈ 275° à l’heure de la prise de vue) est au centre et la flèche, à 66° de l'axe, est dans l'image : le champ dépasse 122°. J'ai rendu en équisolide 14 mm, cap recalé sur la flèche ; la projection réelle n'est pas radiale, le recalage reste à quelques degrés près. La position GPS de m075 est douteuse (premier plan décalé de 10 à 20 % de la largeur).
**Sol** : aux 9 positions de grève le rayon de `vues.py` touche « Pleine mer • niveau illustratif » (5,93 à 5,98 m), pas le sable (3,0 à 4,6 m) : l'état de référence (image 398) est à marée haute, les photos à marée basse. À m075 il touche « Le gué • grève et esplanade » (7,04 m).

## Écarts constatés (photo contre rendu AVANT), par impact
1. **Arbres** (observé) : au pied des remparts nord-est, entre tour du Nord et tour Boucle, les photos t002/t017 montrent un couvert haut qui cache le bas de la courtine ; la maquette n'y a que quelques sujets. Le bois du versant nord existe (812 instances) mais ses feuillus font 7 à 8 m de médiane, il ne monte pas au pied de la Merveille. Au sud, grands arbres des terrasses et buissons du rocher de l'Avancée manquent (t067, m075).
2. **Souches de cheminée** (mesuré sur le maillage) : les 122 souches du modèle mesurent 0,3 × 0,3 × 0,4 m, invisibles de la grève ; 31 maisons sur 78 n'en ont aucune. Les photos t017/t031/t043 montrent une souche massive à chaque pignon.
3. **Pavillon de la tour du Roy** (observé sur t064, t067, t069) : mât et drapeau absents.
4. **Teintes** (non traité) : remparts trop sombres et bruns, ardoises trop bleues, rocher gris à plaques d'herbe au lieu d'ocre brun, feuillage vert clair, volets clairs sur l'hôtel au pied de la tour du Roy (aucun sur la photo).
5. Volumes : remparts, tours, poivrières, bastion, chevet, flèche et lignes de toits concordent ; aucun bâtiment manquant ou en trop repéré à cette échelle.

## Construit (`silhouette.py`, collection « Silhouette • compléments d’après photos », ajouts seulement)
- **135 souches**, 6 080 triangles, un maillage : 122 enrobent une souche existante (position du modèle, la petite reste à l'intérieur, rien n'est masqué ni supprimé), 13 neuves aux bouts des faîtages de 9 maisons qui n'en avaient pas (chapelle exclue). Dimensions, 15 % de brique et mitrons : interprétés.
- **82 arbres** en 4 massifs (15 pied des remparts nord-est, 45 haut du versant nord, 10 terrasses du sud-est, 12 rocher de l'Avancée), instances de 3 copies assombries des feuillus de la pépinière (22 992 triangles partagés). Emplacements observés sur photo, nombre et tailles interprétés.
- **Pavillon** : mât de 10,5 m et drapeau de 4,2 × 2,7 m sur la terrasse de la tour du Roy (support « Placettes • 5 », 17,17 m), 118 triangles.

## Vérifié
- Journal `rue-silhouette.journal.json` : chaque arbre est posé sur le relief seul (arbre BVH de « Versants et grève du Mont »), refusé sous un pavé, une marche, un mur ou une maison, sous 6,6 m (mer) et à moins de 9 à 10 m de l'échauguette nord et de la tour du Nord. Pied calé sur les 443 feuillus du projet (origine au sol, écart médian 0).
- Plans de dessus `rendus/dessus-avant.jpg` et `dessus-apres.jpg` (0,2 m par pixel) ; 10 rendus AVANT et 10 APRÈS aux mêmes positions (1440 × 1080, 64 échantillons) ; planches `rendus/silhouette-avant-apres.jpg` et `-2.jpg`.

## Reste douteux ou non traité
- Pied des remparts nord-est : 15 arbres posés sur 34 demandés, le terrain de la maquette y est sous le plan d'eau ; le couvert reste plus maigre que sur les photos.
- Terrasses du sud-est : emplacement déduit de la seule photo m075, dont la position est incertaine.
- Les arbres neufs sont des obstacles que la grille de marche ignore ; aucun n'est sous un pavé, mais la distance latérale aux sentiers n'est pas contrôlée.
- Lucarnes, teintes, volets de l'hôtel, cèdre des Fanils, marée basse : non traités. Wikimedia Commons non consulté (la marche GoPro suffisait).

## Coût
Pod `40wy2kfsp79i8s` (RTX PRO 4500 Blackwell, 0,72 $/h) : créé à 00:50:17 UTC, terminé à 01:18 UTC, soit 28 min ≈ 0,34 $ ; `get-pod` répond 404 après terminaison. Tripo 3D : 0 génération.
