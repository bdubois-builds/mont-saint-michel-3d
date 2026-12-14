# Les deux étages d’arcades sous la terrasse occidentale

La vue sud du drone (capture 8) montre deux arcs arrondis au niveau du soubassement et deux baies de taille inégale en retrait à l’étage. Leurs sommets sont plus pointus, surtout celui de gauche. La photo `exterieur-vue-baie_059.jpg` montre les petits cintres dans les embrasures hautes. Les vues `_086` et `_196` permettent de distinguer les deux arcs du bas au-dessus du parapet. Ces vues lointaines renseignent la silhouette et la profondeur apparente. Elles ne permettent pas de compter chaque pierre.

## Ajustement au relevé

Le maillage « Tribunes et bâtiments monastiques » conserve relief et texture, mais ses arêtes sont irrégulières au bord de ces ouvertures. Pour poser les encadrements, trois grilles de 1 040 × 540 rayons parallèles au pas de 13 mm ont servi à relever le décrochement des parois dans des repères distincts. Des coupes horizontales donnent les largeurs et les départs des courbes. Les altitudes ci-dessous sont celles du modèle, en mètres. Les valeurs arrondies décrivent les profils ajustés, sans prétention à une exactitude centimétrique sur le monument.

| Arc vu du sud | Largeur entre tableaux | Départ | Sommet de l’intrados |
|---|---:|---:|---:|
| Bas gauche | 4,49 | 64,55 | 66,79 |
| Bas droit | 3,73 | 65,22 | 67,10 |
| Étage gauche | 3,64 | 74,34 | 76,85 |
| Étage droit | 2,33 | 74,78 | 76,29 |
| En retrait à gauche | 1,41 | 74,47 | 75,21 |
| En retrait à droite | 1,46 | 74,62 | 75,37 |

Les arcs sont taillés en deux branches circulaires tangentes aux piédroits. Chaque paire se rejoint à la clef sur un lit vertical. La profondeur du retour varie de 40 à 41 cm sur les quatre encadrements principaux et de 17 à 19 cm pour les petits cintres. La pente des parements suit le relevé. La taille des claveaux, le chanfrein, la nuance du granite et les joints en retrait sont des restitutions. Le contrefort qui masque une partie de l’arc inférieur gauche reste en place. Les vestiges intermédiaires irréguliers, les fonds des baies et les parapets restent ceux du relevé. Aucune surface nouvelle ne ferme les ouvertures.

## Contrôles locaux

`terrasse.appliquer()` crée un objet dans la collection du relevé, avec des copies des matériaux du projet. Un deuxième appel sur la même scène n’ajoute rien. L’original du relevé ne subit aucune découpe.

Les essais sur chargement partiel de `Traverse-Arches.blend` ont donné 110 claveaux, 94 assises et six lits continus. Chacun des 204 blocs recoupe le lit de son arc et chacun des six lits recoupe le parement existant. Sept pieds recoupent directement la peau du relevé. Les cinq autres sont enchâssés, dont trois sous la cote 63,20 du soubassement. Les rayons vers le haut et vers le sud à partir de leurs centres rencontrent les parois de sortie. Ce contrôle vérifie le raccord visuel dans la maquette, sans constituer un calcul de structure.

Sur les 210 volumes fermés, les volumes signés sont tous positifs. Aucune arête ouverte ou d’orientation incohérente, aucune auto-intersection entre triangles disjoints d’une même pièce et aucune des 4 992 faces sans aire UV. Les pièces s’interpénètrent volontairement au niveau des lits et dans la pierre existante.

## Parement des maçonneries

Les témoins 04 à 06 montrent aussi une perte de détail sur les maçonneries entre les arcs. Une copie locale du matériau reçoit une projection métrique des moellons de granite à 2,30 m, avec le même traitement du relief des joints qu’au Saut-Gaultier. La contribution des moellons plafonne à 63 % pour conserver la teinte et la patine du relevé. Ce mélange de couleurs ne modifie pas la transparence.

Le masque épouse trois plans de profondeur et la joue ouest. Des retraits graduels limitent son influence près des jours, du sol, des touffes d’herbe et sur les fonds sombres. Les positions ont été contrôlées par rayons sur la caméra 04 et par projection du masque sur le témoin. Sur chargement partiel, 4 411 sommets contribuent au masque et 9 683 faces reçoivent ce matériau. Les deux ordres d’application avec le parement du Saut-Gaultier donnent les mêmes nombres et aucune face ni sommet en commun. Le détail de joint est une interprétation du matériau, sans déplacement des surfaces du relevé.
