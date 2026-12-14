# Transept nord, raccord sur le toit du cloître

Le cadrage `ExtTransept` de la [série 360°](vues.py) révèle le revers en chaux sous les lancettes, les abouts rectangulaires du mur ouest et des morceaux du relevé « Merveille » devant et entre les deux. La [photo de face 033](../../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_033.jpg) situe l’appui continu et les rouleaux de l’archivolte. La [vue oblique 030](../../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_030.jpg) précise les ressauts des contreforts et la petite porte à hauteur du chemin de ronde. La [vue 026](../../References/photos/previews/abbatiale-exterieur-fleche/abbatiale-exterieur-fleche_026.jpg) montre le côté est.

[bras_nord.py](bras_nord.py) ajoute un parement à noyau plein sous les quatre lancettes et le retourne sur les flancs. Les fragments parasites sont enveloppés par la maçonnerie. Le relevé, les baies et les parements intérieurs restent intacts. L’appui descend de 87,276 à 87,032 m NGF vers le cloître. Les premiers plombs sont à 87,32 m et le verre à 87,34 m. Les deux rouleaux de l’arc suivent le gabarit des oculi et du pignon existant.

Le [nuage IGN](../releves.md) donne des points hauts autour de 93,8 m sur le retour ouest et 94,5 m sur l’épaulement voisin. La restitution retient respectivement 93,92 et 94,76 m au point haut des couronnements. La pente des glacis, le détail des 818 pierres et la porte de chêne fermée au fond du tableau sombre sont des interprétations. Les matériaux et les échelles de texture proviennent du transept, du chemin de ronde et des arcatures ouest.

## Contrôles sur les objets extraits du maître

Première intersection sur 30 602 rayons de `ExtTransept`, un pixel sur trois dans chaque direction. La sélection couvre les maçonneries, le pignon, la toiture sud du cloître, les arcatures, la balustrade et les relevés voisins.

| Surface touchée | Avant | Après |
|---|---:|---:|
| Abouts des arcatures ouest, tous matériaux | 3 818 | 0 |
| Revers de chaux du bras nord | 4 238 | 31 |
| Relevé Merveille dans le cadre entier | 7 120 | 588 |
| Vitrage | 1 236 | 1 236 |
| Fers et plombs | 199 | 199 |

Les impacts résiduels du relevé contrôlés au pas de quatre pixels se trouvent à gauche du bras, vers le réfectoire. Les 810 sommets et centres de triangles du verre ont été testés depuis la caméra et trois autres points de vue sur le cloître. Aucun des 3 240 rayons n’est coupé par le parement ajouté. Aucune intersection entre ce parement et le verre. Les 360 sondes de l’archivolte retrouvent le mur en arrière. L’objet comprend 5 886 faces à UV non dégénérés et 7 848 sommets. Ses composants sont fermés et orientés. Une seconde exécution ne les duplique pas.
