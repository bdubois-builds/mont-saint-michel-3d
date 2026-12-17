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

## Ajout du 15 décembre 2026 (soir) : notices non retenues revues

Les 145 notices de la commune Le Mont-Saint-Michel qui n'avaient pas été retenues ont été revues une à une. 107 images ont été ajoutées dans `images/` (le dossier compte maintenant 446 images POP). Elles sont ajoutées à la fin de `notices_complementaires.csv` (niveau `A2`, colonne `rooms` = partie du Mont) et indexées dans `manifest.csv` et dans le `manifest_partie.csv` de chaque partie. Elles couvrent la façade nord et les faces est et sud de l'abbaye, les vues d'ensemble du Mont sur ses quatre côtés, la forêt des pinacles, la tour centrale, les plans et élévations des remparts, le plan-relief, les tours (Roi, Arcade, Boucle, Gabriel), la porte du Roy, le Châtelet et l'escalier du Gouffre, le Grand Degré, ainsi que les façades et escaliers du village (logis Saint-Pierre, Vieux Logis, la Sirène, logis Tiphaine).

`notices_non_retenues_revues.csv` donne les 38 notices écartées et la raison : statues, sépultures, fragments, détails intérieurs, portraits, vues lointaines avec animaux ou personnages, photos d'art, textes de légende. On y trouve aussi APLLV000820, dont l'image POP est une fiche manuscrite, et APMDP051232, retenue mais non téléchargée à ce moment-là parce que POP avait renvoyé une erreur HTTP 403 deux fois (voir l'ajout de nuit ci-dessous).

## Ajout du 15 décembre 2026 (nuit) : APMDP051232 et notices sans image

- APMDP051232 (« Escalier d'accès : vue en contre-plongée », photo de Médéric Mieusement) a été retéléchargée après un nouvel essai. Le fichier `images/APMDP051232.jpg` mesure 543×750 ; c'est bien la photo de la notice. Elle est rangée dans `portes-chatelet-grand-degre/grand-degre` et le dossier `images/` compte maintenant 447 images POP.
- Les 15 notices complémentaires de niveau A restent sans image sur POP. Les notices APMDP003727 à APMDP003738, APMH00034817, APMH00021501 et APMH00068512 ont été relues le 15 décembre au soir : toutes sont marquées « notice non illustrée » et aucune ne donne de fichier image. Aucune copie n'a été trouvée dans le dépôt.

## Ajout du 17 décembre 2026 (2e passe, zones minces)

Trois notices écartées le 15 décembre sont reprises pour les zones minces du village : APMH0089023 (jardin du Logis Tiphaine, rangée dans `village/jardins`), APMH00324187 et APMH00324188 (épi de faîtage de la Maison de l’Artichaut, rangées dans `village/maisons-remarquables`). Images dans `images/`, mêmes conditions que les autres images POP. APMH000054817 (« Le menu rocher côté de la montée ») a été vérifiée et écartée : la photo montre Saint-Michel d’Aiguilhe (Le Puy), pas le Mont.
