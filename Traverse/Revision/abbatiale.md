# Église abbatiale et dernier étage de la Merveille

La comparaison porte sur la nef, le sanctuaire, le cloître, la galerie occidentale et le réfectoire. Le [module Blender](abbatiale.py) conserve les positions du bâti et les caméras du film. Il retouche les matériaux, corrige les appuis de deux baies et dégage le mur oriental du réfectoire. Il crée deux maillages, le parement de la trappe du chœur et les deux bancs du réfectoire.

## Références et cadrages

Les six dossiers de [l’intérieur de l’abbaye](../References/par-zone/abbaye/interieur) regroupent 201 fichiers photographiques. Le dépouillement par planches couvre 66 vues classées dans la nef, 7 dans le mobilier, 11 dans le chœur, une dans la croisée, 80 dans le cloître et 36 dans le réfectoire. Les intitulés des dossiers sont parfois approximatifs. La nef inclut notamment des photographies du chœur. Les [aperçus supplémentaires](../References/photos/previews) complètent la lecture, avec les séries `abbatiale-interieur_058` à `066`, `merveille-cloitre_080` à `090` et `merveille-refectoire_037` à `039`. Plusieurs vues reproduisent le même lieu ou proviennent d’une même séquence. Les crédits et les dates figurent dans le [manifeste](../References/photos/manifest.csv).

