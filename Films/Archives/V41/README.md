# Mont-Saint-Michel · Recalage LiDAR V41

[**Tour Boucle, Claude et V41**](Boucle-PR40.pdf) · [**Carnet de contrôle, 8 pages**](Mont-V41.pdf) · [**Atelier avec les 16 vues**](Mont-V41-Atelier.zip) · [**Restaurer le master**](telecharger.py) · [Mesures par point](Mesures/residus.csv)

Décompresser l’atelier et ouvrir `Comparer.html` dans un navigateur. Les deux premières entrées superposent la tour de Claude et la V41. Les sept suivantes comparent la V40 des murets avec la V41. Les vues Cycles utilisent les maillages relus, une lumière fixe et des matériaux de contrôle. Les limites des extraits coupent le décor alentour. Cette étude ne modifie aucun film.

![Tour Boucle après recalage, vue de contrôle](Images/Boucle-apres.jpg)

## Ouvrir la maquette

Depuis le dossier décompressé, avec Python 3.9 ou plus récent et 1,3 Go libres sur le SSD, exécuter `python3 telecharger.py`. Le premier téléchargement requiert un accès au dépôt. Le script peut aussi lire les blocs des archives locales V41 et V19. Chaque bloc et chaque fichier assemblé sont vérifiés en SHA-256. Le script préserve tout fichier existant différent. Utiliser `python3 telecharger.py --verifier` pour contrôler sans installer.

Ouvrir **Calage/Scenes/Mont-V41.blend** dans Blender 4.5 LTS en gardant **Tournage/Traverse-Tournage.blend** à son emplacement relatif. Les 42 blocs V41 contiennent le master de 350 000 038 octets. La bibliothèque V19 est réutilisée. Le ZIP contient le dossier de travail et le script de restauration. Les gros fichiers Blender sont séparés du ZIP.

Deux collections V41 regroupent les ajouts. La caméra active du jardin reste celle de la V40. Pour suivre le nouveau parcours, choisir la caméra **V41 • Remparts • Liberté, Basse, Boucle, Nord** puis les images 1 à 2496 à 24 i/s. Les données de l’ancienne caméra sont conservées. Pour revenir à la géométrie complète initiale, ouvrir la V40. Masquer seulement les ajouts laisserait les réserves de maçonnerie actives.

## Principales mesures

Les chiffres donnent la médiane des valeurs absolues des écarts verticaux sur des échos communs aux deux modèles. Les données de calage servent aussi à ce contrôle. Elles ne constituent pas une validation topographique indépendante.

| Secteur | Échos | V40 | V41 | 90e centile V41 |
|---|---:|---:|---:|---:|
| Tour Boucle, parapet | 1 722 | 2,014 m | 0,087 m | 0,231 m |
| Tour Boucle, guérite | 270 | 1,053 m | 0,120 m | 2,069 m |
| Tour Boucle, toit du logis | 2 755 | 0,173 m | 0,095 m | 0,379 m |
| Tour Basse, L01 | 2 437 | 4,182 m | 0,015 m | 0,920 m |
| Nouvelle Terrasse, L02 | 726 | 6,698 m | 0,035 m | 0,339 m |
| Maison 035, L03 | 199 | 11,743 m | 0,071 m | 0,706 m |
| Verger, L06 | 355 | 5,258 m | 0,084 m | 0,206 m |
| Liberté, fond de cour | 142 | 1,670 m | 0,012 m | 0,032 m |

La [PR 40](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/40) de Claude et la [PR 41](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/41) des murets ont toutes deux employé le numéro V40. Ici, **V40** désigne le master des murets du [commit 34a75a5](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/34a75a539be84362219a1e4ee42e56c34092376a/Films/Archives/V40), avec le jardin sud. Les 126 objets des raccords sont conservés. Le script [de la tour Boucle](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/02c97185b3c3084170800ef0ae1a63acef591a88/Traverse/Construction) a servi à intégrer le bastion dans cette scène sans cumuler les deux anciens états.

