# Base Mémoire (POP)

Notices et images de la base Mémoire de POP (Ministère de la Culture), recherche du 15 décembre 2026.

- `notices_selectionnees.csv` : les 64 notices retenues (logis abbatiaux, tribunes, cellier, Notre-Dame-sous-Terre, chapelle Saint-Étienne, chevet, dessins de Corroyer, Petitgrand et Gout).
- `records.csv` : les mêmes notices, avec le fichier image (`images/<REF>.jpg`) quand il a été téléchargé.
- `notices_complementaires.csv` : 293 autres notices tirées des exports, utiles pour reconstituer les salles et les pinacles (chevet, pinacles et arcs-boutants, cryptes de l'Aquilon et des Gros-Piliers, Notre-Dame-sous-Terre et Saint-Étienne, Merveille, logis, escaliers, plans, coupes et dessins). Colonne `rooms` : thème ; colonne `tier` : A = utile pour la reconstruction, B = photographie d'art (Kenna). Colonne `local_file` : l'image téléchargée (`images/<REF>.jpg`), pour 276 notices (270 de niveau A et 6 de niveau B).
- `all_exports.csv` : les 612 notices exportées.
- `images/` : 339 images téléchargées (22 + 41 + 276), plus les planches `contact_pop.jpg` (les 22 premières), `contact_pop_complement.jpg` (les 41 suivantes) et `contact_pop_complementaires_1.jpg` à `contact_pop_complementaires_6.jpg` (les 276 notices complémentaires). Elles couvrent les logis abbatiaux, les tribunes, le cellier, la crypte carolingienne et Saint-Étienne, les cryptes de l'Aquilon et des Gros-Piliers, la Merveille, le chevet, les pinacles, les escaliers et les coupes et plans de Corroyer, Petitgrand et Gout.
- Notices complémentaires sans image : 15 notices de niveau A n'ont pas d'image sur POP (la notice est marquée « notice non illustrée ») : APMDP003727 à APMDP003738 (reproductions des plans, coupes et dessins de Corroyer), APMH00034817, APMH00021501 et APMH00068512. Deux photographies d'art de niveau B ont été écartées parce qu'elles montrent surtout des silhouettes ou une vue déformée : AP2322T000163 et AP2322T000166. Les 6 autres photographies de Kenna (niveau B) sont gardées parce qu'elles montrent clairement la crypte des Gros-Piliers, les pinacles et les arcs-boutants.
- `exports/` : les exports xlsx des recherches.

Une seule notice retenue n'a pas d'image : AP76N00341 (Projets de restauration : plans et coupes des bâtiments). Le fichier image que POP diffuse pour cette notice est une page d'erreur du ministère, pas une image ; il n'a donc pas été gardé.

Ces images sont © Ministère de la Culture (France), Médiathèque du patrimoine et de la photographie, diffusion GrandPalaisRmn Photo. Elles sont publiées ici dans le cadre du projet open source mené avec le ministère, qui a donné son accord pour les mettre en ligne. Le crédit reste celui du ministère.
