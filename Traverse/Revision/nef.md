# Couverture de la nef romane

Les [vues 000, 225 et 315](../References/photos/benchmark/vues-360/README.md) signalaient des lames de bois visibles depuis l’extérieur. Les clichés [021](../References/par-zone/abbaye/exterieur/nef-flancs/commons/abbatiale-exterieur-fleche_021.jpg) et [036](../References/par-zone/abbaye/exterieur/nef-flancs/commons/abbatiale-exterieur-fleche_036.jpg) montrent le rapport entre la pente d’ardoise, le faîtage et le parapet. Deux rendus Cycles de contrôle, depuis le nord et depuis la façade occidentale, ont été recalculés sur un extrait avec la tour, les bras du transept et la tourelle reconstruits.

Les contrôles géométriques ont été répétés sur les objets extraits du fichier assemblé, après application de `degre.py` et `toitures.py`. Avant la reprise de la nef, seuls 16 947 des 43 742 sommets du lambris et de sa charpente rencontraient le maillage « Abbatiale » sur un rayon vertical lancé vers le haut. Cette mesure porte sur la coque du scan seule. Une couverture strictement plane ajustée aux relevés laisserait encore du bois dépasser de 1,03 m au nord-ouest.

## Géométrie et matériaux

[nef.py](nef.py) intervient après la reprise du portail et des bras du transept. Il crée un objet de 7 530 faces, depuis le revers du fronton occidental jusqu’au parement de la tour. Les deux pans reprennent les ardoises bleu foncé existantes. Les coordonnées UV suivent la distance parcourue le long du rampant et l’échelle physique du motif. Le faîtage et les retours reprennent le plomb patiné. Une fermeture en granit comble le vide derrière le fronton. La correction abaisse 1 208 sommets du scan sous l’ardoise.

Le repère est celui de [bras_transept.py](../Construction/bras_transept.py). Le faîtage suit les droites ajustées aux premiers retours LiDAR HD IGN de la dalle 0367_6847 en Lambert-93, altitudes IGN69. Avec `t = u + 14,29`, on obtient `v = −0,6226 + 0,04498 t` et `z = 102,5745 − 0,00061 t`. Les pentes verticales par mètre horizontal valent 1,1867 au sud et 1,2011 au nord.

**Limite au nord-ouest.** Le berceau intérieur existant est décalé par rapport à cet axe. Un coyau arrondi passe au-dessus du bois et revient vers la rive. Ce raccord est une interprétation qui préserve le volume intérieur. Il s’écarte localement de 1,27 m au maximum du plan théorique prolongé jusqu’au fronton.

## Contrôles

Les mesures verticales portent sur la surface d’ardoise triangulée, hors faîtage en plomb. Le sous-ensemble des premiers retours correspond à `−27 < u < −7,6`, `|v + 0,58 − 0,0415 t| < 4,7` et `z > 91`. Il a aussi servi à ajuster les plans. Les deux extrémités du toit sont hors de cette fenêtre.

| Zone | Points | Écart absolu médian | 90ᵉ centile |
|---|---:|---:|---:|
| Sud | 1 777 | 3,4 cm | 9,8 cm |
| Nord | 2 231 | 5,3 cm | 58,9 cm |
| Ensemble | 4 008 | 4,2 cm | 41,1 cm |

Aucun triangle du lambris et de sa charpente ni du portail repris ne coupe les pans d’ardoise dans le test d’intersection Blender. Les écarts verticaux minimaux aux sommets testés sont respectivement de 10,7 cm et 4,6 cm. Les 43 742 sommets du bois sont sous les ardoises. Quatre contacts avec le scan subsistent aux deux extrémités de la rive sud, aux raccords avec le bâti. Le contrôle vise la continuité visuelle extérieure. Il ne certifie pas un assemblage volumique étanche.
