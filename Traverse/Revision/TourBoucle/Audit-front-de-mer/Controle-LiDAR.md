# Front de mer · contrôle de la maquette V39 sur le LiDAR HD

[Planche des sept tours](Controle-LiDAR-tours.png) · [Résultats](lidar) · [Reprise de la tour Boucle](../README.md)

![Altitudes LiDAR, enveloppe de la maquette et échos des parements, tour par tour](Controle-LiDAR-tours.png)

Ce contrôle a précédé toute reprise des tours autres que la tour Boucle. Il porte sur la maquette V39, telle qu'elle est sur `main`, de la tour du Roy à la tour du Nord. Source : © IGN, LiDAR HD, dalle `LHD_FXX_0367_6847`, vol du 4 mars 2026, Licence Ouverte 2.0, soit 1,1 million de points sur l'emprise du front.

## Ce que le contrôle montre

1. **Toute l'enceinte de la maquette passe 0,5 à 1,6 m au large de l'enceinte réelle.** Le décalage a le même signe sur les murs tournés vers le sud, vers l'est et vers le nord. Ce n'est donc pas un défaut de calage de la maquette mais un contour trop large partout.
2. **La tour Basse est trop haute de 4,2 m.** Sa plate-forme est à 12,6 m au LiDAR et à 16,8 m dans la maquette.
3. **L'intérieur de la tour de la Liberté est trop haut de 3,2 m.** Le sol relevé au centre de la tour est à 12,9 m, contre 16,2 m. Sa couronne est juste.
4. **Les niveaux des autres tours sont justes** à quelques centimètres près : tour du Roy, tour Cholet, tour du Nord.

## Par ouvrage

Le décalage du parement est la distance, en plan, entre les échos tombés sur le bas d'un mur côté grève et l'enveloppe de la maquette à la même altitude. Il est négatif quand la maquette est trop au large.

| Ouvrage | Décalage du parement (médiane) | Échos | Niveaux, LiDAR puis maquette |
|---|---:|---:|---|
| Tour du Roy | −0,89 m | 306 | Plate-forme 17,20 m et 17,19 m |
| Courtine Roy – Arcade | −0,76 m | 401 | Têtes de mur à 0,11 m près |
| Tour de l'Arcade | −1,65 m | 137 | Sommet du toit 24,1 m et 23,6 m |
| Courtine Arcade – Liberté | −0,81 m | 1 121 | |
| Tour de la Liberté | −0,57 m, dispersé | 1 351 | Sol intérieur 12,9 m et 16,2 m. Couronne 18,9 m et 19,1 m |
| Courtine Liberté – Basse | −1,36 m | 679 | |
| Tour Basse | −0,54 m sur le rayon | par secteurs de 10° | Plate-forme 12,6 m et 16,8 m |
| Courtine Basse – Cholet | −1,50 m | 355 | |
| Tour Cholet | −1,50 m | 238 | Plate-forme 18,09 m et 18,11 m |
| Tour Boucle | −1,49 m | 777 | Reprise en V40 : voir le relevé détaillé |
| Courtine Boucle – Nord | non mesuré | | Le mur repose sur le rocher |
| Tour du Nord | −1,5 m sur le rayon, indicatif | 209 | Plate-forme 35,53 m et 35,59 m |

## Méthode

- `front_maquette.py` échantillonne les triangles de 657 objets de la maquette le long du front et garde, par cellule de 0,1 m, l'altitude la plus haute. Le relief, la mer et la végétation sont écartés.
- `front_enveloppe.py` retient les échos situés entre 3 et 7,5 m au-dessus de la grève, sous la tête du mur. Pour chacun, il mesure la distance signée à l'enveloppe de la maquette à la même altitude.
- `front_niveaux.py` compare les niveaux sur le disque intérieur de chaque tour et mesure le rayon de la tour Basse secteur par secteur.
- `front_tours.py` ajuste des cercles. Ses résultats ne valent que pour la tour Basse et la tour du Nord. Pour l'Arcade, la Liberté et Cholet, l'arc ajusté mêle la tour et la courtine : ces lignes de `tours_v39.json` sont à écarter.
- `front_carte.py` dessine la planche.

L'extrait LiDAR pèse 26 Mo et n'est pas versé. Il se relit en quinze secondes avec `../../lidar/extraire.py 10 175 -150 112 front.npy`.

## Limites

- **Précision.** Compter 0,3 m sur le décalage. L'enveloppe de la maquette comprend la saillie de ses corbeaux, de 0,25 à 0,5 m. Sur la tour Boucle, le contrôle donne −1,49 m, et le relevé détaillé face par face donne de −0,64 à −1,97 m.
- **Tour Basse.** La mesure automatique donne −2,30 m parce que la plate-forme basse entre dans la bande d'altitude. Le chiffre retenu vient du rayon mesuré secteur par secteur : 8,56 m au LiDAR, 9,10 m dans la maquette.
- **Tour du Nord et courtine Boucle – Nord.** Les échos du rocher se mêlent à ceux du mur. Le rayon de la tour vient d'un cercle ajusté à 29,5 m d'altitude : 7,0 m au LiDAR, 8,5 m dans la maquette.
- **Tour de la Liberté.** Des maisons adossées entrent dans la mesure du parement. La planche montre un décalage de 0,5 à 1 m sur le cercle extérieur.
- **Ce qui n'est pas contrôlé.** Les toits et les étages des maisons posées sur les remparts, le détail des parapets, les mâchicoulis. L'audit sur photographies reste la référence pour ces points.

## Ordre de reprise proposé

1. Redessiner le contour de l'enceinte sur le LiDAR, d'un seul geste, plutôt que tour par tour.
2. Abaisser la tour Basse de 4,2 m et refaire son parapet.
3. Abaisser le sol intérieur de la tour de la Liberté de 3,2 m.
4. Reprendre ensuite les formes relevées sur photographies : toit et souches de la tour de l'Arcade, plate-forme de la tour du Nord.
