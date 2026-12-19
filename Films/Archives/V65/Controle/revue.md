# Murets et parapets · Inventaire V65

Les groupes localisent des rives proches ou des recouvrements de couronnements. Une rencontre en angle, un parapet et son soutènement peuvent produire un signal légitime. Avant de retirer une pierre, vérifier la coupe, le cheminement et la fonction des deux ouvrages.

| Relevé | Rives proches | Recouvrements | Total | Avec voie voisine |
|---|---:|---:|---:|---:|
| V64 | 36 | 78 | 114 | 80 |
| V65 | 36 | 76 | 112 | 78 |

Les repères A et B suivent la position du groupe dans les listes [avant](paralleles-avant.json) et [après](paralleles-apres.json), à partir de 1. Une correspondance exige le même type, les mêmes noms d’ouvrages et un seul voisin réciproque à 2 cm au plus en 3D. Un tiret peut traduire un déplacement du repère ou un changement de regroupement.

Dans `Passages.blend`, utiliser les coordonnées monde X / Y / Z en mètres. Les faces sont celles du maillage évalué de la version indiquée. Un nom unique désigne deux faces du même objet. La voie proposée et sa distance en plan servent au repérage.

- **Rives** donne la longueur cumulée des contacts puis l’intervalle médian.
- **Rec.** donne les surfaces cumulées en plan pour un écart vertical de 3 cm puis de 20 cm au plus.
- Les mesures par paires peuvent se superposer. Les listes à examiner placent les rives les plus longues en tête, puis les recouvrements les plus étendus à 3 cm.

## Trois portions partiellement reprises par des tablettes

Les [travaux enregistrés](reprises.json) conservent les deux murs. Le contrôle des couronnements ne sélectionne pas les nouvelles tablettes. Il peut donc relever de nouveau les mêmes rives. Les points ci-dessous identifient les secteurs et ne délimitent pas les dalles. Il reste à contrôler les extrémités et les changements de pente.

| Portion | Ouvrages sources | Longueur posée | Dalles | Largeur | Repères du secteur en V65 |
|---|---|---:|---:|---:|---|
| Jardin haut | `w41668720` + `w949712893` | 34,36 m | 50 | 23,1 à 25,3 cm | B054, B060 |
| Poulains ouest | `w41669307` + `w947914797` | 9,21 m | 14 | 25,4 à 26,0 cm | B057, B072, B074 |
| Poulains est | `w41669307` + `w947914798` | 6,58 m | 10 | 24,4 à 26,0 cm | B056 |

À l’est, B056 se projette **3,17 m au-delà** de la fin de la tablette sur son [axe de pose](../Atelier/poulains.py). Vérifier ce retour séparément.

### Repères des trois portions (6)

| Repère | Voie et distance | X / Y / Z | Mesures | Ouvrages et faces |
|---|---|---|---|---|
| B054 · A056 | `w949713956` 1,28 m | -37,69 / 33,57 / 59,07 | Rives · 12,57 m · 24,8 cm | Murets, terrasses et garde-corps · 1279 / 15961 |
| B060 · A062 | `w949713956` 1,38 m | -65,81 / 21,94 / 58,85 | Rives · 1,74 m · 23,2 cm | Murets, terrasses et garde-corps · 1394 / 15741 |
| B057 · A059 | Montée aux Poulains `w1416099781` 3,70 m | -69,26 / -67,71 / 22,02 | Rives · 6,41 m · 25,6 cm | Murets, terrasses et garde-corps · 1522 / 4245 |
| B072 · A074 | Montée aux Poulains `w1416099781` 3,32 m | -67,05 / -69,16 / 22,43 | Rives · 1,19 m · 26,0 cm | Murets, terrasses et garde-corps · 1532 / 4255 |
| B074 · A076 | Montée aux Poulains `w1416099781` 3,51 m | -68,16 / -68,44 / 22,22 | Rives · 1,17 m · 25,9 cm | Murets, terrasses et garde-corps · 1527 / 4250 |
| B056 · A058 | Montée aux Poulains `w1416099781` 3,48 m | -49,08 / -85,78 / 26,33 | Rives · 10,53 m · 25,7 cm | Murets, terrasses et garde-corps · 1644 / 4362 |

