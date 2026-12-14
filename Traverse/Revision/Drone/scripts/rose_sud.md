# Transept sud, oculus et baies en plein cintre

La photo aérienne 11 montre un oculus entier au-dessus des deux baies. Le premier rendu du projet assemblé montrait un décrochement sombre sous le triangle du pignon. Deux couches superposées masquaient la vitre ronde, le pignon de maçonnerie et le relevé de l’abbatiale. Le relevé masquait également la quasi-totalité des deux vitrages en plein cintre.

Les trois vitrages existants sont conservés, avec leurs fers, leur matériau et leurs positions. Le centre de l’oculus est à 93,602 m d’altitude dans le repère du projet et son rayon mesure 1,189 m dans le maillage. Le parement extérieur reprend le profil des rampants et ménage une ouverture dans toute son épaisseur. Trois rangs concentriques de pierre, les claveaux des deux baies basses et les trois glacis sont restitués en relief. L’épaisseur des moulures et le profil des glacis sont des interprétations de la référence aérienne.

Deux modificateurs réversibles réservent les ouvertures sur les maillages évalués. Ils masquent les 18 faces des trois blocs centraux du pignon ainsi que 1 781 faces du relevé dans la zone recouverte par la reprise. Les intérieurs et le bras nord ne sont pas modifiés.

## Contrôle sur extraction partielle dans Blender 4.5

Sondage au pas de 4 cm à l’intérieur des polygones vitrés. Chaque rayon part à 1 mm du verre et parcourt 2 m vers l’extérieur, perpendiculairement à la façade.

| Vitrage | Sondes | Contacts avec le pignon avant | Contacts avec le relevé avant | Contacts après reprise |
|---|---:|---:|---:|---:|
| Oculus | 2 770 | 2 770 | 2 770 | 0 |
| Baie ouest | 3 283 | 0 | 3 283 | 0 |
| Baie est | 3 283 | 0 | 3 171 | 0 |

Le dernier comptage inclut les deux maillages sources et le parement ajouté. Les 1 980 faces ajoutées ne comportent aucune arête non-manifold ni aucune face d’aire UV nulle. Un second appel à `appliquer()` ne crée rien. Ces contrôles portent sur la géométrie et laissent à la comparaison des rendus le contrôle de la lumière.
