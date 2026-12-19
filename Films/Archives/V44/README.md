# Le Châtelet du Mont-Saint-Michel · V44

[Lire le carnet de huit pages](Mont-V44.pdf) · [Voir le couronnement](Images/Matiere-Tourelles.jpg) · [Vue depuis le parvis](Images/Matiere-Cour.jpg) · [Regarder le seuil](Images/Matiere-Seuil.jpg)

La V44 intègre la scène de la [V43, PR 44](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/44), avec la barbacane, la tour Boucle et les recalages précédents. L’ajout est limité au dossier `Films/Archives/V44`. La bibliothèque liée du film reste en V19.

## Consulter les résultats

Décompresser `Mont-V44-Atelier.zip`. Ouvrir **Comparer.html** dans un navigateur pour faire défiler les six paires de vues Cycles. Ouvrir **Coupes.html** pour parcourir 800 profils et isoler une bande du vol IGN. Les deux lecteurs fonctionnent hors ligne. Le PDF et les 16 images de contrôle sont dans le dossier. Ces rendus utilisent une sélection d’objets du site sous un éclairage commun. Ils ne constituent pas un nouveau film.

## Retrouver le master sur un SSD

Depuis le dossier V44 décompressé sur un disque disposant de 2 Go libres, exécuter avec Python 3.9 ou plus récent.

```sh
python3 telecharger.py
python3 telecharger.py --verifier
```

Ouvrir **Tours/Scenes/Mont-V44.blend** avec Blender 4.5 LTS. Garder le dossier **Tournage** au même niveau que **Tours**. L’atelier ZIP contient le script et l’index. Le téléchargement du master et de la bibliothèque se fait séparément. Le programme contrôle les SHA-256 et refuse de remplacer un fichier différent. Il utilise les blocs locaux s’ils sont présents, puis GitHub. Pour une sauvegarde hors ligne, conserver aussi les deux dossiers créés. Un accès authentifié au dépôt peut devenir nécessaire si la visibilité change.

- Le master V44 est réparti en 43 blocs. Son SHA-256 est `1ecdd11955e756923217201797e38c93c4361d32fb48c52f090eb2b9de0b8593`.
- La scène source provient du commit `c10d8c53e95ee347dd899873bd0aaa90079e0784` de la V43. Son SHA-256 est `712ace89a0ae322cf7e1423e12ae3f1ba3a974f867becb3d3b09a96428157c77`.

## Géométrie et photographies

Les deux tambours et le parement central utilisent des clés de forme relatives. La transition commence sur l’encorbellement à 57,47 m. Les anciens créneaux et les fragments sous la nouvelle couverture sont masqués. Le haut du bloc du logis est repris au droit de la tourelle ouest. Les douze objets de la collection **V44 • Terrasse du Châtelet** couvrent les parapets, les tablettes, le toit, la souche, le dallage, les scellements, les raccords et le lit du seuil. Les six clés du pavoisement sont conservées. Pour retrouver la scène antérieure complète, utiliser la V43. Désactiver uniquement la collection laisserait les masques et le recalage en place.

Les vues 014, 022 et 025 du fonds du Grand Degré sont reproduites avec leurs crédits dans [Droits/Tourelles.md](Droits/Tourelles.md). Les figures 78 et 79 de Corroyer montrent le contexte de l’entrée. Les altitudes de terrasse, l’implantation des fûts et le profil du toit reposent sur le LiDAR. La forme précise des merlons, l’appareil des pierres, les ardoises, les vitrages et les solins sont interprétés à partir des références. Les dimensions des petites ouvertures restent à confirmer sur place.

## Mesurer les écarts

Origine locale en Lambert-93, E = 367 760 + X, N = 6 846 810 + Y. Les altitudes sont en mètres IGN69. Les points proviennent du LiDAR HD © IGN du 4 mars 2026, édition du 20 novembre 2026, dalle 0367-6847, bandes 21 et 22, Licence Ouverte 2.0. [Provenance et lien de la dalle](Droits/IGN.md).

| Sélection | Retours | Mesure médiane absolue | V43 | V44 |
|---|---:|---|---:|---:|
| L21 stable | 133 | Verticale | 2,15 m | 2,97 cm |
| L21 entier | 198 | Verticale | 2,16 m | 2,61 cm |
| Ouest | 260 | Surface 3D | 13,61 cm | 4,76 cm |
| Est | 391 | Surface 3D | 11,36 cm | 5,08 cm |
| Couverture | 734 | Surface 3D | 19,94 cm | 4,26 cm |
| Couronnement | 771 | Surface 3D | 11,66 cm | 4,38 cm |