## Autres groupes à examiner dans la scène V65

### Avec une voie voisine (72)

| Repère | Voie et distance | X / Y / Z | Mesures | Ouvrages et faces |
|---|---|---|---|---|
| B055 · A057 | `w537969285` 3,10 m | -13,33 / 50,39 / 49,86 | Rives · 10,70 m · 24,8 cm | Murets, terrasses et garde-corps · 2344 / 17091 |
| B058 · A060 | Chemin de Ronde Abbatial `w41663631` 1,13 m | 59,29 / -2,41 / 48,16 | Rives · 3,43 m · 40,1 cm | Murets, terrasses et garde-corps · 8657 / 14821 |
| B059 · A061 | Escalier de la Poste `w41665111` 1,43 m | 62,82 / -77,62 / 17,97 | Rives · 2,76 m · 25,7 cm | Murets, terrasses et garde-corps + Murs • 065.0 • M60 · 315 / 49 |
| B061 · A063 | Escalier de la Poste `w71128575` 1,66 m | 66,60 / -74,49 / 18,78 | Rives · 1,62 m · 25,6 cm | Murets, terrasses et garde-corps + Murs • 065.0 • M60 · 335 / 26 |
| B062 · A064 | Escalier de la Poste `w71128557` 2,18 m | 72,60 / -69,52 / 20,16 | Rives · 1,60 m · 25,6 cm | Murets, terrasses et garde-corps + Murs • 011.0 • M60 · 365 / 53 |
| B063 · A065 | Venelle du Tripot `w34589634` 0,73 m | 58,47 / -46,67 / 36,31 | Rives · 1,48 m · 2,1 cm | V57 • Jardin sud • Chaperons et joints d’angle · 809 / 819 |
| B064 · A066 | `w948229042` 2,22 m | -99,21 / -48,44 / 16,04 | Rives · 1,28 m · 28,4 cm | Murets, terrasses et garde-corps · 2733 / 4929 |
| B065 · A067 | Venelle du Tripot `w948597642` 1,51 m | 56,18 / -26,71 / 42,99 | Rives · 1,25 m · 36,5 cm | Murets, terrasses et garde-corps · 7276 / 7514 |
| B066 · A068 | `w949712906` 2,11 m | -84,44 / 11,96 / 56,93 | Rives · 1,25 m · 22,6 cm | Murets, terrasses et garde-corps · 16021 / 16081 |
| B067 · A069 | `w949713957` 1,47 m | -74,87 / 22,81 / 51,68 | Rives · 1,24 m · 25,3 cm | Murets, terrasses et garde-corps · 16331 / 16511 |
| B068 · A070 | `w949713957` 1,48 m | -76,04 / 22,12 / 51,87 | Rives · 1,23 m · 25,7 cm | Murets, terrasses et garde-corps · 16341 / 16521 |
| B069 · A071 | `w949337147` 2,70 m | 35,62 / 52,69 / 48,28 | Rives · 1,22 m · 24,0 cm | Murets, terrasses et garde-corps · 2156 / 13991 |
| B070 · A072 | Escalier de la Poste `w71128557` 2,15 m | 71,90 / -70,10 / 19,87 | Rives · 1,21 m · 25,6 cm | Murets, terrasses et garde-corps · 360 / 6002 |
| B071 · A073 | Escalier de la Poste `w71128575` 1,58 m | 65,80 / -75,15 / 18,42 | Rives · 1,20 m · 25,6 cm | Murets, terrasses et garde-corps · 330 / 5985 |
| B073 · A075 | Escalier de la Poste `w41665111` 1,52 m | 64,78 / -76,00 / 18,13 | Rives · 1,17 m · 25,6 cm | Murets, terrasses et garde-corps · 325 / 5979 |
| B075 · A077 | `w949713956` 1,50 m | -68,25 / 9,85 / 59,83 | Rives · 1,15 m · 22,6 cm | Murets, terrasses et garde-corps + Murs • 032.0 • M56 · 15681 / 69 |
| B076 · A078 | `w949680064` 3,29 m | -51,15 / 8,43 / 66,66 | Rives · 1,00 m · 19,0 cm | Remblais et soutènements ouest · 204 / 222 |
| B077 · A079 | `w949680064` 4,87 m | -57,13 / 2,98 / 66,66 | Rives · 1,00 m · 19,0 cm | Remblais et soutènements ouest · 296 / 314 |
| B078 · A080 | Boulevard de l'Avancée `w71128549` 4,63 m | 42,18 / -118,30 / 9,98 | Rives · 1,00 m · 39,0 cm | Tour du Roy • enceinte et parapet · 388 / 406 |
| B001 · A002 | Chemin des Remparts `w34589637` 2,60 m | 132,20 / 46,09 / 20,01 | Rec. · 0,2606 / 1,1657 m² | V41 • Bastion • chape du parapet · 1013 / 1362 |
| B002 · A003 | Chemin des Remparts `w34589637` 2,48 m | 142,29 / 33,50 / 20,01 | Rec. · 0,2446 / 1,1540 m² | V41 • Bastion • chape du parapet · 181 / 556 |
| B003 · A005 | `w537969287` 1,25 m | 48,07 / 44,82 / 52,79 | Rec. · 0,1246 / 3,1363 m² | V42 • 05 · Parapet et couvertines · 4 / 46 |
| B004 · A006 | `w537969294` 1,44 m | 59,96 / 72,82 / 41,70 | Rec. · 0,1083 / 0,1083 m² | Courtines et mâchicoulis · 10766 / 10804 |
| B005 · A007 | `w948341885` 0,90 m | 38,59 / -62,17 / 35,70 | Rec. · 0,1057 / 0,1057 m² | Murets, terrasses et garde-corps · 5929 / 5939 |
| B006 · A008 | Chemin des Remparts `w949131545` 1,62 m | 75,43 / 84,15 / 35,20 | Rec. · 0,0920 / 0,0920 m² | Courtines et mâchicoulis · 9888 / 9916 |
| B007 · A009 | Chemin des Remparts `w948973056` 0,89 m | 100,41 / -97,58 / 15,85 | Rec. · 0,0590 / 0,0590 m² | Murets, terrasses et garde-corps · 11161 / 11171 |
| B008 · A010 | Chemin de Ronde Abbatial `w949337164` 1,09 m | 55,43 / 15,55 / 53,01 | Rec. · 0,0571 / 0,0571 m² | Murets, terrasses et garde-corps · 14321 / 14331 |
| B009 · A011 | `w948341885` 1,25 m | 35,49 / -61,55 / 35,57 | Rec. · 0,0547 / 0,1497 m² | Sud • Chaperons à coupe commune · 44 / 84 |
| B010 · A012 | Chemin de Ronde Abbatial `w949339110` 3,89 m | 54,11 / -2,17 / 48,52 | Rec. · 0,0544 / 0,0544 m² | Murets, terrasses et garde-corps · 20201 / 20211 |
| B011 · A013 | Chemin de Ronde Abbatial `w949339113` 3,23 m | 55,03 / -1,53 / 50,50 | Rec. · 0,0536 / 0,0536 m² | Murets, terrasses et garde-corps · 20161 / 20891 |
| B012 · A014 | Chemin des Remparts `w949131545` 1,61 m | 85,20 / 77,33 / 35,16 | Rec. · 0,0532 / 0,0532 m² | Courtines et mâchicoulis · 9294 / 9322 |
| B013 · A015 | `w41669745` 0,90 m | -26,51 / -61,51 / 39,21 | Rec. · 0,0525 / 0,1413 m² | Murs • 029.0 • M59 + Sud • Chaperons à coupe commune · 207 / 1024 |
| B014 · A016 | Chemin des Remparts `w1539813856` 5,54 m | 141,35 / 10,62 / 17,74 | Rec. · 0,0476 / 0,0476 m² | Courtines et mâchicoulis · 6975 / 7003 |
| B015 · A017 | Chemin des Remparts `w949131545` 1,56 m | 80,71 / 86,21 / 35,20 | Rec. · 0,0466 / 0,0466 m² | Courtines et mâchicoulis · 9692 / 9720 |
| B016 · A018 | Chemin des Remparts `w1539813856` 5,48 m | 141,17 / 13,11 / 17,76 | Rec. · 0,0462 / 0,0462 m² | Courtines et mâchicoulis · 7059 / 7087 |
| B017 · A019 | Chemin des Remparts `w949128743` 1,20 m | 128,37 / -62,58 / 16,00 | Rec. · 0,0436 / 0,0436 m² | Courtines et mâchicoulis · 4992 / 5020 |
| B018 · A020 | Chemin des Remparts `w949131545` 1,64 m | 84,94 / 83,71 / 35,19 | Rec. · 0,0435 / 0,0435 m² | Courtines et mâchicoulis · 9518 / 9546 |
| B019 · A021 | Chemin des Remparts `w949128746` 3,58 m | 139,33 / 7,04 / 17,59 | Rec. · 0,0424 / 0,0424 m² | Courtines et mâchicoulis · 6835 / 6863 |
| B020 · A022 | Chemin des Remparts `w949131545` 1,48 m | 82,32 / 85,77 / 35,20 | Rec. · 0,0413 / 0,0413 m² | Courtines et mâchicoulis · 9636 / 9664 |
| B021 · A023 | Chemin de Ronde Abbatial `w41663631` 5,80 m | 11,28 / -43,94 / 44,84 | Rec. · 0,0412 / 0,0441 m² | Murets, terrasses et garde-corps · 19041 / 19051 |
| B022 · A024 | `w948341885` 1,24 m | 58,88 / -49,71 / 35,44 | Rec. · 0,0411 / 0,0688 m² | Murets, terrasses et garde-corps · 6984 / 6994 |
| B023 · A025 | Chemin des Remparts `w1539813856` 4,97 m | 140,44 / 14,62 / 17,77 | Rec. · 0,0411 / 0,0411 m² | Courtines et mâchicoulis · 7115 / 7143 |
| B024 · A026 | Chemin des Remparts `w949131545` 1,60 m | 85,36 / 82,99 / 35,19 | Rec. · 0,0408 / 0,0408 m² | Courtines et mâchicoulis · 9490 / 9518 |
| B025 · A027 | Chemin des Remparts `w949131545` 1,59 m | 85,67 / 82,21 / 35,19 | Rec. · 0,0403 / 0,0403 m² | Courtines et mâchicoulis · 9462 / 9490 |
| B026 · A028 | Chemin des Remparts `w1539813856` 4,62 m | 140,43 / 8,29 / 17,69 | Rec. · 0,0402 / 0,0402 m² | Courtines et mâchicoulis · 6891 / 6919 |
| B027 · A029 | `w41669745` 1,88 m | -36,66 / -62,59 / 37,83 | Rec. · 0,0262 / 0,0655 m² | Murets, terrasses et garde-corps · 1194 / 1204 |
| B028 · A030 | `w949680061` 0,91 m | -47,69 / 13,67 / 61,21 | Rec. · 0,0256 / 0,0939 m² | Murets, terrasses et garde-corps · 15581 / 15591 |
| B029 · A031 | Chemin des Remparts `w537969261` 3,08 m | 54,16 / 66,57 / 40,65 | Rec. · 0,0241 / 0,0418 m² | Murets, terrasses et garde-corps · 13781 / 13791 |
| B030 · A032 | Chemin de Ronde Abbatial `w41663631` 2,62 m | 45,32 / -28,90 / 48,09 | Rec. · 0,0222 / 0,0556 m² | Murets, terrasses et garde-corps · 8457 / 8467 |
| B031 · A033 | Chemin de Ronde Abbatial `w41663631` 0,95 m | 7,03 / -50,35 / 43,50 | Rec. · 0,0220 / 0,0455 m² | Murets, terrasses et garde-corps · 784 / 794 |
| B032 · A034 | Grande Rue `w41667868` 1,71 m | 105,04 / 14,60 / 22,44 | Rec. · 0,0214 / 0,0697 m² | Murets, terrasses et garde-corps · 11271 / 11281 |
| B033 · A035 | Chemin de Ronde Abbatial `w41663631` 2,39 m | 45,78 / -34,31 / 46,35 | Rec. · 0,0161 / 0,0490 m² | Murets, terrasses et garde-corps · 6660 / 6666 |
| B034 · A036 | Venelle du Tripot `w948597646` 1,07 m | 47,18 / -37,26 / 39,61 | Rec. · 0,0155 / 0,1045 m² | V57 • Jardin sud • Chaperons et joints d’angle · 269 / 519 |
| B035 · A037 | Parvis de l'Église `w71128553` 1,17 m | 102,01 / 14,27 / 25,33 | Rec. · 0,0152 / 0,0412 m² | Murets, terrasses et garde-corps · 11331 / 11341 |
| B036 · A038 | Montée aux Poulains `w1416099781` 4,00 m | -49,00 / -86,57 / 26,25 | Rec. · 0,0150 / 0,0446 m² | Murets, terrasses et garde-corps + Murs • 027.0 • M68 · 1644 / 64 |
| B037 · A039 | Venelle du Tripot `w948597641` 1,23 m | 56,60 / -25,19 / 43,13 | Rec. · 0,0147 / 0,0843 m² | Murets, terrasses et garde-corps · 7503 / 7509 |
| B038 · A040 | Venelle du Tripot `w948597643` 1,57 m | 53,94 / -30,96 / 41,16 | Rec. · 0,0143 / 0,0829 m² | Murets, terrasses et garde-corps · 7540 / 7546 |
| B039 · A041 | Impasse de la Tour Basse `w948742292` 0,93 m | 114,23 / -40,59 / 13,49 | Rec. · 0,0143 / 0,0414 m² | Murets, terrasses et garde-corps · 10691 / 10701 |
| B040 · A042 | Escalier des Monteux `w948335742` 0,85 m | 26,27 / -78,45 / 29,70 | Rec. · 0,0140 / 0,0408 m² | Murets, terrasses et garde-corps · 5624 / 5630 |
| B041 · A043 | Chemin de Ronde de la Barbacane `w41665654` 2,83 m | 53,32 / 35,13 / 46,32 | Rec. · 0,0120 / 0,0836 m² | Murets, terrasses et garde-corps · 3200 / 3206 |
| B042 · A044 | Chemin de Ronde Abbatial `w949339113` 1,34 m | 58,92 / 2,02 / 49,55 | Rec. · 0,0111 / 0,0500 m² | Murets, terrasses et garde-corps · 14881 / 14891 |
| B043 · A045 | `w948635369` 1,11 m | 98,17 / -20,37 / 27,57 | Rec. · 0,0100 / 0,0416 m² | Murets, terrasses et garde-corps · 9413 / 9423 |
| B044 · A046 | `w949713956` 2,02 m | -64,77 / 8,72 / 59,82 | Rec. · 0,0065 / 0,0796 m² | Murets, terrasses et garde-corps · 2997 / 15491 |
| B045 · A047 | `w537969287` 1,53 m | 48,40 / 49,63 / 51,62 | Rec. · 0,0059 / 0,0425 m² | Murs • 056.0 • M70 + V42 • 05 · Parapet et couvertines · 101 / 574 |
| B046 · A048 | Venelle du Tripot `w34589634` 0,72 m | 57,61 / -47,86 / 35,99 | Rec. · 0,0053 / 0,0414 m² | Murs • 039.0 • M170 + V57 • Jardin sud • Chaperons et joints d’angle · 15 / 9 |
| B047 · A049 | Escalier du Gué `w948587916` 0,79 m | 80,93 / -46,40 / 26,67 | Rec. · 0,0046 / 0,0416 m² | Murets, terrasses et garde-corps · 7917 / 7927 |
| B048 · A050 | `w537969287` 1,27 m | 45,64 / 52,60 / 52,72 | Rec. · 0,0037 / 0,0501 m² | Murets, terrasses et garde-corps + Murs • 016.0 • M03 · 634 / 939 |
| B049 · A051 | Chemin de Ronde Abbatial `w41663631` 3,86 m | 45,57 / -26,55 / 48,32 | Rec. · 0,0032 / 0,0441 m² | Murets, terrasses et garde-corps · 19701 / 19711 |
| B050 · A052 | `w949680061` 0,77 m | -47,59 / 12,63 / 61,52 | Rec. · 0,0032 / 0,0410 m² | Murets, terrasses et garde-corps · 15611 / 15621 |
| B051 · A053 | Parvis de l'Église `w71128553` 1,57 m | 101,77 / 14,75 / 23,55 | Rec. · 0,0021 / 0,0421 m² | Murets, terrasses et garde-corps · 11551 / 11561 |
| B052 · A054 | `w948229042` 3,66 m | -98,19 / -47,33 / 16,38 | Rec. · 0,0000 / 0,0532 m² | Murets, terrasses et garde-corps · 2728 / 20971 |
| B053 · A055 | `w948846339` 5,38 m | 49,88 / -120,42 / 13,90 | Rec. · 0,0000 / 0,0459 m² | Tour du Roy • enceinte et parapet · 556 / 574 |

