# Mont-Saint-Michel • Master Blender

## Ouvrir la maquette

Ouvrir **Mont-Saint-Michel-Master.blend** dans Blender 4.5 LTS. Le fichier de 797 499 560 octets est livré séparément de l’archive de l’atelier. Il fonctionne seul. Les images nécessaires au rendu sont incorporées. Aucune bibliothèque Blender externe n’est liée. L’éditeur de texte du fichier contient la notice, les crédits et les références de la crypte.

Le sélecteur de scènes en haut de la fenêtre permet de passer d’un décor à l’autre. La scène principale s’ouvre au point de vue 398 de la Traversée. Pour entrer directement dans Saint-Martin, choisir **10 • Saint-Martin • Vues**, puis F12 pour un rendu Cycles. Pour lire les trois plans dans la fenêtre 3D, choisir **10 • Saint-Martin • 15 s** et lancer la lecture de la chronologie.

| Scènes | Contenu |
|---|---|
| 00 | Le Mont, la baie, le bourg, l’abbaye et les quatre salles implantées |
| 01 | Vol, 2 088 images |
| 02 | Salle des Hôtes, 15 secondes |
| 03 | Réfectoire et crypte des Gros Piliers, 25 secondes |
| 10 | Crypte Saint-Martin, vues fixes et séquence de 15 secondes |
| 11 | Salle de la Roue, vues fixes et séquence de 15 secondes |
| 12 | Promenoir des moines, vues fixes et séquence de 15 secondes |
| 13 | Salle des Chevaliers, vues fixes et séquence de 15 secondes |

Chaque ligne de 10 à 13 correspond à deux scènes. Ces douze scènes utilisent les mêmes données de géométrie et de matériaux pour les objets communs. Une modification du maillage dans une scène de détail se retrouve dans la maquette. L’organisation en collections conserve l’édition des éléments séparés. Les lumières de tournage propres à chaque prise, notamment les soleils, sont isolées quand l’assemblage le demande. Les sorties sont relatives au dossier **Rendus**. Conserver de l’espace disque sur le volume choisi avant de produire une séquence complète.

## Ce que le master rassemble

- La base de tournage **Traverse-Tournage.blend** reprend les révisions antérieures du Mont. Le master y applique les réglages V20 et V21 de lisière, de végétation, de portes, de joints des dalles, d’ogives et de transmission des grisailles. Le plan du réfectoire garde son soleil oblique.
- La salle des Chevaliers emploie la version de tournage avec le verre corrigé. Le Promenoir conserve ses voûtes et ses chapiteaux. La Roue conserve le treuil, le bois, les cordages et le prolongement des rails. Les reprises des embrasures, du parvis et du Saut-Gaultier sont présentes.
- La crypte Saint-Martin se trouve sous le bras sud du transept. Dans le contexte du Mont, cinq retours enduits à la chaux reçoivent le jour et le renvoient à travers les verres. Le raccord du palier ouest masque le dos du relevé extérieur. Ces éléments se trouvent dans **Saint-Martin • arrière des baies et retour ouest**. Ils ne modifient pas les vues isolées qui reçoivent le ciel.
- Les salles sont rassemblées dans **Intérieurs • quatre salles intégrées**. Les débuts des passages sont restitués. Il reste à modéliser les liaisons pour une visite continue. Les espaces représentés et les limites de cette édition sont décrits dans **Saint-Martin/Inventaire-3D.xlsx**.

## Vérifier l’assemblage

Les fichiers **Controle-10.jpg** à **Controle-13.jpg** sont des épreuves des quatre intérieurs après réouverture du master sous un autre nom. Les fichiers **Raccord-01.jpg**, **Raccord-04.jpg**, **Raccord-06.jpg** et **Raccord-10.jpg** proviennent de la scène 00 avec les volumes voisins. Pour ces quatre calculs, les géométries lointaines sont écartées en mémoire. Le fichier livré conserve l’intégralité du décor. Les contrôles de trajectoire et de visibilité sont des tests par échantillonnage. Ils ne constituent pas une inspection de chaque image des films.

Les détails figurent dans **Controle.txt**. Le contrôle vérifie les bibliothèques, les textures empaquetées, les collections et caméras, des points de maçonnerie, les cinq verrières et les 3 276 axes de visée. Les tests se relancent depuis le dossier parent avec Python 3.11 et bpy 4.5.17. Le second script emploie un lien physique temporaire sur le même volume. Les deux options de rendu remplacent uniquement les JPEG de contrôle.

```sh
python Master-Mont/verifier.py
python Master-Mont/portabilite.py --rendus --raccords
```

## Reconstituer depuis les versions sources

Les sources sont nécessaires uniquement pour refaire l’assemblage initial. **Sources-assemblage.csv** recense les fichiers antérieurs, leurs empreintes et les chemins des éléments identiques dans [la version 482e1bd du dépôt](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/482e1bd272ae37fcfd632775683c9e29c880a2fc). La base binaire locale de tournage est contrôlée par son SHA-256. La licence GPL est jointe. La crypte et les scripts de cette édition sont dans les dossiers **Saint-Martin** et **Master-Mont**.

Conserver l’arborescence de travail du CSV. Les scripts d’assemblage utilisent Python 3.11 avec bpy 4.5.17 et Shapely 2.1.2. Une nouvelle destination évite de toucher au master fourni. Les assemblages ne sont pas identiques au niveau binaire d’un enregistrement Blender à l’autre.

```sh
python Master-Mont/assembler.py --sortie /tmp/Mont-reconstruit.blend
```

Les médias montés, les bandes-son, les références, les anciens essais et les projets historiques restent des archives distinctes. Le master est destiné à l’édition et au rendu des actifs 3D. Voir **Credits-modele.md**, **Licences-modele.md**, **GPL-3.0.txt** et les crédits photographiques du dossier Saint-Martin.
