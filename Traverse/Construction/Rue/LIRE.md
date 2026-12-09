# La Grande Rue comparée aux photos de rue

Ce dossier ajoute à la maquette un habillage de la Grande Rue construit après comparaison avec des photographies prises sur place. Il ne modifie pas `Traverse.blend` : un script reconstruit l’habillage dans une copie.

![Photo, maquette v1.0 et maquette habillée, à trois positions du bas de la Grande Rue](../../Controle/Rue/Grande-Rue-photo-avant-apres.jpg)

## Reproduire

Depuis une copie de travail contenant `Traverse.blend` et ce dossier `Construction/Rue`, avec Blender 4.5.17 LTS :

```sh
blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P Construction/Rue/rue.py -- Construction/Rue/rue.json Traverse-rue.blend
```

La commande écrit `Traverse-rue.blend` (610 Mo, compressé) et `Construction/Rue/rue.journal.json`, qui indique pour chaque élément le mur ou l’objet sur lequel il s’est accroché. Plusieurs configurations peuvent se suivre avant le nom du fichier de sortie. Sans nom en `.blend`, rien n’est enregistré.

Pour revoir une comparaison, `vues.py` rend la maquette aux positions de `vues_panoramax.json`. La variable `MSM_RUE` construit l’habillage en mémoire avant les prises de vue.

```sh
blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P Construction/Rue/vues.py -- Construction/Rue/vues_panoramax.json avant 1440 1080 64
MSM_RUE=Construction/Rue/rue.json blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P Construction/Rue/vues.py -- Construction/Rue/vues_panoramax.json apres 1440 1080 64
```

Le préréglage suppose une carte NVIDIA compatible OptiX. La première image demande une à deux minutes, les suivantes dix à vingt secondes sur une RTX PRO 4500.

## Méthode de comparaison