### Sans voie attribuée (34)

| Repère | Voie et distance | X / Y / Z | Mesures | Ouvrages et faces |
|---|---|---|---|---|
| B102 · A104 | — | 8,22 / -42,74 / 44,66 | Rives · 2,62 m · 26,6 cm | Murets, terrasses et garde-corps · 19571 / 19641 |
| B103 · A105 | — | 7,76 / -41,28 / 44,66 | Rives · 2,03 m · 32,6 cm | Murets, terrasses et garde-corps · 19551 / 19661 |
| B104 · A106 | — | 47,31 / -78,38 / 19,73 | Rives · 1,34 m · 25,8 cm | Murets, terrasses et garde-corps · 240 / 5511 |
| B105 · A107 | — | 8,00 / -38,87 / 44,67 | Rives · 1,24 m · 28,7 cm | Murets, terrasses et garde-corps · 19531 / 19691 |
| B106 · A108 | — | 40,77 / -80,53 / 22,69 | Rives · 1,14 m · 31,6 cm | Murets, terrasses et garde-corps · 215 / 5416 |
| B107 · A109 | — | -42,58 / -8,00 / 66,66 | Rives · 1,00 m · 19,0 cm | Remblais et soutènements ouest · 42 / 60 |
| B108 · A110 | — | -42,72 / 5,24 / 66,66 | Rives · 1,00 m · 19,0 cm | Remblais et soutènements ouest · 96 / 114 |
| B109 · A111 | — | -45,97 / 8,06 / 66,66 | Rives · 1,00 m · 19,0 cm | Remblais et soutènements ouest · 150 / 168 |
| B110 · A112 | — | -100,45 / 16,72 / 39,13 | Rives · 0,95 m · 23,5 cm | Murets, terrasses et garde-corps · 1966 / 16951 |
| B111 · A113 | — | 0,25 / 54,68 / 48,67 | Rives · 0,76 m · 22,9 cm | Murs • 049.0 • M27 · 2 / 20 |
| B112 · A114 | — | 7,96 / -42,01 / 44,66 | Rives · 0,75 m · 31,3 cm | Murets, terrasses et garde-corps · 19561 / 19651 |
| B079 · A081 | — | 110,50 / -98,59 / 15,57 | Rec. · 0,3881 / 0,3881 m² | Courtines et mâchicoulis · 3038 / 3076 |
| B080 · A082 | — | 45,89 / 49,50 / 55,83 | Rec. · 0,2941 / 5,5295 m² | V42 • 05 · Parapet et couvertines · 2332 / 2338 |
| B081 · A083 | — | 46,80 / -28,11 / 49,78 | Rec. · 0,0758 / 0,1332 m² | Murets, terrasses et garde-corps · 7997 / 20881 |
| B082 · A084 | — | 2,63 / 56,91 / 48,13 | Rec. · 0,0518 / 0,0598 m² | Murets, terrasses et garde-corps + Murs • 048.0 • M58 · 2282 / 5 |
| B083 · A085 | — | 68,74 / -27,33 / 38,53 | Rec. · 0,0494 / 0,0772 m² | Murets, terrasses et garde-corps · 8697 / 8707 |
| B084 · A086 | — | 36,63 / -23,71 / 47,88 | Rec. · 0,0430 / 0,0430 m² | Murets, terrasses et garde-corps · 8357 / 8367 |
| B085 · A087 | — | 50,96 / -1,67 / 48,52 | Rec. · 0,0412 / 0,0412 m² | Murets, terrasses et garde-corps · 20171 / 20181 |
| B086 · A088 | — | 41,88 / 13,89 / 46,86 | Rec. · 0,0411 / 0,0411 m² | Murets, terrasses et garde-corps · 18001 / 18011 |
| B087 · A089 | — | -18,58 / -91,87 / 35,60 | Rec. · 0,0408 / 0,0408 m² | Murets, terrasses et garde-corps · 3907 / 3913 |
| B088 · A090 | — | 47,23 / -7,75 / 48,43 | Rec. · 0,0406 / 0,0406 m² | Murets, terrasses et garde-corps · 20801 / 20811 |
| B089 · A091 | — | -5,65 / -92,41 / 33,28 | Rec. · 0,0268 / 0,0671 m² | Murets, terrasses et garde-corps · 2118 / 2128 |
| B090 · A092 | — | 87,11 / 7,36 / 35,39 | Rec. · 0,0136 / 0,0457 m² | Murets, terrasses et garde-corps · 10043 / 10053 |
| B091 · A093 | — | 47,45 / -64,54 / 34,60 | Rec. · 0,0135 / 0,0445 m² | Murets, terrasses et garde-corps · 6012 / 6018 |
| B092 · A094 | — | -59,66 / -77,92 / 22,01 | Rec. · 0,0135 / 0,0404 m² | Murets, terrasses et garde-corps · 1592 / 1602 |
| B093 · A095 | — | -51,99 / -37,04 / 52,84 | Rec. · 0,0133 / 0,0631 m² | Murets, terrasses et garde-corps · 4458 / 4806 |
| B094 · A096 | — | -21,00 / -93,87 / 33,58 | Rec. · 0,0111 / 0,0510 m² | Murets, terrasses et garde-corps · 2046 / 2056 |
| B095 · A097 | — | 85,03 / 30,58 / 33,08 | Rec. · 0,0111 / 0,0421 m² | Murets, terrasses et garde-corps · 13301 / 13311 |
| B096 · A098 | — | -22,45 / -91,64 / 35,45 | Rec. · 0,0044 / 0,0445 m² | Murets, terrasses et garde-corps · 3865 / 3871 |
| B097 · A099 | — | -21,00 / -94,85 / 32,38 | Rec. · 0,0022 / 0,0408 m² | Murets, terrasses et garde-corps · 2056 / 2062 |
| B098 · A100 | — | 43,14 / 0,47 / 76,56 | Rec. · 0,0000 / 4,3504 m² | V56 • 27 · Chaperons de rive · 672 / 690 |
| B099 · A101 | — | 47,18 / 10,59 / 76,56 | Rec. · 0,0000 / 3,7850 m² | V56 • 27 · Chaperons de rive · 2346 / 2364 |
| B100 · A102 | — | 44,48 / -125,22 / 13,90 | Rec. · 0,0000 / 0,0459 m² | Tour du Roy • enceinte et parapet · 472 / 490 |
| B101 · A103 | — | 49,04 / -123,64 / 13,90 | Rec. · 0,0000 / 0,0459 m² | Tour du Roy • enceinte et parapet · 514 / 532 |

## Comparaison avec V64

112 groupes ont un correspondant unique. Le relevé V65 compte 0 groupes sans correspondance unique dans V64. Une absence au relevé suivant ne suffit pas à démontrer une correction. Pour les repères ci-dessous, ouvrir `Retouches.blend`.

### Repères V64 sans correspondance unique (2)

| Repère | Voie et distance | X / Y / Z | Mesures | Ouvrages et faces |
|---|---|---|---|---|
| A001 | Chemin des Remparts `w948956206` 1,15 m | 54,76 / -116,97 / 15,81 | Rec. · 0,2912 / 0,2912 m² | Courtines et mâchicoulis · 249 / 287 |
| A004 | Chemin des Remparts `w948956206` 1,12 m | 63,67 / -115,22 / 15,93 | Rec. · 0,2334 / 0,2758 m² | Courtines et mâchicoulis · 805 / 843 |
