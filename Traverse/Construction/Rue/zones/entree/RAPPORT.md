# Zone « entrée » — de l'Avancée à la porte du Roy : fidélité aux photos de rue

**Sources consultées** (aucun pixel reporté) : Panoramax CC BY-SA 4.0, thosam 14/07/2024 (t075–t087), amcrepin 29/09/2024 (a023–a029), msm50170 07/02/2024 (m085). Rendus fisheye 17,7 mm aux 13 positions thosam + 3 vues de contrôle (`vues-entree.json`), avant et après.

## Écarts constatés (confirmés par rendu, par ordre d'impact)
1. **Sud de la cour du Boulevard** — confirmé : `029 La Terrasse` est un bâtiment de pierre fermé à fenêtres (3,4 m de haut) ; la réalité est une halle ouverte en charpente adossée à la courtine.
2. **Nord de la cour** — confirmé avec une nuance : la maquette a déjà une devanture carmin de 10,8 m à l'ouest (avec l'enseigne commerciale existante, laissée telle quelle) ; l'écart porte sur les 8,7 m à l'est (trois fenêtres à volets verts au lieu de la devanture vitrée rouge entre trumeaux de granit), sur l'absence de galerie vitrée à l'étage et sur les volets verts de toute la façade (aucun sur les photos).
3. **Pont-levis** — confirmé : platelage sombre posé en travers et garde-corps de métal noir, au lieu de planches claires grisées dans le sens de la marche et de garde-corps de bois à treillis prolongés par deux barrières en entonnoir.
4. Bas-relief de l'arche : la maquette a déjà un cadre sculpté avec écu et tresse ; écart mineur, non traité.

## Construit (`entree.py`, module bpy de `rue.py`, collection « Entrée • habillage d’après photos ») — 4 832 triangles
- **Halle** (1 104 + 336 tri) : emprise *mesurée* reprise de la maquette (rive sur cour 14,1 m), prolongée de 2,6 m jusqu'à la courtine (*interprété* : la maquette laissait un vide de 2 m) ; muret de granit, 5 travées de poteaux et aisseliers, sablière à 11,14 m NGF, 24 chevrons, appentis d'ardoise à 11,4°, 8 croix de Saint-André rouges, sol suivant la pente de la cour (*observé* pour la forme, *interprété* pour les sections). 3 lumières d'ambiance de 75 W (*interprété*). Six objets « La Terrasse » masqués (hide_render/hide_viewport).
- **Pont-levis** (204 + 956 tri) : 15 planches de chêne grisé sur l'emprise existante (2,3 × 3,1 m), 2 plats de fer, garde-corps à treillis (7 panneaux) et deux ailes (1,7 m au nord, 3,0 m au sud). Ancien platelage (180 tri) et garde-corps de métal (384 tri) masqués par modificateur Masque ; chaînes, flèches et herse conservées.
- **Devanture et galerie rouges** (1 404 + 828 tri) : 8,68 m de devanture en trois sections de châssis à petits bois entre quatre trumeaux, une porte ; galerie vitrée d'étage de 5,26 m en saillie de 0,5 m ; rouge = matériau « Bourg · Carmin » de la devanture existante ; cadre porte-menu rouge du kit (réemploi, `kit/porte-menu.glb`) sur le trumeau large. Volets verts de la façade sur cour masqués par modificateur (4 840 tri). **Aucune enseigne ni logo ajouté.**

## Vérifié, et comment
- Sonde par lancer de rayons (`sonde_entree.py` → `rendus/sonde.json`) : emprise de La Terrasse, droite du mur nord (résidu max 0,17 m), îlots du pont, saillie de 0,27 m des encadrements existants (d'où la devanture à 0,36 m).
- Essai à blanc `rue.py` : sortie 0, 14 lignes de journal, tout « construit » ou « masqué » (`rue-entree.journal.json`).
- Rendus avant/après comparés aux photos : `rendus/avant/`, `rendus/apres/`, planche `rendus/entree-avant-apres.jpg` (t082, t083, t085, t086). Deux itérations (halle trop sombre et sol trop haut corrigés à la seconde).

## Non traité ou douteux
- Halle : profondeur (12,3 m à l'ouest) et pente du toit interprétées ; aisseliers droits (courbes en réalité) ; le comptoir-kiosque de l'extrémité est n'est pas reproduit (il porte une enseigne) ; lumières d'ambiance à valider.
- Devanture : rouge plus sombre que sur les photos ensoleillées ; galerie droite (arrondie près du pont en réalité) ; la fenêtre d'étage à l'ouest de l'enseigne reste en pierre.
- Pont : les ailes sont posées sur le pavé (la maquette n'a pas de fossé) ; elles restent hors du couloir de 3,1 m du tablier, mais la grille de marche n'a pas été recalculée.
- Les masques ajoutent un groupe de sommets « Entrée • masqué » et un modificateur à quatre objets existants (en mémoire seulement ; rien n'est supprimé ni enregistré).
- Cour de l'Avancée (t077–t079), vu mais non traité : escalier et coursive en bois réels contre balustrade de métal noir dans la maquette ; deux bannières bleues sur la porte du Boulevard absentes des photos. t087 : devantures bleu sombre du début de la Grande Rue.
- Axe : `axe-entree.json` part de (1,47 ; −116,35), bout réel du Cours de l'Avancée (départ à (2 ; −114) = chaîne en zigzag). Position t081 décalée (rendu sous l'arche).

## Coût
Pod `xyx0evgdz0eu2t` (MSM-entree, RTX PRO 4500 Blackwell, 0,72 $/h) : créé 00:32:19 UTC, terminé 00:59:25 UTC, disparition vérifiée (`get-pod` → 404) ; 27 min ≈ **0,33 $**. Tripo 3D : **0 génération** (objet du kit réemployé).