Les 344 photographies géolocalisées du Mont publiées sur [Panoramax](https://panoramax.fr/) au 8 décembre 2026 ont été converties dans le repère du projet. La série la plus utile est une marche du 14 juillet 2024 par le contributeur *thosam*, de la baie au Grand Degré, en 203 vues de caméra d’action. Chaque position a été ramenée sur le parcours le plus proche de la maquette, à 5 m au plus pour les vues retenues. La caméra de rendu reprend le cap de la photo, une hauteur d’œil de 1,55 m et une projection équisolide de 17,7 mm, proche du grand-angle de la caméra d’origine. Sans cette projection, les étages sortent du cadre et la comparaison ne porte que sur les rez-de-chaussée.

La position d’une photo reste incertaine de plusieurs mètres. Les maisons ont donc été appariées par la suite des façades le long de la rue et par les enseignes que la maquette portait déjà. Cet appariement est une lecture de photos. Il ne vaut pas relevé.

## Ce que la comparaison montre

| Constat sur le bas de la Grande Rue | Suite donnée |
|---|---|
| L’implantation est juste. La Poste, la maison de l’Artichaut, le rempart et ses niches se retrouvent aux mêmes endroits. La largeur entre façades de la maquette va de 4 à 5 m en bas à 2,1 à 2,9 m plus haut (`sonde.py`). Elle n’a pas été mesurée sur place. | Rien à reprendre. |
| Les maisons à pans de bois manquent. Les photos en montrent de part et d’autre, à bois gris, rouges ou verts et hourdis clair, souvent en encorbellement. L’atelier d’origine n’attribuait ce style qu’à six maisons du bourg. | Trois façades reprises, voir ci-dessous. |
| La rue est nue en hauteur. Les photos montrent des enseignes en potence, des lanternes sur console et des guirlandes de fanions tous les quelques mètres. | 6 enseignes, 5 lanternes, 9 guirlandes. |
| Peu d’objets devant les boutiques. | 3 porte-menus, 4 pots fleuris, 2 présentoirs à cartes. |
| Les pavés sont sombres, bleutés et luisants. Ceux des photos sont clairs, mats et de petit module. | Non modifié : la chaussée mouillée est un choix de mise en scène des films. Une variante sèche reste à proposer. |

## Ce qui est construit

**Pans de bois.** `rue.py` retrouve chaque façade par lancer de rayons depuis l’axe de la rue : nu du mur, étendue, sol et égout. Il pose devant le mur existant des étages en encorbellement, du plancher du premier jusqu’à l’égout : sablières, consoles, poteaux, appuis et linteaux, croix de Saint-André ou potelets en allège, écharpes aux travées d’angle, vitrages à petits bois et égout d’ardoise. Le rez-de-chaussée de la maquette est conservé. Les trois façades totalisent 6 600 triangles.

| Façade | Repère | Teintes relevées sur les photos |
|---|---|---|
| Maison 042, rive ouest, face à la placette | s = 54, à gauche | bois gris-brun, hourdis blanc |
| Maison 039, rive est | s = 62, à droite | bois rouge sombre, hourdis crème |
| Maison 077, au coude de la rue | s = 47, à droite | bois vert d’eau, hourdis jaune pâle |

Le dessin des pans de bois est une restitution. Le nombre d’étages vient de la hauteur du mur de la maquette, la trame des poteaux et la place des baies sont tirées au sort à partir d’une graine fixe. Ces façades évoquent le caractère de la rue sans reproduire chaque maison.

**Mobilier.** Six objets ont été générés avec Tripo 3D à partir d’invites textuelles, sans photo en entrée, puis allégés (`kit/convertir.mjs`). `kit/origines.json` donne pour chacun l’invite, l’identifiant de tâche, l’empreinte du fichier et sa fiche de pose. Chaque objet pèse de 12 000 à 24 000 triangles et il est instancié.

**Fanions.** Les guirlandes sont des maillages légers tendus entre les deux rives, avec une flèche de 35 à 60 cm.

L’ensemble forme la collection « Grande Rue • habillage d’après photos » : 32 objets, soit 3 façades, 20 instances de mobilier et 9 guirlandes. Les six gabarits de mobilier, rangés dans une collection masquée, totalisent 113 932 triangles. La scène d’origine compte 23 millions de triangles uniques.

## Vérifications faites

- La commande de reproduction a été exécutée de bout en bout sur la maquette v1.0.0. Le fichier produit a été rouvert et six vues ont été rendues à partir de lui.
- Chaque élément du journal a été relu. Un présentoir d’abord posé à l’intérieur de l’auberge, le rayon étant passé par la porte ouverte, a été déplacé ; le script écarte désormais tout objet dont le support est à plus de 5,5 m de l’axe. Un cadre posé à hauteur d’œil glisse le long de la rue tant que le rayon touche un vitrage.
- Quatre vues de contrôle sans photo correspondante complètent la planche : [avant et après](../../Controle/Rue/Grande-Rue-avant-apres.jpg).

## Limites

- La grille de marche n’a pas été recalculée. Les objets au sol sont posés à moins de 0,6 m des façades. Le visiteur peut encore les traverser.
- Les encorbellements avancent de 28 à 55 cm sur la rue. Le dégagement au-dessus de 3 m n’a pas été contrôlé pour une caméra en vol.
- Les plans des deux films n’ont pas été recalculés avec l’habillage.
- Seul le tronçon s = 45 à 100 m est traité ici, s étant l’abscisse le long de l’axe depuis la porte du Roy (`axe_grande_rue.json`).

## Sources et conditions

- **Photographies.** © les contributeurs de Panoramax, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr). Le [registre](../../References/rue/index.json) cite les 26 vues comparées, avec auteur, date et adresse. Elles ont été consultées pour le dessin. Aucun pixel n’est reporté sur les maillages ni transmis au générateur d’objets. La planche de comparaison reproduit trois photos de *thosam* recadrées et juxtaposées aux rendus : elle est diffusée sous la même licence CC BY-SA 4.0.
- **Objets générés.** Tripo 3D, modèle HD v3.5, le 8 décembre 2026. Les droits sur ces sorties dépendent de l’abonnement du compte : à confirmer avant une diffusion commerciale ou une sous-licence ouverte, comme pour la musique générée du projet.
- **Scripts.** GPL-3.0-or-later, comme les autres scripts Blender du projet. La géométrie produite suit les conditions des apports originaux du projet.