Dans les dix cellules L21, on reprend les premiers échos de classe 6. Le filtre historique est recalculé sur la V43 puis figé. Sur le carré de 9 × 9 pixels de 10 cm centré sur chaque pixel, la cote minimale doit atteindre 4 m et l’amplitude rester sous 1,50 m. On retrouve 66 points de la bande 21, 67 de la bande 22 et la médiane de 2,15 m sur les deux bandes. Les points ont servi au calage. Les sélections se recoupent et les écarts ne garantissent pas une précision absolue.

Le résidu vertical vaut la cote de la première face depuis le ciel moins la cote laser. Un drapeau intercepte un rayon au-dessus de la terrasse et laisse un écart de +3,90 m. Il reste dans les statistiques. Sur les façades, une même verticale traverse plusieurs niveaux. La distance au plus proche triangle renseigne alors sur l’ajustement des parements. Les deux mesures sont conservées dans [residus.csv](Mesures/residus.csv), y compris hors de la sélection stable. La maquette est évaluée à l’image 398.

Au seuil, 1 569 positions sur 20 925 étaient sous 53,20 m avant intervention, aucune après. Sur les positions déjà soutenues, la hauteur du sol est inchangée. Les 2 177 sondes des sept chemins de la V43 conservent le sol et la hauteur libre. L’analyse de doublons vérifie les triangles identiques parmi les ajouts à 0,1 mm. Les contacts de volumes, y compris les appuis et recouvrements, figurent dans [contacts.csv](Mesures/contacts.csv). Les caméras du film ne passent pas dans cette zone. Elles ont été conservées.

Les deux groupes L30 et L33 restent séparés de la géométrie. Dans la tranche de 54,21 à 54,53 m, toutes classes de premiers retours, deux plans sont ajustés à 73 et 83 points. Les valeurs de [cour.json](Mesures/cour.json) décrivent les empreintes échantillonnées. L’espacement des échos et les retours multiples ne permettent pas de situer des supports ni de déduire l’usage de ces surfaces. Une photographie datée de la cour vue depuis le seuil, tournée vers l’avant-porte, aiderait à décider si des installations doivent figurer dans une collection temporaire.

## Refaire les contrôles

Pour une relecture des mesures sans reconstruire, télécharger aussi la V43 dans le même répertoire de travail avec le [script V43](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/c10d8c53e95ee347dd899873bd0aaa90079e0784/Films/Archives/V43/telecharger.py) placé dans un répertoire séparé. Exécuter les commandes depuis une copie de l’atelier, avec Python 3.11, bpy 4.5.17, NumPy 1.26, SciPy et Shapely 2.1. Installer également Matplotlib, Pillow et ReportLab pour les figures et le PDF. Les polices sont Open Sans et Liberation Serif dans `/usr/share/fonts/truetype` ou dans le dossier défini par `POLICES`. Node.js sert aux tests des lecteurs.

```sh
python3 Atelier/extraire.py Angle/Scenes/Mont-V43.blend avant
python3 Atelier/integrer.py Tours/Scenes/Mont-V44.blend
python3 Atelier/mesurer.py
python3 Atelier/verifier.py
python3 Atelier/profils.py
python3 Atelier/coupes.py
python3 Atelier/figures.py
python3 Atelier/relief.py 1080 6
python3 Atelier/matieres.py Tours/Scenes/Mont-V44.blend 1480 9 Tourelles Terrasse Cour
python3 Atelier/matieres.py Tours/Scenes/Mont-V44.blend 1240 6 Seuil
python3 Atelier/carnet.py
node Atelier/tests/comparer-test.js
node Atelier/tests/coupes-test.js
```

Pour reconstruire depuis la V43 dans une copie distincte, créer le dossier vide `Tours/Scenes`, puis lancer `python3 Atelier/integrer.py Angle/Scenes/Mont-V43.blend Tours/Scenes/Mont-V44.blend` avant la relecture. Le script refuse une cible existante et actualise le journal de construction et l’empreinte locale. Les archives publiées restent celles de la scène vérifiée. Les extraits laser sont fournis dans l’atelier. Pour les régénérer, lancer `Atelier/nuage.py` et `Atelier/cour.py` avec le chemin de la dalle d’origine en argument et laspy avec lazrs.

Voir [les conditions du projet](DROITS.md), les licences, les crédits du modèle et les notices des sources dans [Droits](Droits).