Le [plan d’Édouard Corroyer de 1877, figure 17](https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf#page=108), situe l’église, le cloître et la grande salle orientale. Les coupes 23 et 24 montrent la superposition des grandes arcades, des tribunes et des fenêtres hautes. Les coupes 58 et 59 précisent les niveaux respectifs de la Merveille. Les travées détruites à l’ouest et les anciennes cloisons de la prison visibles sur le plan historique ne sont pas reprises. La [notice photographique](../References/NOTICE-photos.md) crédite les images de la nef et du sanctuaire.

Pour rapprocher les perspectives, on projette les repères du modèle dans le cadre de la photographie. Une optimisation par moindres carrés avec perte robuste réduit l’influence des pointages incertains. La hauteur de l’œil reste proche de celle d’un visiteur. Les valeurs arrondies dans [rendre.py](rendre.py) s’expriment dans les repères locaux `nef` pour l’église et `abbaye` pour la Merveille. Les focales correspondent à la caméra virtuelle. Les points de vue estimés ne constituent pas un relevé du monument.

| Vue | Position locale en mètres | Azimut et élévation | Focale | Décalage vertical |
|---|---|---|---|---|
| Nef | −33,60 / 0 / 1,65 | 0° / 29,78° | 27,91 mm | −0,0769 |
| Sanctuaire | −2,10 / 0 / 2,06 | 0° / 35,97° | 17,30 mm | −0,0087 |
| Cloitre | −10,84 / −10,33 / 1,72 | 51,78° / 1,40° | 26,53 mm | 0 |
| Galerie | −10,35 / −4,00 / 1,76 | 127,30° / 0,55° | 24 mm | 0 |
| Refectoire | 17,12 / −0,10 / 1,50 | 31,10° / 4,00° | 24 mm | 0 |

Les rendus avant et après conservent le même point de vue par paire. Les photographies varient en exposition, en saison et en balance des blancs. La comparaison privilégie la disposition des travées, la hiérarchie des valeurs et les reflets localisés. Les teintes ne sont pas étalonnées sur une charte.

Quelques pointages illustrent les écarts résiduels. Les coordonnées sont exprimées en pixels depuis le coin supérieur gauche, à la taille des photos. Ces mêmes repères ont servi à régler la perspective. Ils renseignent sur le cadrage, sans constituer un contrôle indépendant de la géométrie.

| Repère | Format de la photo | Pointage photo | Projection du modèle |
|---|---|---|---|
| Nef, pied des marches sur l’axe | 1 080 × 1 920 | 540 / 1 840 | 540 / 1 829 |
| Nef, centre de l’œil de cloches | 1 080 × 1 920 | 540 / 682 | 540 / 684 |
| Sanctuaire, centre de l’oculus | 1 600 × 2 400 | 800 / 60 | 800 / 73 |
| Sanctuaire, bord gauche de la table d’autel | 1 600 × 2 400 | 650 / 2 024 | 640 / 2 029 |
| Cloître, tailloir d’angle | 1 280 × 880 | 320 / 357 | 331 / 355 |
| Galerie, sommet de l’ouverture centrale | 1 280 × 851 | 710 / 244 | 769 / 241 |
| Réfectoire, sommet de la croix | 1 280 × 851 | 1 036 / 389 | 1 036 / 391 |
| Réfectoire, extrémité proche de la table centrale | 1 280 × 851 | 966 / 515 | 1 007 / 512 |

## Nef romane et croisée

La [photo axiale](../References/Nef.jpg) montre la charpente, les marches à la croisée et l’autel. Les vues `abbatiale-interieur_011`, `012`, `016`, `031` et `047` précisent la teinte des bois et le profil des grandes arcades. Neuf repères, dont les marches, les sommets des arcs et l’oculus de la croisée, ont servi au cadrage. Le point de vue est placé en avant du vantail occidental pour dégager la perspective.

La paire 15 du [banc d’essai](../References/photos/benchmark/BENCHMARK_RESULTS.md) suggérait des piles rondes et une longueur excessive. Les [piles composées](../Historique/Abbatiale/scripts/nef.py), les colonnes engagées et les trois registres de l’élévation sont présents. Une vue oblique distingue mieux les éléments des piles. La comparaison axiale ne permet pas de justifier un déplacement des travées.

Les essais Cycles montraient des lames de plafond orangées, des liens très sombres et des bancs plus clairs que dans les vues de jour. Le lambris est assombri, les liens sont éclaircis et les dalles de granite reçoivent un poli plus perceptible. Les quatre maillages employés par les 60 bancs de l’église disposent de trois finitions de bois distinctes de celles de l’orgue et du pupitre. Le contre-jour de la baie axiale reste moins marqué que sur la photographie.

## Sanctuaire et déambulatoire

La [vue du sanctuaire](../References/Sanctuaire.jpg) et les vues `abbatiale-interieur_002`, `004`, `014`, `032` et `041` montrent les trois niveaux du chœur. Onze repères relient l’autel, l’emmarchement, les verrières, les clefs et l’oculus. L’orientation vers le haut permet de voir en même temps la table d’autel et le départ de la lierne.

Le dallage en losanges réfléchissait peu les baies. La correction conserve les motifs de cuisson, renforce l’émail et assombrit les trois tons de terre cuite. Elle atténue le rose des voûtains et des claveaux, rapproche le granite des piles d’un gris chaud et renforce la lumière diffuse du verre en losanges. Les plombs géométriques sont conservés. Dans la scène assemblée, [le traitement du chevet](matieres.py) distingue la face extérieure des vitres par la normale de chaque losange. La lumière intérieure reste ainsi visible dans les premières travées droites, même depuis le fond de la nef.

Le disque uni de l’oculus reçoit six lames légèrement espacées à l’arrière de son anneau. Le nombre de lames et leur largeur sont une interprétation du bois perceptible en haut de la photo.

La paire 16 signalait des piles fortes et un triforium simplifié. Les [réseaux du chœur](../Historique/Abbatiale/scripts/choeur.py) comportent déjà des divisions et des jours. Les motifs fins restent difficiles à lire dans les rendus réduits. Le profil des moulures et la profondeur des sculptures ne sont pas validés à l’échelle centimétrique.

## Chevet vu de l’est

Le [cliché d’AlSepPhoenix](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chevet.jpg) montre une vue latérale. Derrière les arcs-boutants, le granite des baies reste plus sombre que celui des pinacles au soleil. Les vitrages portent des reflets bleu-vert. La vue de contrôle `ChevetEst` est plus frontale et prise en hauteur. Sa caméra est placée en coordonnées monde à (111, 22, 108) m et vise (8, 5, 96) m avec une focale de 67 mm. Elle sert à inspecter le revers des baies, sans prétendre retrouver le cadrage photographique.

Les pierres roses presque blanches au-dessus des baies centrales appartenaient au granite des élévations 05 et 06. Les bandes claires de part et d’autre provenaient de l’enduit des bras du transept. Ces matériaux ne comportent aucune émission. Dans un extrait de 27 objets, le retrait du seul soleil de l’église supprimait la dominante rose de la maçonnerie et les reflets jaune-vert du verre. Cette source, de puissance 31,5, éclairait les deux faces des mêmes maillages sans toucher aux arcs-boutants voisins.

Le [complément du chevet](chevet.py) conserve les textures et les normales de ces pierres. Pour les vues extérieures, il module la correction selon l’orientation de chaque face par rapport au soleil intérieur. Il réduit aussi la brillance de la face extérieure des vitraux. Sur les cinq élévations 03 à 07 isolées, la comparaison des rendus Cycles avant et après ce complément ne relève aucun pixel différent aux deux points de vue intérieurs, à 126 × 224 pixels pour la nef et 149 × 224 pixels pour le sanctuaire.

La compensation de la pierre s’applique aux rayons directs de la caméra. Elle entre progressivement en jeu de 32 à 38 m du point local `nef(-4.5, 0, 7.5)`. Elle laisse donc subsister le risque de surexposition en vue extérieure très rapprochée ou dans un reflet. Il faudra la recalibrer si la direction ou l’intensité du soleil intérieur change. La finesse des réseaux et les reflets du verre du cliché latéral restent approximatifs.

## Cloître et préau

Le cliché [d’Anjelayo](https://commons.wikimedia.org/wiki/File:Abbaye_du_Mont_Saint_Michel%2C_le_clo%C3%AEtre_1.jpg) sert au cadrage oblique depuis l’angle sud-ouest. Les bases et les tailloirs des deux retours donnent seize points. Les vues `merveille-cloitre_011`, `038`, `047` et `078` montrent l’alternance des files et les nuances des fûts. Les [vérifications antérieures des paires 18 et 19](../References/photos/benchmark/fixes/README.md) donnent 137 colonnettes et un diamètre modélisé de 10,9 cm, proche des 11,2 cm estimés sur photo. Les fûts brun-pourpre des restaurations et les fûts plus gris ne sont pas répartis de manière uniforme. Les dimensions et les teintes existantes ont été conservées.

Les haies visibles sur les vues de 2013 à 2015, notamment `017` et `007`, n’apparaissent plus sur les vues `064`, `066` et `067` de 2023 et 2024. La pelouse et la rive de gravier du modèle correspondent à cet état récent. Les écoinçons, en particulier les motifs `070` à `079`, restent plus variés dans les photos. Il faudrait identifier chaque travée avant de reproduire ses sculptures.

## Galerie occidentale

Le [cliché d’AlSepPhoenix](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Cloitre_%2805%29.jpg) montre les trois baies, les deux appuis surélevés et l’ouverture centrale qui descend jusqu’au sol. Quinze points situent les colonnettes, les seuils et les sommets des arcs. Les vues `merveille-cloitre_022` et `023` montrent la baie au loin. L’exposition du ciel change fortement entre les clichés.

Dans Cycles, un rectangle noir recouvrait le bord de la banquette au pied des baies latérales. Le [générateur](../Historique/Cloitre/scripts/enveloppe.py) plaçait à la même hauteur de 0,53 m les dalles de la banquette et leur support sur une largeur de 17,3 cm. Le support est désormais encaissé de 2 mm sous la pierre. Un rendu de détail sur la galerie isolée confirme la disparition de la bande noire. Seuls huit sommets des supports changent. Le vitrage, la surface de la banquette, les colonnettes et le seuil central restent en place.

La paire 20 comparait la caméra `04 • Le réfectoire`, orientée vers l’est, à une photo du pignon du transept au sud. Cette comparaison ne permet pas de reporter les cheminées ou les baies d’un pignon sur l’autre.

## Réfectoire

La [vue oblique 029](../References/par-zone/abbaye/interieur/refectoire/commons/merveille-refectoire_029.jpg) situe la croix et les hautes baies du mur oriental. Dix-sept points repèrent le mur du fond, les lancettes latérales, un entrait et les tables. La [vue frontale 008](../References/par-zone/abbaye/interieur/refectoire/commons/merveille-refectoire_008.jpg) montre le profil des bancs. Les vues `025` et `035` renseignent sur les déplacements du mobilier et sur le reflet des carreaux.

**Mur de la croix.** Dans la scène assemblée, un second mur masquait la partie basse des deux verrières, le pied de la croix et la petite porte sud, jusqu’à 4,04 m de haut. Le rendu du seul réfectoire montrait ces détails. La géométrie du logis oriental traversait la salle d’environ 55 cm. Le revers du logis est à présent en retrait derrière le vitrage, avec des raccords dans les murs latéraux et sous le pavement. Le parement extérieur reste en place. Dans le fichier de construction de la Merveille, la salle et le logis sont déjà placés dans deux scènes distinctes.

Les tables paraissaient claires et le lambris orangé. Les plateaux reçoivent une finition plus sombre et cirée, isolée de la croix et de la chaire. L’émail des trois familles de carreaux reste discret pour garder lisible le motif central. Le premier essai de vernis produisait de larges reflets qui masquaient les losanges. La couche finale est limitée à 0,055 avec une rugosité de 0,27.

Le [générateur du mobilier](../Historique/Cloitre/scripts/refectoire.py) plaçait deux tables au centre sans leurs bancs. Deux assises en chêne à semelles ont été ajoutées. Elles mesurent 4,58 m de long et 0,446 m de haut. Les pieds et les traverses reprennent la silhouette de la vue frontale. Les bancs sont davantage rentrés sous les tables que sur la photo pour préserver les deux allées. Les dimensions des supports sont estimées.

## Contrôles du module

- Les inventaires des copies révisées retrouvent le parement de 120 faces dans l’abbatiale et les bancs de 164 faces avant biseautage dans la Merveille. La copie assemblée contient les deux maillages. Son journal de correction recense 14 matériaux retouchés et deux appuis repris. Les quatre copies de matériaux réservées au mobilier s’ajoutent aux 14 matériaux existants.
- L’application sur l’église isolée conserve les matrices des 314 objets initiaux et ajoute un maillage de 216 sommets et 120 faces. Le contrôle Blender et un rendu rapproché du parement confirment l’absence d’arêtes libres et la bonne orientation des faces de dessous.
- Le test sur le mobilier généré en mémoire trouve zéro intersection entre les bancs et les tables, avec une tolérance de 1 mm. Les biseaux sont pris en compte.
- Le test du revers du logis projette 1 968 rayons vers le mur oriental depuis la caméra du réfectoire. Avant correction, 960 rayons rencontraient le logis en avant du vitrage. Après correction, aucun ne le rencontre. Les coupes ajoutent 26 faces au logis. Six sommets reculent. Une arête libre existante est divisée en trois segments sur le même tracé. La longueur cumulée des bords libres reste de 703,669 m et aucune face à UV plats n’est apparue sur cet objet. Une seconde vue frontale sur les éléments isolés confirme le dégagement des deux verrières.
- Les emprises des bancs s’étendent de 42,91 à 47,49 m sur X et de 2,846 à 4,154 m sur Y. Elles restent dans la réserve de [la carte de marche](../scripts/etage.py). Aucun des 188 190 points testés dans les deux rectangles englobants ne se trouve sur une surface praticable.
- Une seconde exécution sur chacune de ces scènes de test ne crée ni copie supplémentaire des matériaux ni doublon de géométrie. Les textures restent procédurales et ne demandent aucun fichier image supplémentaire.
