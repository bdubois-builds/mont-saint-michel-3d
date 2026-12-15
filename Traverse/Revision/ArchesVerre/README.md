# La Traversée · Reprise des arches et des verrières

Le répertoire de travail du dépôt est `Traverse/Revision/ArchesVerre`. L’archive de livraison y ajoute la maquette, les ressources de circulation, les références, les rendus et les deux publications. Les scripts ne nécessitent aucune connexion réseau.

## Origine

Le modèle de départ est le fichier complet **Traverse-Drone.blend** de la révision locale `990b362`, lui-même issu des contrôles 360 et 150. Le constructeur vérifie son SHA-256, inscrit dans `atelier/assembler.py`. Il refuse d’écraser un fichier existant. Cette précaution concerne la construction du nouveau modèle, sans effet sur l’édition libre de la copie livrée.

Les onze branches et les quatre têtes de demandes de fusion du dépôt GitHub ont été comparées aux références de la révision précédente. Les relevés figurent dans `mesures/branches.txt` et `mesures/branches-fin.txt`. Le sous-arbre Traverse du regroupement local `555f4dc` et celui de `main` à `fbae0de` ont la même empreinte `b686be2923bf7c979c3a608d4a0b91256a3df18b`. Le point de départ inclut en plus les reprises locales. Les images témoins proviennent d’un calcul sur le fichier Drone.

## Construction dans une copie

Lancer les commandes depuis une copie de l’archive décompressée. Les scripts de construction et de rendu s’utilisent avec Python 3.11, le module bpy 4.5.17 et NumPy. Les vérifications et les rendus ont été exécutés sur CPU, successivement. Prévoir au moins 16 Gio pour le rendu complet de la scène. Pour la visite, le fichier Blender déjà construit est suffisant avec ses ressources de marche.

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
base=/chemin/Traverse-Drone.blend
mkdir -p essai/mesures
cp mesures/inventaire-avant.json essai/mesures/
python atelier/assembler.py "$base" essai/Traverse-Arches.blend
python atelier/verifier.py essai/Traverse-Arches.blend
python atelier/geotest.py . essai/Traverse-Arches.blend
```

Le constructeur produit une copie compressée et écrit les paramètres des interventions dans le dossier mesures associé. Deux sauvegardes Blender peuvent avoir des empreintes différentes. Le contrôle de circulation compile `Construction/passages.cpp` avec un compilateur C++17 dans un dossier temporaire. Il requiert les ressources de marche et les dossiers Construction et Revision de l’archive. Pour contrôler la livraison directement, utiliser les deux dernières commandes en remplaçant `essai/Traverse-Arches.blend` par `Traverse-Arches.blend`.

## Refaire les épreuves

Le test isolé suivant calcule trois images dans un nouveau dossier. Les prises sont enregistrées dans `atelier/prises.json`. Les caméras sont recréées en mémoire si elles sont absentes du fichier témoin.

```sh
python atelier/cadres.py Traverse-Arches.blend essai/images 05-Revers 20-Tresse 32-Sommier
```

Les commandes suivantes refont les visuels de la livraison dans une **copie de l’archive**. Le script de série attend une scène nommée Traverse-Arches.blend dans cette copie. Il écrit ses résultats à côté de la scène. Laisser la variable REPRISE non définie pour tout recalculer.

```sh
python atelier/cadres.py "$base" avant
python atelier/serie.py Traverse-Arches.blend
python atelier/verifier.py --avant "$base"
python atelier/coupes.py "$base" avant
python atelier/coupes.py Traverse-Arches.blend apres
python atelier/contours.py "$base" avant
python atelier/contours.py Traverse-Arches.blend apres
python atelier/viser.py Traverse-Arches.blend
```

Le rendu Cycles utilise l’image 398, le même cadrage et la même exposition pour chaque paire, les textures limitées à 2 048 px pour les épreuves, six rebonds, dix rebonds transparents et le débruitage OpenImageDenoise. Les rendus de 498 ou 608 px sur le grand côté utilisent quatre ou cinq échantillons. Les détails utilisent 824 px et sept échantillons. Les marqueurs, les animations, le soleil temporaire et la caméra de calcul restent dans la session de rendu. Aucun changement de ce type n’est enregistré dans le fichier.

## Le correctif d’éclairage des volées

La première passe avait conservé la compensation des encadrements sous un soleil lié. Les deux témoins de ce stade sont conservés dans `mesures/matiere`. Toutes les interventions précédant `incidence.py` ont le même compte rendu dans les deux assemblages. La seconde passe a recalculé les 18 prises et les quatre variantes de soleil dont le champ peut contenir les matériaux corrigés, ainsi que les quatre grands détails. Pour les 15 prises et les trois variantes sans triangle concerné dans le champ, le rendu de la première passe a été conservé.

Les tests de champ figurent dans `mesures/champ-avant.json` pour les optiques des paires et `mesures/champ-soleil.json` pour les optiques des variantes. La fonction frustums de `atelier/incidence.py` exclut un triangle seulement si les trois sommets sont hors d’un même demi-espace. Elle ajoute une marge de 2,5 pixels par bord. Les matériaux corrigés ne changeaient que les rayons de caméra directs à l’extérieur. Leur branche indirecte reste identique.

## Mesures et publication

Les commandes de publication utilisent Python avec NumPy, SciPy, Pillow, ReportLab et les polices Liberation de la distribution Debian. La commande de calcul de l’image et les commandes de publication peuvent utiliser deux environnements Python différents.

```sh
python atelier/calage.py
python atelier/oblique.py
python atelier/mesurer.py
python atelier/album.py
python atelier/livret.py
```

Le comparateur vérifie les empreintes des 26 références, les caractéristiques des caméras des 33 paires et des 11 compléments, le format et l’absence de magenta franc dans les PNG. Les comparaisons du dossier mesures portent sur les fichiers livrés. Les scripts de publication supposent la présence des photographies et des cinq planches, ainsi que des deux témoins de matériau. Le dépôt conserve le code et les mesures. Les fichiers visuels sont dans l’archive.

Les six projections de `atelier/viser.py` conservent les pixels dont le rayon central atteint d’abord le verre dans la sélection d’objets du secteur. La mesure inclut l’anticrénelage, les ombres, les éventuels obstacles non sélectionnés et le débruitage du PNG complet. Le seuil du contrôle des six visées est 235 sur chacun des trois canaux. La mesure complémentaire de quatre zones fixes dans `mesures/rendus.json` utilise un autre seuil, 248 par canal. Les mesures de clarté sont pondérées sur les codes RVB affichés. Aucun de ces tests ne mesure des lux ou une transmission physique.

## Fiches de restitution

- [Transept, ferrures et double vérification photographique](atelier/transept.md)
- [Grandes arcades du chœur](atelier/ogival.md)
- [Les vitrages gothiques](atelier/verre_choeur.md)
- [Les arcs romans](atelier/romanes.md)
- [Le cloître](atelier/galeries.md)
- [Le réfectoire](atelier/lancettes.md)
- [Les volées du chevet et leur éclairage](atelier/boutants.md)

### Rejouer les assertions de livraison

`python atelier/assurance.py` vérifie la cohérence des mesures, de l’empreinte du modèle, des cartes de raccord, des contrôles de circulation et du comptage des images. Il s’applique aux fichiers de cette livraison et écrit le résumé dans `mesures/resultats.json`. L’empreinte d’une autre reconstruction peut varier. Pour le contrôle d’intégrité indépendant, exécuter `sha256sum -c SHA256SUMS.txt` depuis le dossier décompressé avant de générer de nouveaux fichiers.
