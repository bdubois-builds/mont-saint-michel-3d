# Tour Boucle · le logis, le parapet et la guérite (V40)

[**Voir la planche photo · avant · après**](Planche-photo-avant-apres.jpg) · [Module de construction](../../Construction/tour_boucle.py) · [Mesures](mesures.json) · [Cadrages](vues.json)

![Photographie, maquette V39 et maquette V40 sous quatre angles](Planche-photo-avant-apres.jpg)

La maquette V39 portait sur le bastion une maison à deux niveaux, volets bleus et lucarnes, née de l'extrusion du polygone OpenStreetMap. Le lieu réel est le comble de la tour : un rez-de-chaussée bas sous un grand toit de lauzes, appuyé contre un pignon de pierre côté bourg et fermé par des croupes côté éperon. Le parapet du bastion était un muret d'un mètre. Il est remplacé par le parapet épais à canonnières, sa couvertine en glacis et la guérite de l'éperon.

## Ce qui change

| Ouvrage | V39 | V40 |
|---|---|---|
| Logis | Deux niveaux, égout à 23,3 m, faîtage à 27,3 m | Égout à 20,35 m, faîtage à 26,85 m, versants de 54 à 59° |
| Couverture | Ardoise bleue lisse, deux lucarnes | Lauzes posées une à une, pureau dégressif, lichens dorés plus denses au sud-est |
| Pignon sud-ouest | Façade à quatre fenêtres | Pignon de pierre à rampants, croisée, jour de comble, chaînes d'angle |
| Portes | Une porte au milieu du long pan | Une porte à chaque angle du pignon, sous l'égout |
| Parapet du bastion | Muret de 1,05 m, épais de 0,67 m | Épais de 1,84 m, 1,20 m côté ronde et 1,85 m côté grève, niches à canonnières |
| Guérite | Abri de bois | Édicule carré de pierre, pignon à pan de bois côté ronde |
| Souches | Brique rouge | Souche de moellons sur le faîtage, haute souche à l'angle nord |

Rien n'est supprimé. Les six objets de l'ancienne maison sont masqués au rendu et dans la vue. L'ancien parapet, l'ancienne guérite et les anciennes souches, qui appartiennent à des maillages partagés avec tout le front est, sont retirés par un modificateur Masque nommé `V40 • Tour Boucle • ancien état masqué`. La fonction `retirer()` du module rétablit l'état V39.

## Ce qui est mesuré, observé, interprété

- **Mesuré dans la maquette.** Chemin de ronde du bastion à 18,00 m NGF, tracé du mur en tête, emprise du logis (polygone OpenStreetMap déjà présent).
- **Tiré de Paul Gout, 1910, t. 2, p. 570-571** (dossier `References/par-zone/remparts/tour-boucle/plans`). Parapet de 1,84 m porté en partie par les corbeaux, comble à deux versants et deux croupes contre un pignon de pierre, échauguette carrée à l'extrémité de l'éperon. En 1910 la tour était dérasée au niveau du chemin de ronde : le comble visible aujourd'hui a été rétabli après cette date.
- **Observé sur photographies.** Hauteur de l'égout, pente, portes d'angle, quatre jours du mur nord-ouest, baies du pignon, souches, pan de bois de la guérite, glacis de la couvertine.
- **Interprété.** Les trois jours du mur sud-est, les deux jours de la croupe, l'intérieur de la guérite, les hauteurs du parapet.

## Limites connues

- Le chemin de ronde entre le logis et le parapet mesure de 3,1 à 4,2 m selon les faces, contre 2,5 m environ d'après les photographies. Le bastion de la maquette paraît donc trop large : à confirmer sur le nuage LiDAR avant de toucher au mur.
- Les niches du parapet portent toutes une canonnière. L'alternance avec les mâchicoulis décrite par Gout n'est pas modélisée.
- Les vantaux sont en bois brun. Les portes réelles sont en chêne grisé.
- Le mur du bastion, ses coulures et ses corbeaux ne sont pas repris.
- La grille de marche et les trajets de visite n'ont pas été recalculés.

