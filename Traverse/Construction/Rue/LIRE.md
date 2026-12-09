# Le bourg comparé aux photos de rue

Ce dossier ajoute à la maquette des compléments construits après comparaison avec des photographies prises sur place : pans de bois, mobilier de rue, ouvrages de l’entrée, des remparts, des venelles et du versant ouest, cheminées et arbres vus de la baie. Il ne modifie pas `Traverse.blend` : un script reconstruit tout dans une copie.

![Photo, maquette v1.0 et maquette habillée, à trois positions du bas de la Grande Rue](../../Controle/Rue/Grande-Rue-photo-avant-apres.jpg)

## Reproduire

Depuis une copie de travail contenant `Traverse.blend` et ce dossier `Construction/Rue`, avec Blender 4.5.17 LTS :

```sh
R=Construction/Rue
blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P $R/rue.py -- $R/rue.json \
  $R/zones/entree/rue-entree.json $R/zones/haut/rue-haut.json $R/zones/remparts/rue-remparts.json \
  $R/zones/venelles/rue-venelles.json $R/zones/ouest/rue-ouest.json $R/zones/silhouette/rue-silhouette.json Traverse-rue.blend
```

La commande écrit `Traverse-rue.blend` (639 Mo, compressé) et un journal `*.journal.json` à côté de chaque configuration, qui indique pour chaque élément le mur ou l’objet sur lequel il s’est accroché. Chaque zone est indépendante : on peut n’en appliquer qu’une. Sans nom en `.blend`, rien n’est enregistré.

Pour revoir une comparaison, `vues.py` rend la maquette aux positions d’un fichier de vues (`vues_panoramax.json` ici, `vues-<zone>.json` dans chaque zone). La variable `MSM_RUE` construit en mémoire, avant les prises de vue, les configurations qu’elle énumère.

```sh
blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P $R/vues.py -- $R/vues_panoramax.json avant 1440 1080 64
MSM_RUE=$R/rue.json blender -b --disable-autoexec Traverse.blend --python-exit-code 1 -P $R/vues.py -- $R/vues_panoramax.json apres 1440 1080 64
```

Le préréglage suppose une carte NVIDIA compatible OptiX. La première image demande une à deux minutes, les suivantes dix à vingt secondes sur une RTX PRO 4500.

## Méthode de comparaison

