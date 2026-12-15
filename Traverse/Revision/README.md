# Revue photographique de la Traversée

La scène révisée est livrée dans `Traverse/Traverse.blend` de l’archive de révision. Les trois fichiers de construction ont aussi été repris séparément. Les binaires de la publication v1.0.0 servent de point de départ à la reconstruction. Rouvrir le fichier de cette publication seule ne montre donc pas les retouches.

## Quelle version a été examinée ?

Le [relevé Git](mesures/branches.txt) consigne les dix branches et les quatre têtes de demandes de fusion du [dépôt](https://github.com/bdubois-builds/mont-saint-michel-3d). Les quatre têtes correspondent à des commits présents sur ces branches.

| Apport | Révision | Traitement |
|---|---|---|
| Base et archive Blender | main, 5e6e351 | Publication v1.0.0 vérifiée, [empreintes](mesures/sources.sha256) |
| Flèche, cloître, mur de la tour et transept | fix/fleche-cloitre, f0bd39a et fix/mur-tour-360, ea08238 | La seconde inclut la première |
| Tourelle d’escalier | pilot/tourelle-escalier, 3bc787d | Ajout après la tour et les bras |
| Grande Rue et autres zones | rue-fidelite-photos, adde956 | Configuration générale et quatorze compléments |
| Photographies, positions et notices | references/par-zone, ed376be et references/photo-benchmark, 671753a | Classement des prises de vue et recherche des correspondances |
| Montages et sources de film | film/archives-montage, b58c1d1, film/archives-v16, db1ad65 et film/archives-v17, 921c501 | Lignée audiovisuelle séparée. Contrôle distinct de la scène nocturne, sans remontage des films |

L’assemblage Git local est le commit `555f4dc`. [assembler.py](assembler.py) rejoue les générateurs de géométrie dans Blender. La fusion des fichiers Python à elle seule ne met pas à jour un binaire déjà enregistré. L’état **avant** est cette scène assemblée, avec les apports récents. L’état **après** est le résultat de [corriger.py](corriger.py). Aucun ancien rendu du dépôt ne sert de témoin « avant ».

## Comment lire les résultats ?

Les 89 couples de vues ont été recalculés dans Cycles avec Blender 4.5.17 à l’image 398. La galerie vérifie les dimensions, la position, l’orientation, la projection, la focale, le décalage, l’exposition et l’échantillonnage des rendus, ainsi que les empreintes des clichés. Parmi les 89 couples, 71 renvoient à 69 documents distincts. Les 18 autres permettent de contrôler la géométrie et les passages sans référence photographique correspondante. Les 16 vues autour de l’abbaye sont espacées de 22,5°. Les photographies de ces secteurs peuvent être prises du sol ou d’une direction voisine. Comparer les éléments identifiables dans les deux images, sans superposition métrique.

La sélection est consignée dans [legendes.json](mesures/legendes.json). Les 1 563 chemins Commons et les 101 chemins Panoramax du fonds par zone correspondent respectivement à 1 471 et 83 empreintes distinctes. La sélection visuelle ne couvre pas chaque fichier. Parmi les chemins annoncés dans les répertoires de plans, 411 manquent dans le dépôt, doublons compris. Cinq figures du livre de Corroyer ont été récupérées et [comparées au modèle](plans.md). Elles documentent la disposition et les proportions historiques. Les altitudes modernes s’appuient sur les relevés IGN.

### Détails par zone

- [Toitures, tourelle, flèche et tour Gabriel](releves.md), [nef](nef.md) et [bas-côtés](collateraux.md). L’écart vertical absolu médian des quatre zones du transept passe de 1,49–2,18 m à 3,0–6,2 cm sur les mêmes 2 847 points utilisés pour le calage. Ce résultat est local. Les extrémités, les combles sous la charpente et les parties invisibles depuis le ciel restent interprétés.
- [Façades et assemblages du bourg](raccords.md), [cour des Fanils](fanils.py), [tour Gabriel](gabriel.py), [Grand Degré et terrasse](degre.md). Les aménagements des boutiques restent des créations. Le recul du parapet est limité au coude mesuré.
- [Portail, cloître et réfectoire](abbatiale.md), [salles basses](fondations.md). Les trois fichiers individuels reçoivent les reprises adaptées à leurs repères. La synthèse de la rue, des toits et des lumières est dans la scène principale.
- [Matériaux et lumière](matieres.md). Les volumes des tribunes sont ajustés aux rampants et la couche de pluie est désactivée pour rendre les pavés secs.
- [Grilles et trajets](grille_bourg.md). Après correction du village et du banc, les vérifications géométriques portent sur 2 733 080 positions, avec 3 017 maillages directs et 21 781 maillages instanciés examinés. Aucun obstacle ni sol manquant aux points testés. 901 centres restent séparés du départ avec quatre voisins. Ces îlots sont hors des trajets vérifiés.

## Refaire les calculs

Utiliser une copie de travail neuve réunissant les branches ci-dessus, les données de [Maquette-Blender.zip](https://github.com/bdubois-builds/mont-saint-michel-3d/releases/download/v1.0.0/Maquette-Blender.zip) et les scripts de ce répertoire. Conserver les scripts Git récents lors de l’extraction. Les images de référence et les données géographiques sont distribuées par la [même publication](https://github.com/bdubois-builds/mont-saint-michel-3d/releases/tag/v1.0.0). Les scripts de construction attendent les noms de fichiers d’origine et refusent de remplacer les scènes existantes. Les commandes suivantes s’exécutent depuis la racine avec Python 3.11, bpy 4.5.17 et NumPy 1.26.

```sh
d=$(mktemp -d)
r=Traverse/Revision
python "$r/assembler.py" -- Traverse/Traverse.blend "$d/avant/Traverse.blend"
python "$r/corriger.py" -- "$d/avant/Traverse.blend" "$d/apres/Traverse.blend"
for f in Abbatiale Mont-Saint-Michel-Merveille Profondeurs
do
  python "$r/corriger.py" -- "Traverse/Construction/$f.blend" "$d/apres/Construction/$f.blend"
done
for etat in avant apres
do
  python "$r/controle.py" -- "$d/inventaire/$etat" "$d/$etat/Traverse.blend"
  python "$r/rendre.py" -- "$d/$etat/Traverse.blend" "$d/rendus/$etat" 448 4
done
python "$r/grands_formats.py" -- "$d/apres/Traverse.blend" "$d/rendus/definition"
```

Pour la navigation, utiliser les trois relevés NPZ du dossier [mesures](mesures) et les [instructions de calcul](grille_bourg.md) sur les scripts de départ. Le dossier de livraison contient déjà les fichiers corrigés. Pour recompiler la galerie depuis la racine de la livraison, exécuter la commande suivante avec Python standard.

```sh
python Traverse/Revision/galerie.py Comparaisons . Galerie.html
```

Les épreuves courantes mesurent 352 ou 448 px sur le grand côté avec 3 ou 4 échantillons, débruitage OpenImageDenoise et plafond de texture de 2 048 px. Elles privilégient les comparaisons d’ensemble. Les trois vues complémentaires utilisent 800 à 1 280 px et 8 à 10 échantillons. Pour examiner un détail, on peut recalculer un cadre au choix à pleine définition de texture, par exemple depuis le dossier de livraison.

```sh
blender -b --disable-autoexec --python-exit-code 1 -P Traverse/Revision/rendre.py -- Traverse/Traverse.blend /tmp/mont-detail 1600 32 Toits Portail
```

Le script de rendu fige le vent et les animations temporairement en mémoire. Il ne réenregistre pas la scène. Des différences de débruitage sont possibles entre machines. Voir [les licences du projet](../LICENCES.md), les crédits de chaque photo et le journal des modifications associé à chaque fichier Blender.