**Boucle.** Sur la restitution de Claude seule, le parapet dépassait les retours de 7 cm en médiane signée. Le niveau de construction passe de 18,00 à 17,93 m. Le faîte du logis reste à 28,30 m et les souches gardent leurs hauteurs absolues. La médiane signée du parapet devient pratiquement nulle. Il reste des écarts de forme, surtout aux arêtes de la guérite. Le contrôle initial de la PR 40 est dans `Mesures/controle.json` avec le signe laser moins maquette. Les nouvelles mesures utilisent maquette moins laser. La coupe à 11,137 m rencontre les deux courtines. Dans `jonctions.json` les distances repèrent les intersections depuis les extrémités, sans vide à franchir. Le masque du pavage descend au pied du mur. Dix faces du soubassement et de l’ancienne guérite sont également masquées. Les 471 appuis du trajet sont présents, avec un dégagement minimum échantillonné de 50 cm sur 1 881 positions.

**Basse et Liberté.** La plateforme basse a été séparée de la circulation haute. Les six créneaux et leurs grilles sont interprétés d’après les vues 070 et 071 et le relevé. La crête est contrôlée en 1 740 positions, la caméra en 283 positions. À la Liberté, les échos du fond sont de classe 1 et ont été traités à part. Les 284 points de coursive gardent leur niveau antérieur.

**Bourg.** Des versants, des appuis et un palier comblent les lacunes au-dessus du terrain. Les contacts avec les toitures voisines, le talus, les fondations enterrées et le niveau illustratif de pleine mer sont consignés dans `appuis.json`. Il n’y a pas d’intersection détectée avec les vitrages, les pavés ou les marches dans ces extraits. Les rives, les éléments porteurs et le calepinage restent à confirmer. Au verger, l’ajustement des pentes utilise 1 429 retours de l’emprise élargie. Les façades et les percements sont hypothétiques et séparés du toit. Une vue du pignon et du côté de la sente serait utile avant validation.

## Portée et suite

Le [diagnostic de la PR 39](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/cf8b1cc9bc1b6cecbd4eb49bde74cbbb3345a705/Films/Archives/Controle-Mont) classait les groupes par concordance des bandes et par surface multipliée par l’amplitude. `ecarts.csv` et `cellules.csv` en reprennent le classement initial. `residus.csv` inclut les premiers échos de classe 6 des cellules de six groupes, y compris les bords exclus du filtre de stabilité initial. Boucle utilise les échos de la PR 40 classés par ouvrage rencontré, avec une sélection spécifique du chemin de ronde. Les effectifs varient selon le protocole. Les contrôles portent sur les triangles des secteurs extraits, hors végétation principale. Les images et les contrôles de collision locaux ne garantissent pas la continuité sur la totalité du Mont.

À reprendre en priorité, les profils L08 et L14 au nord-est de la Merveille, où les erreurs médianes restent de 8,27 m et 5,37 m. Plusieurs rayons tombent sur un chemin sous la structure haute. Une coupe et des photos obliques doivent précéder toute intervention sur les marches. Vérifier également l’aplomb des rives de la guérite, les petits groupes L10 et L11 au-dessus des voies, puis les Fanils et l’estran. Aucun décalage global du Mont ni changement de niveau de la baie.

## Reproduire les contrôles

Python 3.11 avec bpy 4.5.17, NumPy 1.26.4, SciPy 1.17.1 et Shapely 2.1.2. ReportLab et les polices DejaVu permettent de reconstruire le carnet. Lancer depuis la racine d’une copie de l’atelier. Installer la V40 de la PR 41 dans la même arborescence pour la comparaison.

