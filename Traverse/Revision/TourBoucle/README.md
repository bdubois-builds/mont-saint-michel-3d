# Tour Boucle · le logis, le parapet et la guérite (V40)

[**Planche photo · avant · après**](Planche-photo-avant-apres.jpg) · [**Planche de la guérite**](Planche-guerite-avant-apres.jpg) · [Module de construction](../../Construction/tour_boucle.py) · [Mesures](mesures.json) · [Cadrages](vues.json)

![Photographie, maquette V39 et maquette V40 sous quatre angles](Planche-photo-avant-apres.jpg)

La maquette V39 portait sur le bastion une maison à deux niveaux, volets bleus et lucarnes, née de l'extrusion du polygone OpenStreetMap. Le lieu réel est le comble de la tour : un rez-de-chaussée bas sous un grand toit de lauzes, appuyé contre un pignon de pierre côté bourg et fermé par des croupes côté éperon. Le parapet du bastion était un muret d'un mètre. Il est remplacé par le parapet épais, plus haut qu'un homme, couvert d'un glacis qui verse vers la grève. La guérite de l'éperon est refaite d'après des photographies rapprochées.

![Guérite de l'éperon, état V39 et état V40](Planche-guerite-avant-apres.jpg)

## Ce qui change

| Ouvrage | V39 | V40 |
|---|---|---|
| Logis | Deux niveaux, égout à 23,3 m, faîtage à 27,3 m | Égout à 20,35 m, faîtage à 26,85 m, versants de 54 à 59° |
| Couverture | Ardoise bleue lisse, deux lucarnes | Lauzes posées une à une, pureau dégressif, lichens discrets comme après la réhabilitation |
| Pignon sud-ouest | Façade à quatre fenêtres | Pignon de pierre à rampants, croisée, jour de comble, chaînes d'angle |
| Croupe de l'éperon | Pan coupé à fenêtres | Trois pans, volet de planches dans le pan d'axe, épi au sommet |
| Portes | Une porte au milieu du long pan | Une porte de chêne grisé à chaque angle du pignon, sous l'égout |
| Souches | Brique rouge | Souche de moellons sur le faîtage, deux hautes souches aux naissances de la croupe |
| Parapet du bastion | Muret de 1,05 m, épais de 0,67 m | Épais de 1,84 m, crête à 2,50 m côté ronde, larmier à 1,20 m côté grève, glacis entre les deux |
| Percements du parapet | Petites baies carrées | Côté grève, grandes embrasures plongeantes et petits jours carrés en alternance. Côté ronde, niches sous linteau |
| Guérite | Tourelle droite, porte au niveau de la ronde, appentis simple | Plan en équerre posé sur les deux parapets, pans de bois dans l'angle rentrant, deux appentis et une noue |

### La guérite

- **Plan.** Deux ailes de 1,96 m de large, assises sur l'épaisseur des deux parapets : 3,36 m le long de la face nord, 3,46 m le long de la face est.
- **Pierre.** Murs pleins côté grève, montés d'un seul jet depuis les corbeaux jusqu'à 22,79 m. Chaque aile se ferme par un mur en demi-pignon dont le rampant suit l'appentis.
- **Bois.** Dans l'angle rentrant, à 1,70 m au-dessus de la ronde : une porte de planches à judas grillagé qui regarde le sud, un panneau à colombage et hourdis clair percé d'un jour qui regarde l'ouest. Les deux reposent sur un bandeau de granit en encorbellement.
- **Couverture.** Deux appentis de lauzes à 39°, l'un descend du mur nord, l'autre du mur est. Ils se rejoignent sur une noue de plomb, comme l'écrit Gout.
- **Niveau bas.** Un passage étroit s'ouvre sous le panneau, dans l'épaisseur du parapet est. Une niche le suit.

Rien n'est supprimé. Les six objets de l'ancienne maison sont masqués au rendu et dans la vue. L'ancien parapet, l'ancienne guérite et les anciennes souches, qui appartiennent à des maillages partagés avec tout le front est, sont retirés par un modificateur Masque nommé `V40 • Tour Boucle • ancien état masqué`. La fonction `retirer()` du module rétablit l'état V39.

## Ce qui est mesuré, observé, interprété

- **Mesuré dans la maquette.** Chemin de ronde du bastion à 18,00 m NGF, tracé du mur en tête, emprise du logis (polygone OpenStreetMap déjà présent).
- **Tiré de Paul Gout, 1910, t. 2, p. 570-571** (dossier `References/par-zone/remparts/tour-boucle/plans`). Parapet de 1,84 m porté en partie par les corbeaux, comble à deux versants et deux croupes contre un pignon de pierre, échauguette carrée à l'extrémité de l'éperon, couverte de deux appentis réunis par une noue de plomb. En 1910 la tour était dérasée au niveau du chemin de ronde : le comble visible aujourd'hui a été rétabli après cette date.
- **Observé sur photographies.** Hauteur de l'égout, pente, portes d'angle, quatre jours du mur nord-ouest, baies du pignon, souches, volet de la croupe. Pour le parapet : crête côté ronde, glacis versant vers la grève, embrasures et jours. Pour la guérite : plan, pans de bois, judas, jours carrés des deux bouts, rampants, bandeau, passage bas.
- **Cotes de la guérite.** Elles sont déduites par proportion de la taille d'un visiteur debout sur la ronde et de l'épaisseur du parapet. Compter 0,2 m d'incertitude.
- **Interprété.** Les trois jours du mur sud-est, les jours nord et est de la guérite, son intérieur (fonds noirs derrière le jour et le passage).

## Limites connues

- **Hauteur de la crête.** Les photographies donnent environ 2,1 m près du pignon et 2,9 m près de la guérite, pour une crête de niveau. Le sol réel descend donc sans doute vers l'éperon. La maquette garde un sol plat à 18,00 m et une crête à 2,50 m. Conséquence : le passage bas de la guérite mesure 1,36 m de haut, contre 1,6 m environ.
- **Parement côté grève.** Il mesure 1,62 m des corbeaux au larmier, contre 2,7 m environ sur les photographies. Les corbeaux de la maquette sont donc trop hauts d'un mètre par rapport à la plate-forme, ou la plate-forme trop basse. Depuis la grève, la guérite paraît trop haute pour cette raison. À confirmer sur le nuage LiDAR avant de toucher au mur.
- **Largeur du bastion.** Le chemin de ronde entre le logis et le parapet mesure de 3,1 à 4,2 m selon les faces, contre 2,5 m environ d'après les photographies.
- **Glacis.** Il reprend le matériau de maçonnerie des remparts. Le réel est un blocage brut couvert de lichens.
- **Mâchicoulis.** L'alternance décrite par Gout entre mâchicoulis et meurtrières au fond des niches n'est pas modélisée.
- **Accès à la porte haute de la guérite.** Aucun n'est modélisé : les photographies n'en montrent pas.
- **Mur du bastion.** Ses coulures et ses corbeaux ne sont pas repris.
- **Visite.** La grille de marche et les trajets n'ont pas été recalculés. Le parapet relevé ferme la vue sur la baie depuis la ronde du bastion.

## Refaire le master

Le fichier `Mont-V40.blend` pèse 318 Mo et n'est pas versé. Il se reconstruit depuis le master V39, enregistré dans le même dossier pour garder le lien vers `Tournage/Traverse-Tournage.blend`.

```sh
python3 Films/Archives/V39/telecharger.py
blender -b Choeur/Scenes/Mont-V39.blend --python Traverse/Construction/tour_boucle.py -- Choeur/Scenes/Mont-V40.blend
```

Essais avec Blender 4.5.18 LTS. Les empreintes des deux fichiers sont dans [mesures.json](mesures.json).

## Épreuves

Les rendus de [Avant](Avant) et [Apres](Apres) partagent caméra, ciel et exposition. Six vues existent dans les deux états. Trois vues ne montrent que l'état V40 : l'angle rentrant de la guérite, la guérite vue du sud et la croupe du logis. Ils sont calculés avec Cycles sur processeur, en 1 100 px et 14 à 16 échantillons, dans une scène allégée : seuls les objets situés à moins de 48 m du bastion et les grands fonds sont chargés, ce qui tient dans 8 Go de mémoire. La vue depuis la grève masque la mer de la maquette, qui noie le pied des tours. Les scripts de [outils](outils) servent à ce chargement partiel : `inventaire.py` et `reglages.py` relèvent le master, `choisir.py` retient les objets, `vues_legeres.py` rend.

## Reste à faire sur le front de mer

L'audit du 17 décembre 2026 a comparé les tours de l'enceinte aux photographies. [À remodéliser](Audit-front-de-mer/Audit-remparts-1-a-refaire.jpg) · [À retoucher](Audit-front-de-mer/Audit-remparts-2-a-retoucher.jpg)

1. **Tour de l'Arcade.** Cône de 4,6 m pour 10,8 m de large, débordant. Le réel est plus raide et posé sur un étage. Trois souches et la tourelle du guet manquent.
2. **Tour Basse.** Dalles à 16,8 m et couronnement à 18,0 m, avec mâchicoulis. La figure LiDAR du dossier de références place la plate-forme vers 13,5 à 14 m, sous la courtine, avec un parapet à embrasures.
3. **Parement des courtines.** Lignes verticales à chaque segment de mur, coulures de même force partout.
4. **Plate-forme de la tour du Nord.** Trémie d'escalier et garde-corps courbe absents. Deux lampadaires en crosse à vérifier.
5. **Tour Cholet.** Aucun dossier dans `References/par-zone`.

## Droits et crédits

Module et géométrie : apports de ce dépôt, aux conditions de [Credits.md](../../../Credits.md). La première planche reprend des photographies de Wikimedia Commons et est diffusée sous CC BY-SA 4.0. La planche de la guérite ne contient que des rendus.

La guérite, le parapet, les souches et la croupe ont été relus sur dix photographies de l'état actuel confiées par l'auteur du dépôt (Tripadvisor, Alamy, Vinci Construction France, Hélène Peter et autres). Elles ont servi de références de lecture. Aucune n'est versée ni reproduite ici.

| Photographie | Auteur | Licence |
|---|---|---|
| [Maison Mont-Saint-Michel rempart](https://commons.wikimedia.org/wiki/File:Maison_Mont-Saint-Michel_rempart.jpg) | A455bcd9 | CC BY-SA 3.0 |
| [Remparts du Mont-Saint-Michel (26208085290)](https://commons.wikimedia.org/wiki/File:Remparts_du_Mont-Saint-Michel_(26208085290).jpg) | Bernard Dupont | CC BY-SA 2.0 |
| [Maison à Mont Saint Michel](https://commons.wikimedia.org/wiki/File:Maison_%C3%A0_Mont_Saint_Michel.jpg) | Lipinski | CC BY-SA 3.0 |
| [Turm Boucle in Mont-Saint-Michel 2](https://commons.wikimedia.org/wiki/File:Turm_Boucle_in_Mont-Saint-Michel_2.jpg) | Olaf Meister | CC BY-SA 4.0 |
| [Tour Boucle](https://commons.wikimedia.org/wiki/File:Tour_Boucle.jpg) | Supercarwaar | CC BY-SA 4.0 |

Les planches d'audit créditent leurs photographies image par image.
