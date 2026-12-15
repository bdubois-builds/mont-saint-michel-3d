# La Traversée du Mont-Saint-Michel

## Marcher dans Blender


Sur le Mac, double-cliquez sur [Visiter.command](Visiter.command) dans le Finder. La visite commence face au portail occidental ouvert. Vous pouvez marcher immédiatement. Le projet fonctionne hors ligne. Aucune connexion au serveur n’est nécessaire.

| Commande | Action |
|---|---|
| Souris | Regarder autour de soi |
| ZQSD, WASD, flèches | Marcher librement |
| Maj | Accélérer |
| Molette | Ajuster le champ de vision |
| M | Agrandir le plan de l’étage |
| J ou K | Suivre le tracé doré vers la crypte ou revenir vers la baie |
| Espace ou touche de déplacement | Reprendre la main |
| Tab, flèches, Entrée | Choisir une autre destination |
| R | Afficher les matériaux et la lumière dans Cycles à l’arrêt |
| H | Afficher ou masquer l’interface |
| Échap | Fermer un panneau ou terminer la promenade |

**Promenade complète.** Appuyez sur **B** pour commencer sur la passerelle, puis sur **J** pour remonter à travers le village et l’abbaye. L’itinéraire fait environ 1 km dans chaque sens, soit près de douze minutes de marche à 1,42 m/s. En mode libre, le plan signale le chemin en doré. Pour repartir en mode guidé, approchez-vous du tracé. Le guidage respecte les mêmes obstacles que la promenade libre.

**Les deux accès.** Après le Grand Degré, depuis la terrasse du Saut-Gaultier, passez par la salle des Maquettes pour rejoindre le parvis. Vous pouvez aussi franchir le portail latéral sud de l’église. Depuis le bas-côté nord, descendez les marches pour gagner le cloître. Le passage au réfectoire mène à un escalier qui dessert la salle des Hôtes et la crypte.

**Accès directs.** Les 27 destinations de Tab sont des points de départ. Parmi eux, **N** place le visiteur face au portail occidental, **X** dans la nef, **C** au chœur, **0** dans le cloître, **U** au réfectoire, **I** dans la salle des Hôtes et **E** dans la crypte. On peut parcourir le trajet complet sans utiliser ces raccourcis.

**Affichage.** La marche utilise le mode Solid de Blender pour alléger le calcul. Les textures procédurales, les ombres et le volume lumineux apparaissent dans les rendus. Pour observer un endroit avec Cycles, appuyez sur **R** et laissez l’image se préciser. Un mouvement au clavier réactive Solid. Le rendu local d’une scène aussi détaillée peut être lent. Les anciens panoramas de visite ne servent pas de témoins pour la revue des textures. Voir les comparaisons à caméra fixe dans [Passages.html](Passages.html).

## Modifier la maquette ou la caméra

Le [fichier Blender 4.5 LTS](Traverse-Passages.blend) réunit le bourg, la baie et les intérieurs dans une seule scène. Il contient ses textures, ses matériaux et le mouvement de caméra. Pour marcher, gardez le sous-dossier `scripts` à côté du fichier. Si le lanceur n’est pas disponible, ouvrez le fichier directement dans Blender, choisissez le texte intégré `Marcher.py` dans l’éditeur de texte, puis **Alt + P**. Sur une première installation, terminez d’abord la configuration de Blender.

La chronologie comporte 1 721 images à 20 images par seconde. Au début, le visiteur fait face à la baie. Il se retourne vers l’église, franchit le portail, suit la nef, découvre le sanctuaire, puis revient vers la baie. La position, la direction, la focale et l’exposition sont animées. **F12** recalcule l’image courante. Les caméras des salles basses commencent par `F01` à `F09`. Le groupe « Regards • portes, escaliers et passages » conserve les autres cadrages de la galerie.

Pour des modifications, enregistrez une copie de travail. Après un changement de seuil, de mobilier ou de sol, vérifiez les grilles de marche et adaptez-les au besoin. [Construction et contrôles reproductibles](README.md)

## Étendue

Les six intérieurs du village sont des créations. Plusieurs salles basses et les tribunes de l’église restent inaccessibles. Les passages sont ouverts pour la visite virtuelle. Le tracé dans ce dossier décrit le modèle et ne sert pas de guide d’accès au monument réel.

[Sources et choix de restitution](Credits-modele.md) · [Assemblage et vérifications](README.md)
