# Du Châtelet à la Merveille · Mont-Saint-Michel V45

[Lire le carnet de huit pages](Mont-V45.pdf) · [Depuis la barbacane](Images/Matiere-Parvis.jpg) · [Chemin de ronde](Images/Matiere-Ronde.jpg) · [Appareil de pierre](Images/Matiere-Assises.jpg) · [Vue oblique](Images/Matiere-Liaison.jpg) · [Degré en fond de cour](Images/Matiere-Degre.jpg)

La V45 reprend la scène [V44 de la PR 45](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/45), avec la barbacane, les deux tourelles du Châtelet, la tour Boucle et les autres travaux antérieurs. La branche ajoute uniquement `Films/Archives/V45` à la branche principale. La bibliothèque de tournage reste en V19.

## Consulter les documents

Télécharger [l’atelier ZIP](Mont-V45-Atelier.zip), le décompresser et ouvrir les pages localement dans un navigateur. Les scripts JavaScript et les mesures sont intégrés. La consultation des trois pages fonctionne hors ligne.

- [Comparer.html](Comparer.html) présente six cadrages identiques avant et après, avec un curseur pour passer d’une version à l’autre. La palette neutre sert à comparer les volumes. Les cinq images Matiere utilisent les matériaux du master avec une lumière d’étude dans une scène séparée.
- [Coupes.html](Coupes.html) propose 800 coupes d’ouest en est, par pas de 2,5 cm, entre Y = 14 et 33,975 m. La coupe suit la première surface vue du ciel. Les lignes de vol 21 et 22 sont filtrables séparément.
- [Releve.html](Releve.html) permet d’examiner les deux groupes de points à la cote 54,4 m IGN69 dans la cour basse. Leur fonction reste inconnue. Aucune construction ajoutée à cet endroit. Les échos sont environ 2,6 m au-dessus des pavés.
- [Etude-Socle.blend](Etude-Socle.blend) est une maquette locale de contrôle. Le bleu marque le profil proposé. Dans la liste des collections, activer une seule variante à la fois pour la vue et le rendu. A montre le socle V45, B le cône libre et C le profil adapté à l’escalier. Les surfaces environnantes sont simplifiées et coupées en périphérie. Les abords servent de repères.

## Sauvegarder la scène Blender sur SSD

Depuis le dossier V45 de l’atelier décompressé, exécuter avec Python 3.9 ou plus récent sur un disque disposant de 2 Go libres.

```sh
python3 telecharger.py
python3 telecharger.py --verifier
```

Ouvrir **Logis/Scenes/Mont-V45.blend** avec Blender 4.5 LTS. Conserver **Tournage/Traverse-Tournage.blend** sous le même répertoire parent que **Logis**. Le ZIP fournit le script et l’index. Le master et sa bibliothèque sont récupérés séparément. Le programme lit les blocs présents localement puis GitHub, contrôle les empreintes et refuse de remplacer un fichier différent. Conserver les deux dossiers créés pour un usage hors ligne. Un dépôt devenu privé peut exiger de récupérer les dossiers V45 et V19 depuis un clone authentifié.

- Master V45, 43 blocs, SHA-256 `b93493222087d3b2bb97d490c65b6cf366578c40d9476a6173585926ed339470`.
- Source V44, commit `69a5ea84657b53dd710c61a3c7a224c21e9a83ba`, SHA-256 `1ecdd11955e756923217201797e38c93c4361d32fb48c52f090eb2b9de0b8593`.

## Géométrie

Les treize nouveaux objets sont groupés dans **V45 • Du Châtelet à la Merveille**. La reprise concerne le parement à cinq ouvertures, le contrefort unique et ses retraits, les assises, les embrasures et les grilles, les cordons, les merlons, le chaperon, le chemin de ronde, les dalles, le degré et la liaison nord. Le relevé détermine les niveaux et le profil du mur. Le nombre des marches intérieures, les joints et les petits détails de taille sont interprétés. L’intérieur du logis reste hors de cette restitution extérieure.

Trois masques V45 enlèvent les anciennes formes du logis, les fragments du relevé et les sept couvertines remplacées. Le raccord V44 numéro 10 est masqué à la fois dans la vue et au rendu. Pour retrouver la V44 complète, rouvrir la sauvegarde V44. Désactiver uniquement la collection V45 laisserait les masques actifs.

Les photographies Commons 017, 020, 022, 028 et 044 et les figures 78 et 79 de Corroyer sont conservées avec les [crédits et liens](Droits/Tourelles.md). Les plans de 1877 servent à comprendre le voisinage. Les hauteurs actuelles proviennent du nuage © IGN, LiDAR HD, vol du 4 mars 2026, édition du 20 novembre 2026, dalle 0367-6847, Licence Ouverte 2.0. [Notice IGN](Droits/IGN.md). Origine locale en Lambert-93, E = 367 760 + X et N = 6 846 810 + Y. Altitudes en mètres IGN69.

## Écarts après réouverture du master

| Zone et mesure | Retours | Médiane absolue V44 | Médiane absolue V45 |
|---|---:|---:|---:|
| Six cellules L42, hauteur | 40 | 14,13 m | 4,0 cm |
| Fond de cour central, hauteur | 77 | 14,14 m | 3,4 cm |
| Chemin de ronde, hauteur | 34 | 3,99 m | 2,9 cm |
| Couronnement incliné, hauteur | 181 | 2,92 m | 4,4 cm |
| Façade, première surface le long de la normale | 294 | 57,1 cm | 6,8 cm |
| Emprise, distance au triangle le plus proche | 1 472 | 22,5 cm | 4,1 cm |
| Cadre élargi, distance au triangle le plus proche | 2 723 | 14,9 cm | 5,4 cm |

