# Jonction des corniches avec la tour de croisée : observations et plan

Ces notes servent à la reprise demandée après la revue de la PR #3 : « reprendre les corniches des murs de gauche et de droite, plus bas, les prolonger jusqu'à la tour, et faire une jonction propre jusqu'à la tour ».

## Ce que montrent les photos

Les photos de référence sont dans `abbatiale-exterieur-fleche_*` :
- côté sud-ouest : 064, 065, 074, 001, 003, 020 et 034 ;
- depuis le cloître, côté nord : 021 et 033 ;
- côté nord-est : 081 et 082.

### Couronnement de la nef (mur haut, côtés sud et nord)

De bas en haut :
- une table de modillons, avec un modillon sous chaque trumeau ;
- une tablette moulurée ;
- un parapet d'environ 0,85 m, percé d'arcatures en plein cintre : des jours d'environ 0,30 m au pas de 0,50 m ;
- un chaperon plat.

Hauteurs relevées sur le scan, par profils de rayons tous les 0,05 m :
- nu du mur à v ≈ −6,0 (côté sud) ;
- saillie de la corniche à partir de 96,1–96,2 m ;
- arase à 97,45 m, constante de u = −26 à u = −7.

### Bas-côté sud (corniche « plus bas »)

Le même dessin, plus bas :
- nu à v ≈ −10,6 ;
- modillons vers 88,4–88,8 m ;
- arase à 89,75 m.

Sur les photos 074 et 064, cette balustrade court jusqu'au pied de la tourelle d'escalier.

### Angle rentrant nef / bras sud (zooms de 064, 065 et 074)

La balustrade haute de la nef ne s'arrête pas à l'angle :
1. Elle tourne l'angle par un pan coupé de trois arcatures, porté par un cul-de-lampe à cinq ressauts.
2. Elle longe le mur ouest du bras sud (nu à u ≈ −6,03) jusqu'à la tourelle d'escalier. La tourelle est centrée à (−6,0 ; −12,0) avec un rayon de 1,9 m ; son cône va de 98,6 à 102,5 m.
3. Elle reprend au-delà de la tourelle et court jusqu'au pignon sud, à la même hauteur. Le versant d'ardoise du bras est visible derrière.

Derrière le pan coupé se trouvent :
- l'angle sud-ouest de la tour : maçonnerie nue sous le registre, avec une gargouille et un glacis ;
- une petite lucarne d'ardoise à façade blanche, sur le versant ouest du bras.

### Côté nord (021 et 033)

Les balustrades haute et basse de la nef butent contre le mur ouest du bras nord (nu à u ≈ −6,58). Le pignon nord, avec ses lancettes et ses oculi, monte devant la tour ; ses chaperons sont simples.

### Côté nord-est (081 et 082)

- Le rampant du pignon nord vient mourir contre la tour.
- Entre le chœur et la tour, la balustrade est flamboyante, à quadrilobes : c'est celle du chœur.

## Ce qui ne va pas dans l'état de la PR #3

- Les balustrades « génériques » des bras sont posées à 94,3 m, environ 2 m sous celle de la nef.
- La corniche de la nef (scan flou) s'arrête avant l'angle.
- Il manque la balustrade haute de la nef au nord, absente du scan.
- Un pan de mur beige reste visible à l'angle nef / bras sud.
- Le scan des bras s'arrête à 94,2 m, et le versant des toits est troué.

## Plan

Le travail porte sur une nouvelle version de `Traverse/Construction/bras_transept.py`.

1. Un profil unique de corniche-balustrade : modillons, tablette, parapet ajouré et chaperon, extrudé le long de polylignes avec des coupes d'onglet aux angles.
2. Les tracés à couvrir :
   - nef sud haute, de la façade jusqu'à l'angle, puis le pan coupé et le mur ouest du bras sud jusqu'à la tourelle ;
   - bras sud ouest, de la tourelle au pignon ;
   - bras est, nord et sud ;
   - nef nord haute, avec un retour d'équerre contre le bras nord ;
   - bas-côtés nord et sud, jusqu'à la tourelle et jusqu'au bras.
3. Le cul-de-lampe à ressauts sous le pan coupé.
4. Les murs des bras remontés de 93,9 m jusqu'à la corniche.
5. Les toits des bras abaissés derrière le parapet : égout à 96,63 m, faîtage à 99,90 m.
6. Les pignons recalés sur la nouvelle pente.
7. La lucarne et la gargouille.
8. Le retrait, dans le scan, des parapets flous situés dans la bande de chaque corniche.
9. Des triptyques serrés (avant PR #3, après, photo) sur au moins trois côtés : sud-ouest bas (074), sud-ouest (064 et 065) et nord depuis le cloître (021 et 033).
