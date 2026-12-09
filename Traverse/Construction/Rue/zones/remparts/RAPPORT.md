# Remparts — rapport de zone (chemins de ronde de la Barbacane, Abbatial et des Remparts)

**Méthode.** 19 vues aux positions de photos : 14 GoPro thosam (t138 à t177, équisolide 17,7 mm) et 5 photos de téléphone msm50170 (m125 à m132, rectiligne 70°, recalées sur l'axe car leur GPS s'en écarte de 1,7 à 6,9 m). S'y ajoutent 3 vues de contrôle hors photo, 4 plans de dessus et 2 sondes par lancer de rayons (346 et 58 stations). Deux axes : `axe-remparts.json` (Chemin des Remparts, 346 m) et `axe-remparts-barbacane.json` (58 m).
## Écarts constatés, par impact visuel
1. **Barbacane, rive est** (t143, t146, t158, t161). Photos : haut mur de clôture en moellons, puis long bâtiment en moellons roux à grandes baies en plein cintre et portes cintrées. Maquette : mur enduit beige lisse, appentis à toit de zinc noir, fenêtre rectangulaire, porte verte. **Traité.**
2. **Chemin des Remparts, au nord** (t170, t171, t173 à t177). Photos : lampadaire en crosse, main courante claire, garde-corps à lisses d'acier rouillé à la tour du Nord. Maquette : aucune ferronnerie, et le bord sud de la plate-forme de la tour donne sur le jardin sans protection (vue de contrôle `c-nord`). **Traité.**
3. **Barbacane, rive ouest** (t143, t158, t161). Photos : rocher affleurant au pied du mur de soutènement. Maquette : parapet, bande d'herbe et terrasses. Non traité : ce parapet fait partie du maillage unique « Murets, terrasses et garde-corps », qu'on ne peut pas masquer par tronçon.
4. **Remparts de l'est** (m131, m132). Photos : parapet à hauteur d'œil, ouvertures rectangulaires régulières à son pied, dallage en opus incertum. Maquette : parapet de 0,85 à 1,15 m (sondé), pavés réguliers. Non traité.
5. **Placette sous l'échauguette** (t164, t166). Poteaux directionnels, panneau d'information, banc de pierre, corbeilles, grand arbre, exposition en contrebas : absents. Non traité.
6. **Détails non traités** : couronnements d'un seul tenant, sans joints (ils existent, je ne les ai pas refaits) ; chaperons arrondis au mortier (t169, t170) ; parapet nord plus haut (t171) ; dallage d'ardoise et escalier à redents de la tour du Nord (t175, t177) ; portail à piliers et grille (t141). La marée haute est l'état de référence des films.
## Construit
Collection « Remparts • habillage d’après photos ». Rien n'est supprimé ni masqué dans la maquette.
- `remparts.py` (401 lignes, bpy), 5 256 triangles en tout :
  - parement de moellons de 21,75 m devant « 024 Maison » et « 023 Maison de la Truie qui File », avec 4 verrières cintrées à petits bois, 2 portes cintrées, encadrements harpés et corniche (2 538 triangles) ;
  - mur de clôture de 11,1 m sur 2,75 m, à chaperon de dalles (154) ;
  - garde-corps à 5 lisses de 5,2 m sur le bord sud de la tour du Nord (1 220) ;
  - 2 lampadaires en crosse de 3,5 m (594 chacun) et une main courante d'escalier de 1,9 m (156).
- Kit instancié : 4 goélands perchés sur les parapets (14 332 triangles), 5 touffes de valériane au pied des murs (15 520), 1 lanterne en applique (kit de la Grande Rue). Pour rejouer, copier `kit/glb/*.glb` dans `kit/` à côté de `rue.py`.
## Vérifié
- Essai à blanc, puis journal `RUE` identique sur les deux derniers lots (16 lignes) : chaque ouvrage et chaque objet s'accroche au support attendu (`rue-remparts.journal.json`).
- Rendus avant et après aux 19 positions et aux 3 contrôles. Pixels modifiés : t146 27,5 %, t161 15,4 %, t158 14,3 %, t143 13,9 %, moins de 1 % partout ailleurs. Les remparts de l'est ne changent donc pas, hormis un goéland.
- Deux itérations. La première a montré un vitrage à résilles de plomb, un débord de toit de zinc qui traversait le mur de clôture (épaisseur portée à 0,45 m) et un acier trop sombre ; les trois sont corrigés dans la seconde.
## Mesuré, observé, interprété
- **Mesuré dans la maquette** : longueurs des murs, égout à 48,95 m NGF, sols, absence de parapet au bord sud de la tour (sols de 35,4 à 35,7 m).
- **Observé en photo** : moellons, baies en plein cintre, portes au sud, lanterne, crosse, main courante, garde-corps à lisses.
- **Interprété** : nombre et rythme des baies, hauteur du mur de clôture, cotes des crosses et position de la seconde (d'après t173), tracé droit du garde-corps (le vrai est courbe), espèce des touffes (la valériane n'est pas identifiable sur les photos), place des goélands.
## Reste douteux
Identité du bâtiment (enseigne de musée sur les photos, deux « maisons » dans la maquette). Le parement avance de 0,24 m et le mur de 0,45 m sur le chemin, sans recalcul de la grille de marche. Les baies d'origine restent derrière la peau. Trois matériaux sont neufs, hors bibliothèque du projet (acier patiné, acier galvanisé, vitrage sombre). Le socle de pierre livré avec la valériane est enterré à 20 % mais reste visible. Les photos msm50170 montrent surtout des devantures : les remparts de l'est sont peu comparés.
## Coûts
Pod `spqpb0fjr7u2y1` (RTX PRO 4500 Blackwell, 0,72 $/h), de 00:28:55 à 00:58 UTC le 9 décembre 2026, soit environ 29 min et 0,35 $. Terminé : `get-pod` répond 404. Tripo : 1 génération (valériane, tâche `01a2583d-af65-767a-8885-f0c569c6f4e9`) ; le goéland existant (modèle `01a25816-3f09-71e3-8823-144d77b38938`) est réutilisé.
