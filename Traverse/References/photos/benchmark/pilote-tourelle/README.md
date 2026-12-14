# Pilote : tourelle d’escalier de l’abbatiale

Branche `pilot/tourelle-escalier` (depuis `main`). Un seul objet modélisé, pour juger la méthode avant de l’étendre.
Script : `Traverse/Construction/tourelle_escalier.py` — à jouer **après** `tour_croisee.py` et `bras_transept.py` (PR #3), dont il reprend le repère et contre lesquels il vient s’engager.
Rendus Workbench (comme les PR #2 et #3) ; avant et après avec les mêmes caméras, estimées à l’œil (pas d’EXIF ni de calibration).

## Ce qui a été construit
« Tourelle d’escalier • fût, corniche et cône » : 32 108 faces, 0 nouveau matériau (granit de la façade occidentale, ardoises du village, or bruni, verre en losanges, plomb, noir).
- fût bas Ø 4,66 m, 37 assises irrégulières (0,25–0,41 m), joints creux, coupes de pierres décalées ;
- plinthe-larmier et glacis à deux assises (92,20 → 92,85 m) ;
- fût haut Ø 3,86 m, 19 assises régulières de 0,27 m ;
- corniche moulurée, égout débordant (r 2,21 m à 98,47 m), cône d’ardoise à coyau puis pente de 66°, rangs d’ardoises en ressaut ;
- épi : bague de plomb, tige, bouton et croix dorés, jusqu’à 103,62 m ;
- une fente vitrée en losanges (fût bas, ouest, 87,07–87,93 m) et un petit jour (fût haut, sud, sous la corniche) ;
- fût coupé dans l’épaisseur des murs du bras sud et du bas-côté auxquels il est engagé ; tour complet au-dessus de 96,4 m ;
- retrait de l’ancienne tourelle du scan : 1 797 faces (Abbatiale) + 85 (Tribunes), en épargnant les parements voisins (test sur les normales).

## Contrôle LiDAR (dalle IGN 0367-6847) — `lidar_controle_tourelle.png`
| Cote | LiDAR | Modèle | Écart |
|---|---|---|---|
| Axe (u, v) | −5,99 ; −12,04 | −6,00 ; −12,02 | 2 cm |
| Rayon fût haut (médiane 93–97 m) | 1,89–1,90 | 1,93 | +4 cm |
| Rayon fût bas (médiane 85–92 m) | 2,27–2,34 | 2,33 | ≤6 cm |
| Retraite | entre 92,0 et 93,0 (saut à 92,5) | 92,20–92,85 | — |
| Rayon d’égout (p95, 98,4–98,8 m) | 2,21 | 2,21 | 0 |
| Cône z à r = 0,5 / 1,0 / 1,5 / 2,0 (scan) | 101,82 / 100,67 / 99,58 / 98,78 | 101,83 / 100,70 / 99,62 / 98,84 | ≤6 cm |
| Sommet (épi) | 103,58 | 103,62 | +4 cm |
Diamètre et hauteur : dans la tolérance de 0,3 m, largement.

## Triptyques (photo / avant / après)
- `compare_01_fleche065.jpg` — Zairon, CC BY-SA 4.0 ; `compare_02_fleche064.jpg` — Giorgio Galeotti, CC BY 4.0 ; `compare_03_fleche020.jpg` — AlSepPhoenix, CC BY 4.0 (Wikimedia Commons). Les triptyques tirés de photos CC BY-SA sont diffusés sous la même licence.
- La comparaison avec la vue de drone YouTube reste hors dépôt.
- `hero_tourelle.jpg`, `detail_corniche_cone.jpg` : Workbench avec ombres.

## Auto-évaluation
**Conforme (mesuré)** : emprise, diamètres des deux fûts, hauteur de la retraite, égout, profil du cône avec son coyau, sommet. Le fût s’engage dans les murs ; les balustrades de la nef et du bas-côté (PR #3) viennent mourir contre lui.
**Conforme aux photos, cotes estimées** : glacis à deux assises sur plinthe, appareil (gros et irrégulier en bas, petit et régulier en haut), corniche, épi doré, fente en losanges.
**Supposé ou incertain** :
- la position exacte des jours (azimut ±15°, hauteur ±0,5 m) : les photos ne sont pas calibrées et le LiDAR ne voit pas les ouvertures ; il peut y en avoir d’autres côté est, invisible sur les photos ;
- le dessin de la corniche et de l’épi : restitué d’après des photos à 10–20 m, pas d’après un relevé ;
- le pied (80 m) : caché par le promenoir et les bâtiments bas, jamais vu ;
- la teinte : un seul granit uniforme. Les photos montrent un fût bas plus sombre, des pierres de couleurs variées et des lichens jaunes. Il faudrait un matériau dédié, ce qui fait sortir de la règle « aucun nouveau matériau » ;
- pas d’escalier à vis intérieur (invisible de l’extérieur) ; au-dessus de 96,4 m, le fût traverse le comble du bras (13 impacts de rayons entre 97 et 99,5 m, sous le toit) : à vérifier avec la charpente intérieure chargée.
- Document ancien du dossier plans/ (Gout 1910, fig. 66) : il confirme la silhouette (fût, cône) et une balustrade du bras plus basse que le haut de la tourelle. Corroyer n’a pas de planche de cette tourelle.

**Écart hors tourelle (non modifié, à reprendre dans la PR #3)** : au sud de la tourelle, `bras_transept.py` (v2) monte la balustrade du mur ouest du bras sud à 97,45 m. Le LiDAR mesure l’arase à **94,1–94,5 m** sur v = −21 à −14 (35 à 51 points par mètre), et l’égout du toit remonte à 45° depuis 94,2 m. Les photos 064, 065, 020 et Gout 1910 placent aussi cette balustrade vers le bas du fût haut. Au nord de la tourelle, 97,4–97,5 m est juste. C’est l’écart le plus visible sur les triptyques. Les murs voisins restent ceux du scan, flous.