Les 344 photographies géolocalisées trouvées sur [Panoramax](https://panoramax.fr/) dans l’emprise du Mont le 8 décembre 2026 ont été converties dans le repère du projet. La série la plus utile est une marche du 14 juillet 2024 par le contributeur *thosam*, de la baie au Grand Degré, en 203 vues de caméra d’action. Chaque position a été ramenée sur le parcours le plus proche de la maquette, à 5 m au plus pour les vues retenues. La caméra de rendu reprend le cap de la photo, une hauteur d’œil de 1,55 m et une projection équisolide de 17,7 mm, proche du grand-angle de la caméra d’origine. Sans cette projection, les étages sortent du cadre et la comparaison ne porte que sur les rez-de-chaussée.

La position d’une photo reste incertaine de plusieurs mètres. Les maisons ont donc été appariées par la suite des façades le long de la rue et par les enseignes que la maquette portait déjà. Un [relevé documentaire](releve/RELEVE.md) croise ces photos avec les textes disponibles et classe 14 façades par type et par confiance. Ces appariements sont des lectures de photos. Ils ne valent pas relevé sur place.

Les venelles et le versant ouest n’ont presque aucune photo Panoramax. Leur comparaison repose sur des pages de Wikimedia Commons consultées, citées dans le rapport de chaque zone.

## Ce que la comparaison montre

| Constat | Suite donnée |
|---|---|
| L’implantation et les volumes sont justes. La Poste, la maison de l’Artichaut, le rempart et ses niches se retrouvent aux mêmes endroits. Vues de la baie, les lignes de toits, les tours et les poivrières concordent, sans bâtiment manquant repéré. | Rien à reprendre. |
| Les maisons à pans de bois ou à essentage manquent. L’atelier d’origine n’attribuait le pan de bois qu’à six maisons du bourg. | 12 façades reprises sur 9 maisons. |
| La rue est nue en hauteur : peu d’enseignes en potence et de lanternes, aucune guirlande de fanions. | 10 enseignes, 13 lanternes, 18 guirlandes. |
| Peu d’objets devant les boutiques. | Porte-menus, pots, jardinières, présentoirs, tonneau, banc, table. |
| À l’entrée, la cour du Boulevard avait un bâtiment de pierre fermé à la place de la halle ouverte en charpente, des volets verts à la place d’une devanture rouge, et le pont-levis des garde-corps de métal noir. | Halle, devanture et galerie, tablier et garde-corps de bois. |
| Sur la Barbacane, un mur enduit beige remplaçait le parement de moellons à grandes baies cintrées. | Parement, baies et mur de clôture. |
| Les souches de cheminée mesuraient 30 cm de côté et 31 maisons sur 78 n’en avaient aucune. Le couvert d’arbres était plus maigre que sur les photos. | 135 souches, 82 arbres. |
| Les pavés sont sombres, bleutés et luisants. Ceux des photos sont clairs, mats et de petit module. | Non modifié : la chaussée mouillée est un choix de mise en scène des films. |

## Ce qui est construit, zone par zone

Les objets comptés sont ceux des collections ajoutées par la commande ci-dessus. Les planches sont dans [`Controle/Rue`](../../Controle/Rue/), les journaux dans `Controle/Rue/journaux`.

| Zone et configuration | Contenu | Objets, faces | Planche |
|---|---|---|---|
| Bas de la Grande Rue, `rue.json` | 5 pans de bois (042, 039 rouge, 039 gris-vert, 009, 077), 26 objets posés, 9 guirlandes | 40, 4 573 | [photo, avant, après](../../Controle/Rue/Grande-Rue-photo-avant-apres.jpg) |
| Entrée, `zones/entree` | halle ouverte de 5 travées, tablier de chêne et garde-corps à treillis du pont-levis, devanture rouge et galerie vitrée côté nord | 10, 2 416 | [planche](../../Controle/Rue/entree-photo-avant-apres.jpg) |
| Haut de la Grande Rue, `zones/haut` | 4 pans de bois et 3 essentages (011, 088, 089, 031, 013), auvent, main courante, 25 objets, 9 guirlandes | 48, 3 830 | [planche](../../Controle/Rue/haut-photo-avant-apres.jpg) |
| Remparts, `zones/remparts` | parement de la Barbacane à 4 verrières et 2 portes cintrées, mur de clôture, 2 lampadaires en crosse, garde-corps de la tour du Nord, goélands, valériane | 16, 2 581 | [planche](../../Controle/Rue/remparts-photo-avant-apres.jpg) |
| Venelles, `zones/venelles` | croix de granit du cimetière, mains courantes d’escalier, statue du parvis | 7, 1 554 | [avant, après](../../Controle/Rue/venelles-avant-apres.jpg) |
| Versant ouest, `zones/ouest` | 4 souches de cheminée du logis des Fanils, épi et girouette de la tour Gabriel, vantaux du passage | 3, 242 | [avant, après](../../Controle/Rue/ouest-avant-apres.jpg) |
| Silhouette, `zones/silhouette` | 135 souches de cheminée, 82 arbres en 4 massifs, pavillon de la tour du Roy | 84, 3 097 | [planche](../../Controle/Rue/silhouette-photo-avant-apres.jpg) |

Les 25 gabarits de mobilier, rangés dans une collection masquée et instanciés, totalisent 411 270 triangles. La scène passe de 4 865 à 5 098 objets. Elle comptait 23 millions de triangles uniques.

**Pans de bois.** `rue.py` retrouve chaque façade par lancer de rayons : nu du mur, étendue, sol et égout. Il pose devant le mur existant des étages en encorbellement, du plancher du premier jusqu’à l’égout : sablières, consoles, poteaux, appuis et linteaux, croix de Saint-André ou potelets en allège, écharpes aux travées d’angle, vitrages à petits bois et égout d’ardoise. Le type `essentage` remplace les bois apparents par un bardage de bardeaux. Le rez-de-chaussée de la maquette est conservé. Le dessin est une restitution : la trame des poteaux et la place des baies sont tirées au sort à partir d’une graine fixe, et le nombre d’étages suit la hauteur du mur de la maquette, souvent plus haute que les deux étages visibles en photo.

**Mobilier.** Les objets ont été générés avec Tripo 3D à partir d’invites textuelles, sans photo en entrée, puis allégés (`kit/convertir.mjs`). `kit/origines.json`, `kit/origines-bibliotheque.json` et les dossiers `kit` des zones donnent pour chacun l’invite, l’identifiant de tâche et l’empreinte du fichier. `kit/fiches.json` donne l’échelle, l’orientation et le point d’accroche. Chaque objet pèse de 10 000 à 25 000 triangles. Six objets de la bibliothèque ne sont pas encore posés et restent hors du dépôt.

**Ouvrages de zone.** Chaque zone a son module Python (`entree.py`, `haut.py`, `remparts.py`, `venelles.py`, `ouest.py`, `silhouette.py`) et son rapport `RAPPORT.md`, qui distingue ce qui est observé sur photo de ce qui est interprété.

## Objets de la maquette masqués

Trois remplacements masquent des objets d’origine dans la copie, sans rien supprimer : le bâtiment « La Terrasse » de la cour du Boulevard (6 objets) derrière la halle ; l’ancien platelage et les garde-corps de métal du pont-levis, ainsi que les volets verts de la façade nord, par modificateur Masque ; la statue dorée du parvis. Les journaux les énumèrent.

## Vérifications faites

- La commande de reproduction a été exécutée de bout en bout sur la maquette v1.0.0 avec les sept configurations. Elle sort sans erreur, le fichier produit a été rouvert et [vingt vues de contrôle](../../Controle/Rue/integration-controle.jpg) ont été rendues dans six zones à partir du fichier enregistré, puis trois vues de la silhouette après son ajout.
- Les 197 lignes des journaux ont été relues. Un banc dont le support était à plus de 5,5 m de l’axe a été écarté par le script puis déplacé. Une main courante des venelles, trop courte, n’est pas construite.
- Chaque zone a été rendue avant et après aux mêmes positions, avec une ou deux reprises.

## Limites

- La grille de marche n’a pas été recalculée. Les objets au sol sont posés à moins de 0,6 m des façades, le parement de la Barbacane avance de 24 cm et son mur de clôture de 45 cm sur le chemin, les arbres ajoutés ne sont pas des obstacles connus de la visite.
- Les encorbellements avancent de 28 à 55 cm sur la rue. Le dégagement au-dessus de 3 m n’a pas été contrôlé pour une caméra en vol. Le passage sous l’auvent de la maison 013 mesure 2,3 à 2,85 m.
- Les plans des deux films n’ont pas été recalculés avec ces compléments.
- Restent à traiter : la porte des Fanils, que la maquette fait passer dans un tunnel alors que c’est un corps de garde bas ; la coursive en bois de la cour de l’Avancée ; les maisons de la Licorne, du Chapeau Blanc et le logis Tiphaine, non localisés ; les étages de la Grande Rue entre s = 73 et 150 m, invisibles sur les photos ; les teintes d’ensemble vues de la baie ; les abords de l’abbaye.

## Sources et conditions

- **Photographies.** © les contributeurs de Panoramax, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr). Le [registre](../../References/rue/index.json) cite les 91 vues comparées, avec zone, auteur, date et adresse. Elles ont été consultées pour le dessin. Aucun pixel n’est reporté sur les maillages ni transmis au générateur d’objets. Les planches qui juxtaposent des photos de *thosam* et de *msm50170* aux rendus sont diffusées sous la même licence CC BY-SA 4.0. Les pages Wikimedia Commons et Wikipédia consultées sont citées dans les rapports des zones et dans le relevé, sans reproduction.
- **Objets générés.** Tripo 3D, modèle HD v3.5, le 8 décembre 2026. Les droits sur ces sorties dépendent de l’abonnement du compte : à confirmer avant une diffusion commerciale ou une sous-licence ouverte, comme pour la musique générée du projet.
- **Scripts.** GPL-3.0-or-later, comme les autres scripts Blender du projet. La géométrie produite suit les conditions des apports originaux du projet.