```sh
python3 Atelier/extraire.py Murs/Scenes/Mont-V40.blend avant
python3 Atelier/integrer.py Calage/Scenes/Mont-V41.blend
python3 Atelier/mesurer.py
python3 Atelier/ecarts_locaux.py
python3 Atelier/raccords.py
python3 Atelier/appuis.py
python3 Atelier/controle_liberte.py avant.npz apres.npz lidar.npz
python3 Atelier/trajet_boucle.py --verifier-extrait apres.npz --sortie Mesures/trajet_V41.csv
python3 Atelier/relief.py 1000 7 Basse Retour Liberte Toits Verger
python3 Atelier/relief.py 1100 6 Boucle Rive
python3 Atelier/carnet.py
```

Pour reconstruire un nouveau master indépendant, dans une copie avec le dossier Calage/Scenes vide, lancer `python3 Atelier/integrer.py Murs/Scenes/Mont-V40.blend Calage/Scenes/Mont-V41.blend`. Le programme vérifie la V40 d’entrée et refuse d’écraser une scène existante. Il écrit un nouveau manifeste de construction. Le fichier Blender régénéré peut avoir une empreinte différente de celle de l’archive. `trajet_boucle.csv` est une étape intermédiaire. `trajet_V41.csv` contient aussi le contournement de la tour Basse.

**© IGN, LiDAR HD 0367-6847, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0.** [Crédits et dalle d’origine](Droits/IGN.md) · [Droits sur les autres apports](DROITS.md). Repère métrique local, Lambert-93 décalé de 367 760 m et 6 846 810 m, altitude IGN69. `lidar.npz` stocke les positions en centimètres, la classe, le numéro du retour et la bande. Pour le régénérer, lancer `python3 Atelier/nuage.py chemin/vers/la-dalle.copc.laz` avec laspy et lazrs. L’extrait `Mesures/boucle.npy` et son contrôle d’origine sont ceux de la PR 40.

## Comparaison directe avec le modèle de Claude

La [planche de deux pages](Boucle-PR40.pdf) et les deux premières positions du comparateur prennent pour point de départ la **PR 40**. Le quatrième commit ajoute les mesures du front de mer. La dernière modification du générateur de la tour est dans le troisième commit. Le code exact de la branche, rejoué sur le master V39 d’origine, produit les 15 objets et 19 280 faces annoncés. Les 14 ouvrages du bastion, du logis et de la guérite sont repris dans la V41. Le quinzième objet, un remplissage du sol, est remplacé par la recoupe du pavage détaillé du master des murets.

Sur les 1 722 échos communs du parapet, la baisse de 7 cm corrige le biais vertical. La médiane de la distance à la surface 3D augmente légèrement de 3,15 à 3,34 cm. Pour la guérite, cette même médiane passe de 4,09 à 4,66 cm. Les deux versions gardent 267 points sur 270 à moins de 20 cm du maillage de la guérite. Sur 63 écarts verticaux de plus de 1 m dans la V41, 61 sont à moins de 20 cm de cette surface. Un écho situé sur une façade peut être bien placé en 3D et se trouver plusieurs mètres sous le bord du toit.

Il n’y a donc pas de décalage d’ensemble démontré de la tour de Claude. Le choix de 17,93 m dans la V41 privilégie la hauteur médiane du parapet. Il ne minimise pas toutes les distances à la pierre. Le test de sensibilité de −12 à +6 cm, conservé dans `Mesures/niveaux-PR40.csv`, ne change aucune scène. Les 2 755 mesures du toit du logis restent identiques. Les deux courts retours vers les courtines sont des ouvrages de raccord de la maquette.

Reproduction après l’extraction V41, avec [le générateur original, version 02c9718](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/02c97185b3c3084170800ef0ae1a63acef591a88/Traverse/Construction/tour_boucle.py) et la V39. Le script contrôle leurs deux empreintes et travaille en mémoire.

```sh
python3 Atelier/relire_pr40.py Choeur/Scenes/Mont-V39.blend chemin/vers/Traverse/Construction/tour_boucle.py
python3 Atelier/confronter.py
python3 Atelier/niveaux.py
python3 Atelier/relief.py 1100 6 Boucle Rive --pr40
python3 Atelier/planche.py
```
