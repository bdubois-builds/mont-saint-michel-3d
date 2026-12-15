# Toitures des deux bas-côtés de la nef romane

## Origine de la bande claire

La vue aérienne `Photo • Toits` a révélé une large bande claire entre la tourelle et la façade occidentale. Le rayon passant par le pixel (226, 182) du rendu de 448 × 252 pixels, origine en haut à gauche, rencontrait d’abord le matériau « Lames de la nef » à 91,298 m sur la deuxième tribune sud. La surface du scan située derrière, à 90,509 m sur ce même rayon, restait masquée. Les plafonds modélisés à plat dans [le générateur de la nef](../Historique/Abbatiale/scripts/nef.py) traversaient la pente des ardoises.

Les clichés [025](../References/par-zone/abbaye/exterieur/nef-flancs/commons/abbatiale-exterieur-fleche_025.jpg) au sud et [036](../References/par-zone/abbaye/exterieur/nef-flancs/commons/abbatiale-exterieur-fleche_036.jpg) depuis le cloître permettent de repérer les fenêtres hautes et les parapets. L’inclinaison des versants provient du LiDAR HD IGN, dalle 0367_6847, altitudes IGN69.

## Correction

[collateraux.py](collateraux.py) ajoute deux couvertures d’ardoises et leurs chéneaux en zinc au fichier maître après la reprise de la nef. La pente et le nu extérieur des murs sont exprimés dans le repère de [bras_transept.py](../Construction/bras_transept.py). En mètres, pour `t = u + 14` et une distance horizontale `r` comptée depuis la rive vers la nef, l’altitude des deux rampants suit les relations suivantes.

| Versant | Rive v | Altitude z | Pente |
|---|---|---|---|
| Sud | −10,55 + 0,04 t | 89,0161 − 0,003355 t + 0,66986 r | 33,8° |
| Nord | 9,35 + 0,04 t | 88,7641 + 0,002016 t + 0,69738 r | 34,9° |

Le raccord supérieur plafonne à 91,298 m sous les appuis à 91,315 m. L’ardoise conserve le motif à l’échelle de la couverture de la nef. Dans les huit travées, la sous-face du plafond de la tribune suit désormais la pente vers son mur de fond. Le déplacement vertical maximal atteint 2,49 m au nord et 2,10 m au sud. Le mur de fond recule aussi localement au nord pour passer derrière le parapet. Ces changements concernent le volume des tribunes, sans déplacement des baies, des arcades ou des voûtes basses. Le modèle des tribunes ainsi obtenu reste une interprétation de l’intérieur des combles.

## Mesures sur la géométrie recalculée

Les premiers retours IGN dans la bande `−27,3 < u < −8`, `0,60 < r < 3,68`, `z > 88` ont servi à ajuster les plans par moindres carrés avec rejet itératif des résidus supérieurs à 12 cm. Les écarts verticaux absolus ci-dessous sont calculés par rayons sur les ardoises finales, en réintégrant les valeurs rejetées lors de l’ajustement. La bande inclut quelques retours des murs voisins.

| Versant | Points | Médiane | 90ᵉ centile | 95ᵉ centile |
|---|---:|---:|---:|---:|
| Sud | 944 | 1,6 cm | 5,5 cm | 9,2 cm |
| Nord | 1 244 | 2,3 cm | 7,4 cm | 23,9 cm |

Sur un extrait incluant le scan, la couverture haute, la tourelle, les bras du transept, les tribunes, les bas-côtés, le portail et la façade ouest, 677 des 840 rayons passant par la bande sud atteignaient d’abord le bois avant correction. Après correction, aucun ne l’atteint et 641 rencontrent les ardoises neuves. La bande couvre les pixels `183 ≤ x ≤ 266` et `400 ≤ x + y ≤ 409` de la caméra indiquée ci-dessus.

Le contrôle d’intersection des triangles des ardoises avec les huit tribunes et le portail occidental ne touche ni le bois, ni les vitres, ni les fers. À l’ouest, les ardoises pénètrent dans la pierre et les joints de la façade pour fermer le raccord. Des contacts avec le scan restent possibles le long des rampants. La validation du maillage Blender n’a nécessité aucune correction de ses 240 faces.
