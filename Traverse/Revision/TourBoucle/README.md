# Tour Boucle · le bastion, le logis, le parapet et la guérite (V40)

[**Planche photo · avant · après**](Planche-photo-avant-apres.jpg) · [**Planche de la guérite**](Planche-guerite-avant-apres.jpg) · [**Planche du bastion sur le LiDAR**](Planche-bastion-lidar.jpg) · [Module de construction](../../Construction/tour_boucle.py) · [Mesures](mesures.json) · [Relevé LiDAR](lidar) · [Cadrages](vues.json)

![Photographie, maquette V39 et maquette V40 sous quatre angles](Planche-photo-avant-apres.jpg)

La maquette V39 portait sur le bastion une maison à deux niveaux, volets bleus et lucarnes, née de l'extrusion du polygone OpenStreetMap, derrière un muret d'un mètre. Le lieu réel est le comble de la tour : un rez-de-chaussée bas sous un grand toit de lauzes, serré de près par un parapet épais, plus haut qu'un homme.

La reprise s'est faite en trois temps. Les photographies ont donné la forme du logis, du parapet et de la guérite. Le LiDAR HD de l'IGN a ensuite montré que le bastion de la maquette était trop grand de 0,6 à 2 m selon les faces, et le logis trop étroit et trop bas. Le mur, le parapet, le logis et la guérite sont maintenant construits sur les droites et les niveaux relevés.

![Le bastion avant et après, puis la carte LiDAR avec les contours de la maquette](Planche-bastion-lidar.jpg)

## Ce qui change

| Ouvrage | V39 | V40 |
|---|---|---|
| Mur du bastion | 0,64 à 1,97 m au large du mur relevé selon les faces | Sur les quatre droites relevées, talus de pied, cinq canonnières |
| Corbeaux | Tête vers 17,5 m, saillie de 0,25 à 0,5 m | Trois ressauts, tête à 17,25 m, saillie de 0,65 m |
| Parapet | Muret de 1,05 m, épais de 0,67 m | Épais de 1,84 m, en bâtière : 19,82 m côté ronde, crête à 20,31 m, 19,52 m côté grève |
| Percements du parapet | Petites baies carrées | Côté grève, embrasures plongeantes et petits jours carrés en alternance. Côté ronde, niches sous linteau |
| Chemin de ronde du bastion | 3,1 à 4,2 m de large | 1,6 à 1,8 m entre le logis et le parapet |
| Logis | Deux niveaux, 8,5 m de large, égout à 23,3 m, faîtage à 27,3 m | Un niveau sous comble, 10,6 m de large, rive à 20,85 m, faîtage à 28,30 m |
| Couverture | Ardoise bleue lisse, deux lucarnes | Lauzes posées une à une, longs pans à 55° retroussés par un coyau, trois pans de croupe |
| Pignon sud-ouest | Façade à quatre fenêtres | Pignon de pierre biais, rampants saillants, croisée, jour de comble |
| Souches | Brique rouge | Une courte sur le faîtage, deux hautes sortant des pans de croupe |
| Portes | Une porte au milieu du long pan | Une porte de chêne grisé à chaque angle du pignon, sous l'égout |
| Guérite | Tourelle droite, porte au niveau de la ronde | Plan en équerre posé sur les deux parapets, pans de bois dans l'angle rentrant, deux appentis et une noue |