Les zones se recoupent. Les échos ont servi à la fois au calage et à la vérification. Les six cellules de l’inventaire L42 contiennent 40 premiers retours de classe 6 sans le filtre initial de stabilité, dont 34 sur la bande 21 et 6 sur la bande 22. La ligne d’inventaire historique ne comptait que 37 points filtrés. La distance 3D ne garantit pas l’identité de la surface la plus proche. Elle peut sous-estimer l’écart lorsque plusieurs surfaces se côtoient. Sur l’emprise, la médiane verticale globale reste à 93,7 cm car les premiers retours comprennent des points sur les parois.

Le 90e centile du décalage en façade sur la normale passe de 139,2 à 62,6 cm. Sur la seule bande 22 il augmente de 71,5 à 75,2 cm, surtout au pied de la tour. Parmi les 42 écarts dépassant 55 cm, 27 se situent vers ce socle, au nord du contrefort, sous 59,50 m. Ce diagnostic a motivé l’étude distincte. La V45 garde la tour en place. Le relevé brut reste visible sur les bâtiments voisins à l’ouest du degré.

### Raccords et circulations

- 6 695 objets dans le master, 162 extraits après correction, 146 strictement identiques dans le secteur, trois repris par masque et un ancien raccord retiré de la vue. Aucun triangle identique dans les ajouts au pas de 0,1 mm. Chaque nouvel objet touche au moins un voisin.
- 40 014 traversées de façade à pas de 5 cm. Le nouveau mur est présent sur chaque traversée. Les 334 rencontres avec l’ancien objet concernent toutes l’îlot de 360 sommets du pied de tour conservé. Ce test porte sur le raccord étudié.
- 17 837 positions contrôlées sur les surfaces reprises, dont 40 à l’aplomb du débord de toiture. Les hauteurs restent dans les plages prescrites. Les 20 925 mesures au seuil et les 2 177 sondes du chemin public gardent les cotes de la V44. Hauteur libre minimale du parcours public de 2,93 m.
- Les 2 304 positions de la caméra active sont conservées. La distance minimale aux ajouts est de 75,87 m pour cette trajectoire et de 23,10 m pour les 2 880 positions de la V26. Les vues de détail ont été rendues avec des caméras d’étude.

### Hypothèse de socle

Dans la maquette isolée, la variante C dégage les 11 020 positions testées sur les dix-neuf marches de la volée basse de la V43. La version conique libre en recouvre 486. Pour 144 points du pied, la distance médiane à la surface du socle seul passe de 50,3 à 6,6 cm. Ces surfaces d’essai sont limitées au talus et à sa jonction avec le mur. Vérifier le revers, le fût, la joue de l’escalier et les assises visibles avant leur intégration. Le test mesure l’intersection des colonnes verticales à partir de 2 cm au-dessus des marches. Les échantillons de la volée datent de la V43 et ceux de la proximité du seuil de la V44.

Données détaillées dans [Mesures](Mesures), en particulier [résidus](Mesures/residus.csv), [normales](Mesures/normales.csv), [passages](Mesures/passage.csv), [contrôles](Mesures/controle.json), [traversées](Mesures/traversees.json) et [socle](Mesures/socle.json).

## Reproduire les contrôles

Depuis une copie de travail de l’atelier, récupérer la V44 dans le même répertoire courant avec son [script V44](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/69a5ea84657b53dd710c61a3c7a224c21e9a83ba/Films/Archives/V44/telecharger.py) conservé dans un sous-répertoire séparé. Utiliser Python 3.11 avec bpy 4.5.17, NumPy 1.26, SciPy, Shapely 2.1, Matplotlib, Pillow et ReportLab. Le PDF utilise Open Sans et Liberation Serif sous `/usr/share/fonts/truetype` ou sous le dossier indiqué par `POLICES`. Node.js sert à tester les vues interactives.

```sh
python3 Atelier/extraire.py Tours/Scenes/Mont-V44.blend avant
python3 Atelier/integrer.py Logis/Scenes/Mont-V45.blend
python3 Atelier/mesurer.py
python3 Atelier/verifier.py
python3 Atelier/traversees.py
python3 Atelier/profils.py
python3 Atelier/coupes.py
python3 Atelier/figures.py
python3 Atelier/socle.py
python3 Atelier/relief.py 1080 5 Cour Est Aplomb Ronde Bandeau Ensemble
python3 Atelier/matieres.py Logis/Scenes/Mont-V45.blend 1450 10 Parvis Ronde Assises Degre Liaison
python3 Atelier/carnet.py
node Atelier/tests/comparer-test.js
node Atelier/tests/coupes-test.js
node Atelier/tests/releve-test.js
```

Pour reconstruire la V45 depuis la V44 dans un dossier distinct, créer le répertoire vide `Logis/Scenes` et lancer `python3 Atelier/integrer.py Tours/Scenes/Mont-V44.blend Logis/Scenes/Mont-V45.blend` avant la relecture. Le script contrôle la source, refuse une destination existante et actualise les empreintes locales. La reconstruction ne garantit pas une sérialisation binaire identique à l’archive publiée. Pour régénérer les deux extraits IGN, fournir la dalle d’origine à `Atelier/nuage.py` et `Atelier/cour.py` avec laspy et lazrs.

Voir [les conditions du projet](DROITS.md) et [les licences et crédits des sources](Droits).