## Refaire le master

Le fichier `Mont-V40.blend` pèse 318 Mo et n'est pas versé. Il se reconstruit depuis le master V39, enregistré dans le même dossier pour garder le lien vers `Tournage/Traverse-Tournage.blend`.

```sh
python3 Films/Archives/V39/telecharger.py
blender -b Choeur/Scenes/Mont-V39.blend --python Traverse/Construction/tour_boucle.py -- Choeur/Scenes/Mont-V40.blend
```

Essais avec Blender 4.5.18 LTS. Les empreintes des deux fichiers sont dans [mesures.json](mesures.json).

## Épreuves

Les huit rendus de [Avant](Avant) et [Apres](Apres) partagent caméra, ciel et exposition. Ils sont calculés avec Cycles sur processeur, en 1 100 px et 14 échantillons, dans une scène allégée : seuls les objets situés à moins de 48 m du bastion et les grands fonds sont chargés, ce qui tient dans 8 Go de mémoire. La vue depuis la grève masque la mer de la maquette, qui noie le pied des tours. Les scripts de [outils](outils) servent à ce chargement partiel : `inventaire.py` et `reglages.py` relèvent le master, `choisir.py` retient les objets, `vues_legeres.py` rend.

## Reste à faire sur le front de mer

L'audit du 17 décembre 2026 a comparé les tours de l'enceinte aux photographies. [À remodéliser](Audit-front-de-mer/Audit-remparts-1-a-refaire.jpg) · [À retoucher](Audit-front-de-mer/Audit-remparts-2-a-retoucher.jpg)

1. **Tour de l'Arcade.** Cône de 4,6 m pour 10,8 m de large, débordant. Le réel est plus raide et posé sur un étage. Trois souches et la tourelle du guet manquent.
2. **Tour Basse.** Dalles à 16,8 m et couronnement à 18,0 m, avec mâchicoulis. La figure LiDAR du dossier de références place la plate-forme vers 13,5 à 14 m, sous la courtine, avec un parapet à embrasures.
3. **Parement des courtines.** Lignes verticales à chaque segment de mur, coulures de même force partout.
4. **Plate-forme de la tour du Nord.** Trémie d'escalier et garde-corps courbe absents. Deux lampadaires en crosse à vérifier.
5. **Tour Cholet.** Aucun dossier dans `References/par-zone`.

## Droits et crédits

Module et géométrie : apports de ce dépôt, aux conditions de [Credits.md](../../../Credits.md). Les planches reprennent des photographies de Wikimedia Commons et sont diffusées sous CC BY-SA 4.0.

| Photographie | Auteur | Licence |
|---|---|---|
| [Maison Mont-Saint-Michel rempart](https://commons.wikimedia.org/wiki/File:Maison_Mont-Saint-Michel_rempart.jpg) | A455bcd9 | CC BY-SA 3.0 |
| [Remparts du Mont-Saint-Michel (26208085290)](https://commons.wikimedia.org/wiki/File:Remparts_du_Mont-Saint-Michel_(26208085290).jpg) | Bernard Dupont | CC BY-SA 2.0 |
| [Maison à Mont Saint Michel](https://commons.wikimedia.org/wiki/File:Maison_%C3%A0_Mont_Saint_Michel.jpg) | Lipinski | CC BY-SA 3.0 |
| [Turm Boucle in Mont-Saint-Michel 2](https://commons.wikimedia.org/wiki/File:Turm_Boucle_in_Mont-Saint-Michel_2.jpg) | Olaf Meister | CC BY-SA 4.0 |
| [Tour Boucle](https://commons.wikimedia.org/wiki/File:Tour_Boucle.jpg) | Supercarwaar | CC BY-SA 4.0 |

Les planches d'audit créditent leurs photographies image par image.