![Guérite de l'éperon, état V39 et état V40](Planche-guerite-avant-apres.jpg)

### La guérite

- **Plan.** Deux ailes de 1,86 m de large, assises sur l'épaisseur des deux parapets : 2,90 m le long de la face nord, 3,05 m le long de la face est.
- **Pierre.** Murs pleins côté grève, montés d'un seul jet depuis les corbeaux jusqu'à 22,33 m. Chaque aile se ferme par un mur en demi-pignon dont le rampant suit l'appentis.
- **Bois.** Dans l'angle rentrant, à 1,60 m au-dessus de la ronde : une porte de planches à judas grillagé qui regarde le sud, un panneau à colombage et hourdis clair percé d'un jour qui regarde l'ouest. Les deux affleurent le nu des parapets et reposent sur un bandeau de granit.
- **Couverture.** Deux appentis de lauzes à 36°, l'un descend du mur nord, l'autre du mur est. Ils se rejoignent sur une noue de plomb, comme l'écrit Gout.
- **Niveau bas.** Un passage étroit s'ouvre sous le panneau, dans l'épaisseur du parapet est. Une niche le suit.

Rien n'est supprimé. Les objets de l'ancienne maison sont masqués au rendu et dans la vue. L'ancien corps du bastion, son talus, ses corbeaux, son parapet, sa guérite, ses souches et le pavé qui débordait sont retirés de treize maillages partagés par un modificateur Masque nommé `V40 • Tour Boucle • ancien état masqué`. La fonction `retirer()` du module rétablit l'état V39 : l'essai sur le master ôte les quinze objets et les treize masques.

## Le relevé LiDAR

Source : © IGN, LiDAR HD, dalle `LHD_FXX_0367_6847`, vol du 4 mars 2026, Licence Ouverte 2.0. Le dossier [lidar](lidar) contient l'extrait de 59 152 points autour de la tour (`boucle.npy`, 1,4 Mo, lu par plages HTTP dans la dalle COPC), les scripts et leurs résultats.

| Mesure | Relevé | Maquette V39 |
|---|---|---|
| Plate-forme du bastion | 17,90 à 17,94 m | 17,94 m |
| Nu du mur, face sud | droite ajustée sur 57 échos, écart type 3 cm | 1,97 m trop au large |
| Nu du mur, face est | 90 échos, 4 cm | 1,36 m trop au large |
| Nu du mur, face nord | 134 échos, 3 cm | 0,64 m trop au large |
| Nu du mur, face nord-ouest | 80 échos, 3 cm | 1,17 m trop au large |
| Encorbellement du parapet | 0,60 à 0,65 m | 0,25 à 0,5 m |
| Bas du parement en encorbellement | 17,19 à 17,48 m | vers 17,5 m |
| Parapet : rive côté ronde, crête, rive côté grève | 19,76 à 19,88 m, 20,27 à 20,37 m, 19,40 à 19,64 m | 19,05 m |
| Épaisseur du parapet en tête | 1,70 à 1,79 m (Gout : 1,84 m) | 0,67 m |
| Logis : rive d'égout, faîtage | 20,85 m, 28,30 m | 23,3 m, 27,3 m |
| Logis : largeur du toit aux rives | 11,2 m | 8,5 m (murs) |
| Guérite : tête des murs | 22,38 m | sans objet |

`extraire.py` lit l'extrait. `releve_bastion.py` ajuste les droites du mur et du parapet. `releve_logis_plans.py`, `releve_logis_profils.py` et `releve_logis_rives.py` donnent le faîtage, les pentes, le pignon, la croupe et les souches. `releve_guerite.py` dresse la carte des hauteurs de la guérite. Ils se lancent depuis le dossier `lidar`, avec laspy, lazrs et NumPy.

### Contrôle

`controle.py` construit les ouvrages, puis fait descendre un rayon vertical depuis chaque écho situé au-dessus de 19 m. L'écart est l'altitude de l'écho moins celle de la surface touchée. La maquette garde sa plate-forme à 18,00 m dans le module, 7 cm au-dessus du relevé : la médiane du parapet le montre.

| Ouvrage | Échos | Écart absolu médian | P90 | Part sous 20 cm | Avant cette reprise : médian, part sous 20 cm |
|---|---:|---:|---:|---:|---|
| Parapet | 1 722 | 0,11 m | 0,24 m | 84 % | 0,42 m, 26 % |
| Toit du logis | 2 755 | 0,10 m | 0,38 m | 80 % | 1,56 m, 0 % |
| Guérite | 270 | 0,12 m | 2,14 m | 61 % | 0,38 m, 20 % |

Le P90 de la guérite tient aux échos tombés sur ses murs verticaux, à quelques centimètres de ses arêtes. Les échos au-dessus de 19 m sans ouvrage dessous passent de 1 720 à 177.

## Ce qui est mesuré, observé, interprété

- **Mesuré au LiDAR.** Droites du mur, profil et niveaux du parapet, plate-forme, emprise et hauteurs du toit du logis, pentes, coyau, pignon biais, position et hauteur des souches, emprise et hauteurs de la guérite.
- **Tiré de Paul Gout, 1910, t. 2, p. 570-571** (dossier `References/par-zone/remparts/tour-boucle/plans`). Parapet de 1,84 m porté en partie par les corbeaux, comble à deux versants et deux croupes contre un pignon de pierre, échauguette carrée couverte de deux appentis réunis par une noue de plomb. En 1910 la tour était dérasée au niveau du chemin de ronde : le comble visible aujourd'hui a été rétabli après cette date.
- **Observé sur photographies.** Portes d'angle, jours du mur nord-ouest, baies du pignon, volet de la croupe, embrasures et jours du parapet, corbeaux à trois ressauts, et tout le détail de la guérite : pans de bois, judas, jours carrés, bandeau, passage bas.
- **Interprété.** Les trois jours du mur sud-est, les jours nord et est de la guérite, son intérieur, le nombre et la place des cinq canonnières du mur (repris de V39), le pas des corbeaux, la hauteur du talus de pied.

## Limites connues

- **Courtines voisines.** Le LiDAR place la courtine sud 0,9 m et la courtine nord-ouest 1,2 m en dedans de celles de la maquette. Elles ne sont pas reprises. Le bastion s'y raccorde donc par deux courts retours de 1,7 m et 1,3 m, qui n'existent pas sur place.
- **Niveau de référence.** Le module garde 18,00 m pour la plate-forme, contre 17,93 m au relevé. Tous les ouvrages neufs sont 7 cm trop hauts.
- **Pavé.** Les 218 sommets du pavé qui dépassaient le parapet sont masqués. Une nappe posée sur l'ancien pavé le remplace sous le parapet sud. Sa texture diffère un peu de celle du réseau public.
- **Chape du parapet.** Elle reprend le matériau de maçonnerie des remparts. Le réel est un blocage brut couvert de lichens.
- **Mâchicoulis.** Les vides entre corbeaux sont suggérés par des fonds noirs. L'alternance décrite par Gout au fond des niches n'est pas modélisée.
- **Accès à la porte haute de la guérite.** Aucun n'est modélisé : les photographies n'en montrent pas.
- **Visite et films.** La grille de marche et les trajets n'ont pas été recalculés. Les deux films ont été rendus avec le bastion V39.

## Refaire le master

Le fichier `Mont-V40.blend` pèse 318 Mo et n'est pas versé. Il se reconstruit depuis le master V39, enregistré dans le même dossier pour garder le lien vers `Tournage/Traverse-Tournage.blend`.

```sh
python3 Films/Archives/V39/telecharger.py
blender -b Choeur/Scenes/Mont-V39.blend --python Traverse/Construction/tour_boucle.py -- Choeur/Scenes/Mont-V40.blend
```

Essais avec Blender 4.5.18 LTS. Les empreintes des deux fichiers sont dans [mesures.json](mesures.json).

## Épreuves

Les rendus de [Avant](Avant) et [Apres](Apres) partagent caméra, ciel et exposition. Sept vues existent dans les deux états. Quatre vues ne montrent que l'état V40 : l'angle rentrant de la guérite, la guérite vue du sud, la croupe du logis et la jonction nord-ouest. Ils sont calculés avec Cycles sur processeur, en 1 100 px et 14 échantillons, dans une scène allégée : seuls les objets situés à moins de 48 m du bastion et les grands fonds sont chargés, ce qui tient dans 8 Go de mémoire. La vue depuis la grève masque la mer de la maquette, qui noie le pied des tours. Les scripts de [outils](outils) servent à ce chargement partiel : `inventaire.py` et `reglages.py` relèvent le master, `choisir.py` retient les objets, `vues_legeres.py` rend.

## Reste à faire sur le front de mer

L'audit du 17 décembre 2026 a comparé les tours de l'enceinte aux photographies. [À remodéliser](Audit-front-de-mer/Audit-remparts-1-a-refaire.jpg) · [À retoucher](Audit-front-de-mer/Audit-remparts-2-a-retoucher.jpg)

Le [contrôle LiDAR du 18 décembre](Audit-front-de-mer/Controle-LiDAR.md) a ensuite mesuré tout le front : l'enceinte entière passe 0,5 à 1,6 m au large, la tour Basse est trop haute de 4,2 m, le sol intérieur de la tour de la Liberté de 3,2 m.

1. **Contour de toute l'enceinte.** 0,5 à 1,6 m au large du LiDAR, de la tour du Roy à la tour du Nord. À redessiner d'un seul geste.
2. **Tour de l'Arcade.** Cône de 4,6 m pour 10,8 m de large, débordant. Le réel est plus raide et posé sur un étage. Trois souches et la tourelle du guet manquent.
3. **Tour Basse.** Plate-forme à 16,8 m dans la maquette, à 12,6 m au LiDAR. Le réel est sous la courtine, avec un parapet à embrasures.
4. **Parement des courtines.** Lignes verticales à chaque segment de mur, coulures de même force partout.
5. **Plate-forme de la tour du Nord.** Trémie d'escalier et garde-corps courbe absents. Deux lampadaires en crosse à vérifier.
6. **Tour Cholet.** Aucun dossier dans `References/par-zone`.

## Droits et crédits

Module et géométrie : apports de ce dépôt, aux conditions de [Credits.md](../../../Credits.md). Relevé : © IGN, LiDAR HD, Licence Ouverte 2.0. La première planche reprend des photographies de Wikimedia Commons et est diffusée sous CC BY-SA 4.0. Les deux autres ne contiennent que des rendus et des figures tirées du LiDAR.

La guérite, le parapet, les souches et la croupe ont été relus sur dix photographies de l'état actuel confiées par l'auteur du dépôt (Tripadvisor, Alamy, Vinci Construction France, Hélène Peter et autres). Elles ont servi de références de lecture. Aucune n'est versée ni reproduite ici.

| Photographie | Auteur | Licence |
|---|---|---|
| [Maison Mont-Saint-Michel rempart](https://commons.wikimedia.org/wiki/File:Maison_Mont-Saint-Michel_rempart.jpg) | A455bcd9 | CC BY-SA 3.0 |
| [Remparts du Mont-Saint-Michel (26208085290)](https://commons.wikimedia.org/wiki/File:Remparts_du_Mont-Saint-Michel_(26208085290).jpg) | Bernard Dupont | CC BY-SA 2.0 |
| [Maison à Mont Saint Michel](https://commons.wikimedia.org/wiki/File:Maison_%C3%A0_Mont_Saint_Michel.jpg) | Lipinski | CC BY-SA 3.0 |
| [Turm Boucle in Mont-Saint-Michel 2](https://commons.wikimedia.org/wiki/File:Turm_Boucle_in_Mont-Saint-Michel_2.jpg) | Olaf Meister | CC BY-SA 4.0 |
| [Tour Boucle](https://commons.wikimedia.org/wiki/File:Tour_Boucle.jpg) | Supercarwaar | CC BY-SA 4.0 |

Les planches d'audit créditent leurs photographies image par image.
