# Saint-Étienne, entre la galerie et la salle de la Roue

## Découvrir la chapelle

Ouvrir **Chapelle-Saint-Etienne.blend** dans Blender 4.5 LTS. Le fichier est autonome. Il contient la chapelle, la sculpture, les matériaux, la peinture empaquetée et le décor de la salle de la Roue visible depuis le palier. La première scène s’ouvre dans l’axe des quatre travées. F12 donne le rendu Cycles. Le mode Solide permet de travailler les volumes.

Les douze points de vue fixes se trouvent dans **SE 07 • Cadres**. Sélectionner une caméra, puis utiliser Ctrl et le 0 du pavé numérique pour la rendre active. Les images du dossier **Rendus** sont calculées avec Cycles et débruitées avec OpenImageDenoise. Le réglage de production de la salle est de 2 400 × 1 500 pixels et 192 échantillons maximum. Les vues de contrôle ont été calculées à des résolutions et des échantillonnages inférieurs. Le ciel visible dans les baies est procédural.

Les douze cadrages sont réunis sur **Apercu.jpg**.

La seconde scène, **Saint-Étienne • Parcours 15 s**, est prête pour un rendu de 360 images en 2 560 × 1 072 à 24 i/s. Le fichier contient les caméras, leur animation et le montage à trois plans. Chaque mouvement a fait l’objet d’un rendu de contrôle depuis la scène animée du master. Le film existant et sa bande-son sont inchangés.

| Images | Durée | Sujet | Focale | Contrôle |
|---|---|---|---|---|
| 001 à 144 | 6 s | La perspective des travées | 22 mm | Parcours-072.jpg |
| 145 à 240 | 4 s | Le calcaire de la Pietà | 39 mm | Parcours-192.jpg |
| 241 à 360 | 5 s | De la croix à la Roue | 28 mm | Parcours-300.jpg et Parcours-360.jpg |

## Voir la salle dans le Mont

**Master-lie.blend** reprend les douze scènes du master précédent et ajoute **14 • Saint-Étienne • Vues** et **14 • Saint-Étienne • 15 s**. La scène 00 réunit 6 460 objets. Le mur occidental plein du treuil est remplacé dans cette édition par une ouverture raccordée au nouvel escalier. La Roue est partagée entre les scènes. Le soleil de studio reste propre aux scènes de la chapelle.

Le master lié est ouvrable tel quel dans l’espace du projet. Pour une copie sur un autre ordinateur, conserver ces chemins relatifs.

```text
Master-Mont/
    Mont-Saint-Michel-Master.blend
Saint-Etienne/
    Chapelle-Saint-Etienne.blend
    Master-lie.blend
    Atelier/
```

Le master de base de 797 499 560 octets est déjà disponible dans [le projet GitHub](https://bdubois-builds.github.io/mont-saint-michel-3d/master-saint-martin.html). L’archive de la chapelle ne le duplique pas. Le téléchargement vérifié se lance depuis le dossier Saint-Etienne si le fichier manque sur une autre machine.

```sh
python3 Atelier/telecharger.py --dossier ../Master-Mont
```

Pour fabriquer une copie complète dans un seul fichier, exécuter la commande suivante depuis **Saint-Etienne**. Le script assemble le master de base et la scène locale en conservant les originaux.

```sh
blender --background --factory-startup --python Atelier/fusionner.py
```

Cette commande écrit **Mont-Saint-Michel-avec-Saint-Etienne.blend**. Le même assembleur a produit la copie autonome de contrôle sous Python 3.11 et bpy 4.5.17. Elle a été rouverte avec 14 scènes, 338 images intégrées et aucune bibliothèque externe. Le rapport **Controle-master-autonome.txt** se rapporte à cette construction de contrôle temporaire. Les fichiers livrés sont la chapelle autonome et le master lié. Le master d’origine est inchangé.

## Modélisation

La restitution suit la salle J de la figure 16 de Corroyer (1877), le plan 284 et la coupe 285 de Gout (1910), puis les photographies de l’état aménagé. Les images anciennes de la Médiathèque du patrimoine et de la photographie permettent de lire la structure sans les installations de visite. Le panneau vidéo et les panneaux d’exposition temporaires ont été écartés.

- La salle modélisée mesure 12,45 m sur 5,22 m. Les clefs descendent à 5,90 m. Les sept marches rattrapent 1,17 m sur le palier. Ces dimensions sont des estimations ajustées à la maquette.
- Les seize voûtains en chaux s’appuient sur des nervures à plusieurs moulures. Les moellons du chevet, les assises du mur sud et les tomettes sont des éléments de maillage. Les quatre baies possèdent un vitrage de 5 mm et des plombs distincts.
- La sculpture de la niche est une interprétation en volumes subdivisés. Le fragment peint reçoit une texture de la photographie d’AlSepPhoenix, sous licence CC BY 4.0. Sa source et les droits des autres clichés sont détaillés dans les crédits.
- Le portillon ferme l’accès à la Roue au sommet des marches. La communication visuelle est réelle. Les portes nord et ouest et la descente protégée par la balustrade sont modélisées jusqu’aux premiers retours, sans prolonger les couloirs voisins.

**Carnet-Saint-Etienne.pdf** rapproche les photographies des prises de vues et montre les trois mouvements. **Plan-et-coupes.pdf** donne les coupes issues des triangles avant biseaux. **Inventaire-3D.xlsx** distingue les salles parcourues, les modules implantés et les pièces à créer. **References.csv** comporte 22 clichés Commons, 7 documents historiques et 4 notices de la base Mémoire.

## Vérifications et sources de travail

Le relevé **Controle.txt** vérifie la réouverture, les douze positions fixes, les clefs, les baies, les sept marches et cinq lignes de visée à travers le passage. Les 19 200 sondes échantillonnent les cadres. Les marges des trajectoires sont calculées à chaque image sur les maillages évalués. **Controle-master-lie.txt** concerne le master livré. Un contrôle par échantillonnage ne garantit pas chaque pixel du film.

Les outils de construction utilisent Python 3.11, bpy 4.5.17 et Shapely 2.1.2. Les exports utilisent Pillow, ReportLab, openpyxl et les polices Noto. Pour reconstruire la chapelle, le deuxième argument est le [module Roue-15s.blend](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/2d266081a534b35d1191f439559275062341df84/Films/Archives/Interieurs/Roue-Film/Roue-15s.blend). Aucune dépendance Python supplémentaire n’est nécessaire pour ouvrir les deux fichiers livrés.

```sh
python3 Atelier/construire.py Chapelle-essai.blend ../Roue-Film/Roue-15s.blend
python3 Atelier/verifier.py
python3 Atelier/verifier_master.py Master-lie.blend
python3 Atelier/mouvements.py Master-lie.blend
python3 Atelier/rendus.py Chapelle-Saint-Etienne.blend Essais 1280 32 1 2 6 9 10
python3 Atelier/coupes.py Coupes.json
python3 Atelier/plan.py Coupes.json
```

La bibliothèque de référence se trouve dans [le fonds Saint-Étienne](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/2d266081a534b35d1191f439559275062341df84/Traverse/References/par-zone/abbaye/interieur/chapelle-saint-etienne). Le complément de la [base Mémoire](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/cb3d36f6116c58485c618a05191f2c0bfe2ba2ad/Traverse/References/par-zone/documents/pop-memoire) a été consulté sur la branche de références. Les crédits et les licences sont conservés dans **Credits-modele.md**, **Licences-modele.md** et **GPL-3.0.txt**.
